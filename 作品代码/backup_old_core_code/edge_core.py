"""
@file    edge_core.py
@brief   UniKnect Pro 网关边缘核心调度逻辑 (MicroPython)
@details 包含 4 个核心 RTOS 任务：采集轮询(Sensor)、边缘融合(Edge)、云端同步(MQTT)、断点缓存(SD Cache)
         对应《技术报告》2.3.2 软件各模块介绍
"""

import _thread
import time
import json
import ustruct
from quectel import File
from umqtt import MQTTClient
# 假设底层硬件驱动封装在 hw_driver 中
from hw_driver import LoRa_UART, ADC_Battery, LCD_Display, Network_4G

# --- 模拟 FreeRTOS 队列 (MicroPython 中使用 list + 锁实现) ---
raw_data_queue = []
publish_queue = []
cache_queue = []
queue_lock = _thread.allocate_lock()

# 系统全局状态标志
sys_status = {
    "net_ok": False,
    "mqtt_ok": False,
    "battery_mv": 0
}

CACHE_FILE_PATH = "SD:cache_payload.txt"
ONENET_TOPIC = "$sys/product/device/dp/post/json"

def enqueue(q, item):
    with queue_lock:
        q.append(item)

def dequeue(q):
    with queue_lock:
        if len(q) > 0:
            return q.pop(0)
        return None

# =====================================================================
# 1. 传感采集与 LoRa 轮询任务 (Sensor Task)
# =====================================================================
def sensor_task(task_name):
    print(f"[{task_name}] Started.")
    lora = LoRa_UART()
    target_nodes = [0x01, 0x02] # 假设现场有 2 个次节点
    
    while True:
        for node_addr in target_nodes:
            # 发送轮询帧: 帧头(AA) + 地址 + 命令(A1) + CRC(0000) + 帧尾(55)
            poll_cmd = bytearray([0xAA, node_addr, 0xA1, 0x00, 0x00, 0x55])
            lora.write(poll_cmd)
            
            # 等待次节点回复，并设置超时防阻塞
            time.sleep(0.5) 
            if lora.any():
                resp = lora.read()
                # 简单校验帧头帧尾
                if resp[0] == 0xAA and resp[-1] == 0x55:
                    # 放入原始队列，等待 Edge Task 处理
                    enqueue(raw_data_queue, {"node": node_addr, "raw_bytes": resp, "ts": time.ticks_ms()})
                    
        time.sleep(5) # 轮询周期 5 秒

# =====================================================================
# 2. 边缘融合任务 (Edge Task)
# =====================================================================
def edge_task(task_name):
    print(f"[{task_name}] Started.")
    adc_bat = ADC_Battery()
    lcd = LCD_Display()
    
    while True:
        data = dequeue(raw_data_queue)
        if data:
            raw_bytes = data["raw_bytes"]
            # 解包 C 语言结构体 (跳过帧头/地址/命令，解析水位、雨量、流量、温湿度、电池)
            # 格式: <H (water) <H (rain) <H (flow) <h (temp) <H (hum) <H (vbat)
            try:
                unpacked = ustruct.unpack("<HHHhHH", raw_bytes[3:15])
                
                # --- 边缘去噪与融合 ---
                # 1. 异常值过滤：剔除不合理水位跳变
                water_level = unpacked[0]
                if water_level > 10000: 
                    water_level = 0 # 异常置零或保持上一帧
                
                # 2. 工程量换算
                temp_c = unpacked[3] / 10.0
                hum_rh = unpacked[4] / 10.0
                
                # 3. 附加系统状态 (电压采样)
                sys_status["battery_mv"] = adc_bat.read_mv()
                
                # 4. 组装 OneNET 物模型标准 JSON
                payload = {
                    "id": str(time.ticks_ms()),
                    "version": "1.0",
                    "params": {
                        "waterLevel": {"value": water_level},
                        "rainPulse": {"value": unpacked[1]},
                        "flowFreq": {"value": unpacked[2]},
                        "temperature": {"value": temp_c},
                        "humidity": {"value": hum_rh},
                        "gatewayVbat": {"value": sys_status["battery_mv"]}
                    }
                }
                
                # 写入发布队列
                json_str = json.dumps(payload)
                enqueue(publish_queue, json_str)
                
                # LCD 本地刷新显示
                lcd.update(water_level, temp_c, len(publish_queue))
                
            except Exception as e:
                print(f"[{task_name}] Unpack Error: {e}")
        else:
            time.sleep(0.1) # 队列为空，挂起任务让出 CPU

# =====================================================================
# 3. 云端同步与网络重连状态机任务 (MQTT Task)
# =====================================================================
def mqtt_task(task_name):
    print(f"[{task_name}] Started.")
    net = Network_4G()
    mqtt_client = MQTTClient("UniKnect_Gateway_01", "mqtt.heclouds.com", port=1883)
    
    while True:
        # 状态机：INIT -> NET_OK -> CONNECTED -> PUBLISH -> RETRY
        if not net.is_connected():
            sys_status["net_ok"] = False
            sys_status["mqtt_ok"] = False
            print(f"[{task_name}] Waiting for 4G network...")
            net.reconnect()
            time.sleep(3)
            continue
        
        sys_status["net_ok"] = True
        
        if not sys_status["mqtt_ok"]:
            try:
                mqtt_client.connect()
                sys_status["mqtt_ok"] = True
                print(f"[{task_name}] MQTT Connected to OneNET.")
            except:
                print(f"[{task_name}] MQTT Connect Failed. Retry...")
                time.sleep(5)
                continue
        
        # 处于 PUBLISH 状态
        payload = dequeue(publish_queue)
        if payload:
            try:
                # 发送并要求 QoS=1 确认
                mqtt_client.publish(ONENET_TOPIC, payload, qos=1)
                print(f"[{task_name}] Published: {payload}")
            except Exception as e:
                print(f"[{task_name}] Publish Failed! Network drop? {e}")
                sys_status["mqtt_ok"] = False
                # 发送失败，推入缓存队列，触发断点缓存
                enqueue(cache_queue, payload)
        else:
            time.sleep(0.5)

# =====================================================================
# 4. 断点缓存与自适应补发任务 (SD Cache Task)
# =====================================================================
def sd_cache_task(task_name):
    print(f"[{task_name}] Started.")
    
    while True:
        # 逻辑分支 1：网络异常，触发缓存写入 (N 分支)
        failed_payload = dequeue(cache_queue)
        if failed_payload:
            try:
                # 调用移远原生 File API 追加写入 SD 卡
                with File.open(CACHE_FILE_PATH, "a") as f:
                    f.write(failed_payload + "\n")
                print(f"[{task_name}] Offline Cache Saved to SD.")
            except Exception as e:
                print(f"[{task_name}] SD Write Error: {e}")
        
        # 逻辑分支 2：网络恢复，触发自动补发 (Y 分支)
        if sys_status["mqtt_ok"] and sys_status["net_ok"]:
            try:
                if File.exists(CACHE_FILE_PATH):
                    print(f"[{task_name}] Network recovered! Processing SD Cache...")
                    with File.open(CACHE_FILE_PATH, "r") as f:
                        lines = f.readlines()
                    
                    if lines:
                        for line in lines:
                            # 重新压入发布队列最前端 (或通过 MQTT 直接发)
                            enqueue(publish_queue, line.strip())
                            time.sleep(0.1) # 补发间隔，防拥塞
                        
                        # 补发完毕，删除缓存文件
                        File.remove(CACHE_FILE_PATH)
                        print(f"[{task_name}] Cache cleared successfully.")
            except Exception as e:
                print(f"[{task_name}] SD Read/Delete Error: {e}")
                
        time.sleep(2) # 定期检查

"""
@file    main.py
@brief   UniKnect Pro 网关入口文件 (MicroPython)
@details 负责初始化系统硬件并启动 FreeRTOS 核心任务调度。
"""

import _thread
import time
from edge_core import sensor_task, edge_task, mqtt_task, sd_cache_task

def sys_init():
    print("========================================")
    print("UniKnect Pro Water Conservancy Gateway")
    print("Initializing Hardware...")
    # 实际项目中这里会调用 GPIO/I2C/SPI 等底层初始化
    time.sleep(1)
    print("Hardware Init OK.")
    print("========================================")

def main():
    # 1. 硬件外设初始化
    sys_init()
    
    # 2. 创建并启动 FreeRTOS 任务
    print("Starting RTOS Tasks...")
    
    try:
        # 启动传感采集与 LoRa 轮询任务
        _thread.start_new_thread(sensor_task, ("Task-Sensor",))
        
        # 启动边缘融合处理任务
        _thread.start_new_thread(edge_task, ("Task-Edge",))
        
        # 启动云端 MQTT 状态机任务
        _thread.start_new_thread(mqtt_task, ("Task-MQTT",))
        
        # 启动 SD 卡断点缓存补发任务
        _thread.start_new_thread(sd_cache_task, ("Task-SD-Cache",))
        
    except Exception as e:
        print("Error starting tasks:", e)

    # 3. 主线程守护
    while True:
        # 主线程可用于监控任务存活状态或执行看门狗喂狗
        time.sleep(10)

if __name__ == "__main__":
    main()

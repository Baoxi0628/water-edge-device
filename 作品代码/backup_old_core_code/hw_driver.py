"""
@file    hw_driver.py
@brief   UniKnect Pro 网关硬件外设驱动层 (MicroPython)
@details 提供给 edge_core.py 使用的底层硬件抽象接口，
         包含 LoRa UART 交互、ADC 电池采样、LCD 显示和 4G 蜂窝网络驻网控制。
"""

from machine import UART, ADC, Pin
import time
import dataCall # 移远专属 4G 驻网 API
from lcd import LCD # 假设存在移远配套的 lcd 驱动库

class LoRa_UART:
    """LoRa 通信串口驱动封装 (透传模式)"""
    def __init__(self, uart_id=1, baudrate=9600, tx_pin=4, rx_pin=5):
        # 实际管脚根据 UniKnect Pro 硬件配置
        self.uart = UART(uart_id, baudrate, tx=tx_pin, rx=rx_pin)
        print("[HW_Driver] LoRa UART Initialized.")

    def write(self, data):
        """发送数据给次节点"""
        self.uart.write(data)

    def any(self):
        """检查是否有收到次节点回复"""
        return self.uart.any()

    def read(self):
        """读取次节点发来的所有字节"""
        return self.uart.read()

class ADC_Battery:
    """UPS 电池电压 ADC 采样封装"""
    def __init__(self, adc_pin=Pin.ADC0):
        self.adc = ADC(adc_pin)
        # 假设参考电压 3.3V，ADC 为 12-bit (4095)
        # 假设硬件分压网络为 1:1，即真实电压 = ADC电压 * 2
        print("[HW_Driver] ADC Battery Initialized.")

    def read_mv(self):
        """读取并计算真实电池电压(mV)"""
        raw_val = self.adc.read()
        voltage_mv = (raw_val * 3300 // 4095) * 2
        return voltage_mv

class LCD_Display:
    """本地 TFT LCD 增量刷新显示封装"""
    def __init__(self):
        try:
            self.disp = LCD()
            self.disp.init()
            self.disp.clear(self.disp.BLACK)
            self.disp.text("UniKnect Pro", 10, 10, self.disp.WHITE)
            self.disp.text("Water Gateway", 10, 30, self.disp.WHITE)
            print("[HW_Driver] LCD Initialized.")
        except Exception as e:
            print("[HW_Driver] LCD Init Failed:", e)
            self.disp = None
            
        self.last_water = -1
        self.last_temp = -1
        self.last_q_len = -1

    def update(self, water_level, temp_c, q_len):
        """增量刷新 LCD，避免全屏闪烁"""
        if not self.disp:
            return

        # 仅当数据变化时才刷新对应的行
        if water_level != self.last_water:
            self.disp.fill_rect(10, 60, 120, 16, self.disp.BLACK)
            self.disp.text(f"Water: {water_level}mm", 10, 60, self.disp.CYAN)
            self.last_water = water_level

        if temp_c != self.last_temp:
            self.disp.fill_rect(10, 80, 120, 16, self.disp.BLACK)
            self.disp.text(f"Temp: {temp_c}C", 10, 80, self.disp.YELLOW)
            self.last_temp = temp_c

        if q_len != self.last_q_len:
            self.disp.fill_rect(10, 100, 120, 16, self.disp.BLACK)
            self.disp.text(f"Queue: {q_len}", 10, 100, self.disp.RED if q_len > 10 else self.disp.GREEN)
            self.last_q_len = q_len

class Network_4G:
    """蜂窝网络驻网与数据拨号封装"""
    def __init__(self, profile_idx=1):
        self.profile = profile_idx
        print("[HW_Driver] 4G Network Init...")
        self.reconnect()

    def is_connected(self):
        """检查 4G 数据拨号状态"""
        # dataCall.getInfo 返回拨号信息，如果 IP 存在则认为已联网
        info = dataCall.getInfo(self.profile, 0)
        if info and len(info) > 2 and info[2] != "0.0.0.0":
            return True
        return False

    def reconnect(self):
        """执行 4G 驻网拨号"""
        print("[HW_Driver] Activating Data Call...")
        # 激活 PDP 上下文
        ret = dataCall.start(self.profile, 0, "cmnet", "", "", 0)
        if ret == 0:
            print("[HW_Driver] 4G Network Ready.")
        else:
            print(f"[HW_Driver] 4G Network Failed (code {ret}).")

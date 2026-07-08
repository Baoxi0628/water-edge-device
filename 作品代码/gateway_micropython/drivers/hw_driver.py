"""
@file    hw_driver.py
@brief   网关硬件抽象层
"""

import time

from config import DISPLAY_CONFIG, LORA_CONFIG, POWER_CONFIG

try:
    from machine import UART, ADC
except ImportError:
    UART = None
    ADC = None

try:
    import dataCall
except ImportError:
    dataCall = None

try:
    from lcd import LCD
except ImportError:
    LCD = None


class LoRaUART(object):
    def __init__(self):
        self.uart = None
        if UART:
            self.uart = UART(
                LORA_CONFIG["uart_id"],
                LORA_CONFIG["baudrate"],
                tx=LORA_CONFIG["tx_pin"],
                rx=LORA_CONFIG["rx_pin"],
            )

    def write(self, data):
        if self.uart:
            self.uart.write(data)

    def any(self):
        if not self.uart:
            return 0
        return self.uart.any()

    def read(self):
        if not self.uart:
            return None
        return self.uart.read()


class BatteryMonitor(object):
    def __init__(self):
        self.adc = ADC(POWER_CONFIG["adc_pin"]) if ADC else None

    def read_mv(self):
        if not self.adc:
            return 4000
        raw_val = self.adc.read()
        return (
            raw_val
            * POWER_CONFIG["adc_ref_mv"]
            // POWER_CONFIG["adc_resolution"]
            * POWER_CONFIG["divider_ratio"]
        )

    def is_low_power(self):
        return self.read_mv() < POWER_CONFIG["low_battery_mv"]


class LCDDisplay(object):
    def __init__(self):
        self.disp = None
        self.last_lines = {}
        if LCD:
            try:
                self.disp = LCD()
                self.disp.init()
                self.disp.clear(self.disp.BLACK)
                self.disp.text(DISPLAY_CONFIG["title_1"], 10, 10, self.disp.WHITE)
                self.disp.text(DISPLAY_CONFIG["title_2"], 10, 28, self.disp.WHITE)
            except Exception:
                self.disp = None

    def draw_line(self, row, text, color=None):
        if not self.disp:
            return
        if self.last_lines.get(row) == text:
            return
        y = 52 + row * 18
        self.disp.fill_rect(8, y, 150, 16, self.disp.BLACK)
        self.disp.text(text, 10, y, color if color is not None else self.disp.GREEN)
        self.last_lines[row] = text

    def update_runtime(self, water, temp, queue_len, net_ok):
        if not self.disp:
            return
        self.draw_line(0, "Water:{}mm".format(water), self.disp.CYAN)
        self.draw_line(1, "Temp:{}C".format(temp), self.disp.YELLOW)
        self.draw_line(2, "Queue:{}".format(queue_len), self.disp.WHITE)
        status = "NET:OK" if net_ok else "NET:DOWN"
        color = self.disp.GREEN if net_ok else self.disp.RED
        self.draw_line(3, status, color)


class Network4G(object):
    def __init__(self, profile=1):
        self.profile = profile

    def is_connected(self):
        if not dataCall:
            return True
        info = dataCall.getInfo(self.profile, 0)
        return bool(info and len(info) > 2 and info[2] != "0.0.0.0")

    def reconnect(self):
        if not dataCall:
            return 0
        return dataCall.start(self.profile, 0, "cmnet", "", "", 0)

    def wait_ready(self, retry=3, delay_s=2):
        for _ in range(retry):
            if self.is_connected():
                return True
            self.reconnect()
            time.sleep(delay_s)
        return self.is_connected()


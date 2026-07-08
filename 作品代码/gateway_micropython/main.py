"""
@file    main.py
@brief   网关主入口
"""

import time

from edge_core import GatewayRuntime


def sys_init():
    print("=" * 48)
    print("UniKnect Pro Water Conservancy Gateway")
    print("System init: GPIO / ADC / I2C / SPI / UART / LCD / SD")
    print("=" * 48)


def main():
    sys_init()
    runtime = GatewayRuntime()
    runtime.start()

    while True:
        time.sleep(10)


if __name__ == "__main__":
    main()


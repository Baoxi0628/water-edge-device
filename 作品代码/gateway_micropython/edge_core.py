"""
@file    edge_core.py
@brief   网关 RTOS 风格核心调度
"""

import _thread
import time

from config import CACHE_CONFIG, LORA_CONFIG
from drivers.hw_driver import BatteryMonitor, LCDDisplay, LoRaUART, Network4G
from protocols.lora_protocol import LoRaProtocol
from services.cache_manager import CacheManager
from services.onenet_client import OneNetClient
from services.sensor_filter import SensorFusionService


class SimpleQueue(object):
    def __init__(self):
        self.items = []
        self.lock = _thread.allocate_lock()

    def put(self, item):
        with self.lock:
            self.items.append(item)

    def get(self):
        with self.lock:
            if not self.items:
                return None
            return self.items.pop(0)

    def size(self):
        with self.lock:
            return len(self.items)


class GatewayRuntime(object):
    def __init__(self):
        self.raw_queue = SimpleQueue()
        self.publish_queue = SimpleQueue()
        self.failed_queue = SimpleQueue()
        self.net = Network4G()
        self.lora = LoRaUART()
        self.display = LCDDisplay()
        self.battery = BatteryMonitor()
        self.cache = CacheManager()
        self.fusion = SensorFusionService()
        self.cloud = OneNetClient()
        self.state = {
            "net_ok": False,
            "mqtt_ok": False,
            "last_error": "",
        }

    def start(self):
        _thread.start_new_thread(self.sensor_task, ())
        _thread.start_new_thread(self.edge_task, ())
        _thread.start_new_thread(self.mqtt_task, ())
        _thread.start_new_thread(self.cache_task, ())

    def sensor_task(self):
        while True:
            for node_addr in LORA_CONFIG["node_list"]:
                frame = LoRaProtocol.build_poll_frame(node_addr)
                self.lora.write(frame)
                start = time.ticks_ms()
                while time.ticks_diff(time.ticks_ms(), start) < LORA_CONFIG["response_timeout_ms"]:
                    if self.lora.any():
                        resp = self.lora.read()
                        parsed = LoRaProtocol.parse_response_frame(resp)
                        if parsed.get("status") == "ok":
                            parsed["recv_ts"] = time.ticks_ms()
                            self.raw_queue.put(parsed)
                        else:
                            self.state["last_error"] = parsed.get("msg", "parse error")
                        break
                    time.sleep_ms(50)
            time.sleep_ms(LORA_CONFIG["poll_interval_ms"])

    def edge_task(self):
        while True:
            packet = self.raw_queue.get()
            if not packet:
                time.sleep_ms(100)
                continue

            gateway_vbat = self.battery.read_mv()
            payload = self.fusion.normalize(packet, gateway_vbat, packet["recv_ts"])
            payload_str = self.fusion.dumps(payload)
            self.publish_queue.put(payload_str)
            self.display.update_runtime(
                payload["params"]["waterLevel"]["value"],
                payload["params"]["temperature"]["value"],
                self.publish_queue.size(),
                self.state["net_ok"],
            )

    def mqtt_task(self):
        while True:
            if not self.net.wait_ready(retry=1, delay_s=1):
                self.state["net_ok"] = False
                self.state["mqtt_ok"] = False
                time.sleep(2)
                continue

            self.state["net_ok"] = True
            if not self.state["mqtt_ok"]:
                try:
                    self.cloud.connect()
                    self.state["mqtt_ok"] = True
                except Exception as exc:
                    self.state["last_error"] = "mqtt connect: {}".format(exc)
                    self.state["mqtt_ok"] = False
                    time.sleep(3)
                    continue

            payload = self.publish_queue.get()
            if not payload:
                time.sleep_ms(200)
                continue

            try:
                self.cloud.publish_payload(payload)
            except Exception as exc:
                self.state["mqtt_ok"] = False
                self.state["last_error"] = "publish fail: {}".format(exc)
                self.failed_queue.put(payload)

    def cache_task(self):
        while True:
            failed = self.failed_queue.get()
            if failed:
                self.cache.append(failed)

            if self.state["net_ok"] and self.state["mqtt_ok"]:
                history = self.cache.read_all()
                if history:
                    resend_count = 0
                    for item in history:
                        self.publish_queue.put(item)
                        resend_count += 1
                        if resend_count >= CACHE_CONFIG["resend_batch_size"]:
                            break
                        time.sleep_ms(CACHE_CONFIG["resend_interval_ms"])
                    if resend_count >= len(history):
                        self.cache.clear()

            time.sleep(2)


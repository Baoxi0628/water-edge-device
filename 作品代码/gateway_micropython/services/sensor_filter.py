"""
@file    sensor_filter.py
@brief   传感融合与滤波
"""

import json

from config import SENSOR_LIMITS


class SlidingWindowFilter(object):
    def __init__(self, size=5):
        self.size = size
        self.buffers = {}

    def push(self, key, value):
        buf = self.buffers.get(key, [])
        buf.append(value)
        if len(buf) > self.size:
            buf.pop(0)
        self.buffers[key] = buf
        return sum(buf) / len(buf)


def clamp(value, min_val, max_val, fallback=0):
    if value < min_val or value > max_val:
        return fallback
    return value


class SensorFusionService(object):
    def __init__(self):
        self.filter = SlidingWindowFilter(size=5)

    def normalize(self, packet, gateway_vbat_mv, ticks_ms):
        water = clamp(packet["water_level"], SENSOR_LIMITS["water_min"], SENSOR_LIMITS["water_max"])
        rain = clamp(packet["rain_pulses"], 0, SENSOR_LIMITS["rain_max"])
        flow = clamp(packet["flow_pulses"], 0, SENSOR_LIMITS["flow_max"])
        temp = clamp(packet["temp_c"], SENSOR_LIMITS["temp_min"], SENSOR_LIMITS["temp_max"])
        hum = clamp(packet["humidity"], SENSOR_LIMITS["hum_min"], SENSOR_LIMITS["hum_max"])

        water_avg = round(self.filter.push("water", water), 1)
        temp_avg = round(self.filter.push("temp", temp), 1)
        hum_avg = round(self.filter.push("hum", hum), 1)

        return {
            "id": str(ticks_ms),
            "version": "1.0",
            "params": {
                "nodeAddr": {"value": packet["node_addr"]},
                "waterLevel": {"value": water_avg},
                "rainPulse": {"value": rain},
                "flowFreq": {"value": flow},
                "temperature": {"value": temp_avg},
                "humidity": {"value": hum_avg},
                "nodeVbat": {"value": packet["node_vbat_mv"]},
                "gatewayVbat": {"value": gateway_vbat_mv},
            },
        }

    def dumps(self, payload):
        return json.dumps(payload)


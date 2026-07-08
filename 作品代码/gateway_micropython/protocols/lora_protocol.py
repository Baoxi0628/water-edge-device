"""
@file    lora_protocol.py
@brief   LoRa 轮询协议层
"""

import ustruct

FRAME_HEADER = 0xAA
FRAME_TAIL = 0x55
CMD_POLL_REQ = 0xA1
CMD_POLL_RES = 0xA2


class LoRaProtocol(object):
    @staticmethod
    def calc_crc16(data, length=None):
        if length is None:
            length = len(data)
        crc = 0xFFFF
        for i in range(length):
            crc ^= data[i]
            for _ in range(8):
                if crc & 0x0001:
                    crc = (crc >> 1) ^ 0xA001
                else:
                    crc >>= 1
        return crc & 0xFFFF

    @staticmethod
    def build_poll_frame(node_addr):
        payload = bytearray([FRAME_HEADER, node_addr, CMD_POLL_REQ])
        crc = LoRaProtocol.calc_crc16(payload)
        return payload + ustruct.pack("<HB", crc, FRAME_TAIL)

    @staticmethod
    def verify_frame(raw_bytes):
        if not raw_bytes or len(raw_bytes) < 6:
            return False, "frame too short"
        if raw_bytes[0] != FRAME_HEADER or raw_bytes[-1] != FRAME_TAIL:
            return False, "bad boundary"
        payload_len = len(raw_bytes) - 3
        calc_crc = LoRaProtocol.calc_crc16(raw_bytes, payload_len)
        recv_crc = ustruct.unpack("<H", raw_bytes[payload_len:payload_len + 2])[0]
        if calc_crc != recv_crc:
            return False, "crc mismatch"
        return True, ""

    @staticmethod
    def parse_response_frame(raw_bytes):
        ok, msg = LoRaProtocol.verify_frame(raw_bytes)
        if not ok:
            return {"status": "error", "msg": msg}
        if raw_bytes[2] != CMD_POLL_RES:
            return {"status": "error", "msg": "unexpected command"}

        fields = ustruct.unpack("<HHHhHH", raw_bytes[3:15])
        return {
            "status": "ok",
            "node_addr": raw_bytes[1],
            "water_level": fields[0],
            "rain_pulses": fields[1],
            "flow_pulses": fields[2],
            "temp_c": fields[3] / 10.0,
            "humidity": fields[4] / 10.0,
            "node_vbat_mv": fields[5],
        }


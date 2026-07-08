"""
@file    lora_protocol.py
@brief   UniKnect Pro 网关侧 LoRa 轮询通信协议封装
@details 该模块被 edge_core.py 的 sensor_task 调用，负责协议打包、拆包与 CRC16 校验。
"""

import ustruct

# --- 协议常量定义 ---
FRAME_HEADER = 0xAA
FRAME_TAIL   = 0x55
CMD_POLL_REQ = 0xA1  # 网关轮询请求码
CMD_POLL_RES = 0xA2  # 次节点应答数据码

class LoRaProtocol:
    
    @staticmethod
    def calc_crc16(data, length):
        """
        计算 Modbus CRC16 (多项式 0xA001)
        用于野外复杂环境下的数据防错校验
        """
        crc = 0xFFFF
        for i in range(length):
            crc ^= data[i]
            for _ in range(8):
                if crc & 1:
                    crc = (crc >> 1) ^ 0xA001
                else:
                    crc >>= 1
        return crc

    @staticmethod
    def build_poll_frame(node_addr):
        """
        构造下发给次节点的轮询请求帧
        帧格式: [头(1)] [地址(1)] [命令(1)] [CRC(2)] [尾(1)]
        """
        # 先构造前3个字节计算 CRC
        payload = bytearray([FRAME_HEADER, node_addr, CMD_POLL_REQ])
        crc = LoRaProtocol.calc_crc16(payload, 3)
        
        # 将 CRC (小端模式) 和 帧尾 追加到帧末尾
        frame = payload + ustruct.pack("<HB", crc, FRAME_TAIL)
        return frame

    @staticmethod
    def parse_response_frame(raw_bytes):
        """
        解析次节点发回的应答数据帧
        帧格式: [头(1)] [地址(1)] [命令(1)] [水位(2)] [雨量(2)] [流量(2)] 
                [温度(2)] [湿度(2)] [电池(2)] [CRC(2)] [尾(1)]
        共计 18 字节。
        """
        if not raw_bytes or len(raw_bytes) < 18:
            return {"status": "error", "msg": "Frame too short"}
            
        if raw_bytes[0] != FRAME_HEADER or raw_bytes[-1] != FRAME_TAIL:
            return {"status": "error", "msg": "Invalid header or tail"}
            
        if raw_bytes[2] != CMD_POLL_RES:
            return {"status": "error", "msg": "Invalid command code"}

        # 提取 Payload 计算 CRC (不包含最后 3 字节：CRC 和 尾)
        payload_len = len(raw_bytes) - 3
        calc_crc = LoRaProtocol.calc_crc16(raw_bytes, payload_len)
        
        # 提取帧内的 CRC16 (小端模式)
        frame_crc = ustruct.unpack("<H", raw_bytes[payload_len:payload_len+2])[0]
        
        if calc_crc != frame_crc:
            return {"status": "error", "msg": f"CRC mismatch: calc={calc_crc}, frame={frame_crc}"}
            
        # CRC 校验通过，提取传感器数据字典
        sensor_data = ustruct.unpack("<HHHhHH", raw_bytes[3:15])
        
        return {
            "status": "ok",
            "node_addr": raw_bytes[1],
            "water_level": sensor_data[0],
            "rain_pulses": sensor_data[1],
            "flow_pulses": sensor_data[2],
            "temp_c": sensor_data[3] / 10.0,
            "humidity": sensor_data[4] / 10.0,
            "vbat_mv": sensor_data[5]
        }

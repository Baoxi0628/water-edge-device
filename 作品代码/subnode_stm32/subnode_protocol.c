/**
 * @file    subnode_protocol.c
 * @brief   次节点协议与 CRC16 工具函数
 */

#include "stm32f1xx_hal.h"

uint16_t Calculate_CRC16(uint8_t *data, uint16_t len) {
    uint16_t crc = 0xFFFF;
    for (uint16_t i = 0; i < len; i++) {
        crc ^= data[i];
        for (uint8_t j = 0; j < 8; j++) {
            if (crc & 0x0001) {
                crc = (crc >> 1) ^ 0xA001;
            } else {
                crc >>= 1;
            }
        }
    }
    return crc;
}

uint8_t Verify_Poll_Request(uint8_t *buf, uint16_t len, uint8_t node_addr) {
    uint16_t crc_calc = 0;
    uint16_t crc_recv = 0;
    if (len < 6) {
        return 0;
    }
    if (buf[0] != 0xAA || buf[len - 1] != 0x55) {
        return 0;
    }
    if (buf[1] != node_addr || buf[2] != 0xA1) {
        return 0;
    }
    crc_calc = Calculate_CRC16(buf, 3);
    crc_recv = (uint16_t)buf[3] | ((uint16_t)buf[4] << 8);
    return crc_calc == crc_recv;
}


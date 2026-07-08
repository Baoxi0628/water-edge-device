/**
 * @file    aht20_driver.c
 * @brief   AHT20 温湿度传感器 I2C 驱动示例
 */

#include "sensor_hal.h"

extern I2C_HandleTypeDef hi2c1;

#define AHT20_I2C_ADDR  (0x38 << 1)

void AHT20_Read(int16_t *temp, uint16_t *hum) {
    uint8_t cmd[3] = {0xAC, 0x33, 0x00};
    uint8_t data[6] = {0};
    
    // 1. 触发测量
    HAL_I2C_Master_Transmit(&hi2c1, AHT20_I2C_ADDR, cmd, 3, 100);
    HAL_Delay(80);
    
    // 2. 读取数据
    HAL_I2C_Master_Receive(&hi2c1, AHT20_I2C_ADDR, data, 6, 100);
    
    // 3. 解析湿度 (20bit)
    uint32_t hum_raw = ((uint32_t)data[1] << 12) | ((uint32_t)data[2] << 4) | ((data[3] >> 4) & 0x0F);
    *hum = (uint16_t)((hum_raw * 1000) / 1048576); // 0.1% RH
    
    // 4. 解析温度 (20bit)
    uint32_t temp_raw = ((uint32_t)(data[3] & 0x0F) << 16) | ((uint32_t)data[4] << 8) | data[5];
    int32_t temp_c = ((temp_raw * 2000) / 1048576) - 500; // 0.1°C
    *temp = (int16_t)temp_c;
}

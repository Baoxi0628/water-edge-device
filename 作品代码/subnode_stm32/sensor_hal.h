/**
 * @file    sensor_hal.h
 * @brief   次节点硬件抽象层头文件
 * @details 对外提供次节点各模块的函数声明与宏定义
 */

#ifndef __SENSOR_HAL_H
#define __SENSOR_HAL_H

#ifdef __cplusplus
extern "C" {
#endif

#include "stm32f1xx_hal.h"

// --- 管脚定义 (根据实际硬件调整) ---
#define RAIN_SENSOR_PIN    GPIO_PIN_0
#define RAIN_SENSOR_PORT   GPIOA
#define FLOW_SENSOR_PIN    GPIO_PIN_1
#define FLOW_SENSOR_PORT   GPIOA

// --- 函数声明 ---
void SubNode_Init(void);
void LoRa_Init(void);
void LoRa_Transmit(uint8_t *buffer, uint8_t size);
void AHT20_Read(int16_t *temp, uint16_t *hum);
uint16_t Calculate_CRC16(uint8_t *data, uint16_t len);
uint8_t Verify_Poll_Request(uint8_t *buf, uint16_t len, uint8_t node_addr);

// --- 外设初始化声明 (由 STM32CubeMX 生成) ---
void SystemClock_Config(void);
void MX_GPIO_Init(void);
void MX_ADC1_Init(void);
void MX_I2C1_Init(void);
void MX_USART2_UART_Init(void);

#ifdef __cplusplus
}
#endif

#endif

/**
 * @file    app_main.c
 * @brief   次节点应用层入口与初始化
 * @details 此文件用于演示系统初始化流程，实际 main 函数在 subnode_sensor.c 中
 */

#include "sensor_hal.h"

// 次节点地址配置 (可在 config 中定义，此处直接硬编码演示)
#define THIS_NODE_ADDR 0x01

// 全局句柄声明 (由 STM32CubeMX 生成)
UART_HandleTypeDef huart2;
ADC_HandleTypeDef hadc1;
I2C_HandleTypeDef hi2c1;
SPI_HandleTypeDef hspi1;

// 空实现：实际项目中由 STM32CubeMX 生成
void SystemClock_Config(void) { }
void MX_GPIO_Init(void) { }
void MX_ADC1_Init(void) { }
void MX_I2C1_Init(void) { }
void MX_USART2_UART_Init(void) { }

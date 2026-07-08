/**
 * @file    subnode_lora.c
 * @brief   水利次节点 LoRa 射频模块 (SX1278) 底层 SPI 驱动
 * @details 负责次节点底层通过 SPI 总线与 LoRa 射频芯片通信，
 *          实现数据的物理层发送与接收配置，对应技术报告中 LoRa 星型组网的硬件支撑。
 */

#include "stm32f1xx_hal.h"

// --- 硬件管脚与 SPI 句柄声明 ---
extern SPI_HandleTypeDef hspi1;
#define LORA_NSS_PORT    GPIOA
#define LORA_NSS_PIN     GPIO_PIN_4
#define LORA_RESET_PORT  GPIOB
#define LORA_RESET_PIN   GPIO_PIN_0

// --- SX1278 寄存器宏定义 ---
#define REG_FIFO                 0x00
#define REG_OP_MODE              0x01
#define REG_FIFO_ADDR_PTR        0x0D
#define REG_FIFO_TX_BASE_ADDR    0x0E
#define REG_FIFO_RX_BASE_ADDR    0x0F
#define REG_IRQ_FLAGS            0x12
#define REG_PAYLOAD_LENGTH       0x22

#define MODE_LONG_RANGE_MODE     0x80
#define MODE_SLEEP               0x00
#define MODE_STDBY               0x01
#define MODE_TX                  0x03
#define MODE_RXCONTINUOUS        0x05

/**
 * @brief 读写 SX1278 寄存器底层封装 (SPI)
 */
uint8_t SX1278_SPI_ReadWrite(uint8_t data) {
    uint8_t rx_data = 0;
    HAL_SPI_TransmitReceive(&hspi1, &data, &rx_data, 1, 100);
    return rx_data;
}

void SX1278_WriteReg(uint8_t addr, uint8_t value) {
    HAL_GPIO_WritePin(LORA_NSS_PORT, LORA_NSS_PIN, GPIO_PIN_RESET);
    SX1278_SPI_ReadWrite(addr | 0x80); // 最高位置 1 表示写操作
    SX1278_SPI_ReadWrite(value);
    HAL_GPIO_WritePin(LORA_NSS_PORT, LORA_NSS_PIN, GPIO_PIN_SET);
}

uint8_t SX1278_ReadReg(uint8_t addr) {
    uint8_t value = 0;
    HAL_GPIO_WritePin(LORA_NSS_PORT, LORA_NSS_PIN, GPIO_PIN_RESET);
    SX1278_SPI_ReadWrite(addr & 0x7F); // 最高位置 0 表示读操作
    value = SX1278_SPI_ReadWrite(0x00);
    HAL_GPIO_WritePin(LORA_NSS_PORT, LORA_NSS_PIN, GPIO_PIN_SET);
    return value;
}

/**
 * @brief 初始化 LoRa 模块
 */
void LoRa_Init(void) {
    // 1. 硬件复位 SX1278
    HAL_GPIO_WritePin(LORA_RESET_PORT, LORA_RESET_PIN, GPIO_PIN_RESET);
    HAL_Delay(10);
    HAL_GPIO_WritePin(LORA_RESET_PORT, LORA_RESET_PIN, GPIO_PIN_SET);
    HAL_Delay(10);

    // 2. 进入休眠模式配置 LoRa 模式
    SX1278_WriteReg(REG_OP_MODE, MODE_SLEEP);
    HAL_Delay(10);
    SX1278_WriteReg(REG_OP_MODE, MODE_LONG_RANGE_MODE | MODE_STDBY);

    // 3. 配置频率、扩频因子(SF)、带宽(BW)等射频参数 (此处略写配置细节)
    // SX1278_WriteReg(REG_FRF_MSB, 0x6C); // 433MHz
    
    // 4. 设置 FIFO 基地址
    SX1278_WriteReg(REG_FIFO_TX_BASE_ADDR, 0x00);
    SX1278_WriteReg(REG_FIFO_RX_BASE_ADDR, 0x00);
}

/**
 * @brief 发送 LoRa 数据包 (物理层)
 * 供 subnode_sensor.c 在收到网关轮询时调用
 */
void LoRa_Transmit(uint8_t *buffer, uint8_t size) {
    // 1. 进入待机模式
    SX1278_WriteReg(REG_OP_MODE, MODE_LONG_RANGE_MODE | MODE_STDBY);
    
    // 2. 设置 FIFO 指针到 TX 基地址
    SX1278_WriteReg(REG_FIFO_ADDR_PTR, 0x00);
    
    // 3. 写入数据到 FIFO
    HAL_GPIO_WritePin(LORA_NSS_PORT, LORA_NSS_PIN, GPIO_PIN_RESET);
    SX1278_SPI_ReadWrite(REG_FIFO | 0x80);
    for (uint8_t i = 0; i < size; i++) {
        SX1278_SPI_ReadWrite(buffer[i]);
    }
    HAL_GPIO_WritePin(LORA_NSS_PORT, LORA_NSS_PIN, GPIO_PIN_SET);
    
    // 4. 配置包长度
    SX1278_WriteReg(REG_PAYLOAD_LENGTH, size);
    
    // 5. 进入发送模式
    SX1278_WriteReg(REG_OP_MODE, MODE_LONG_RANGE_MODE | MODE_TX);
    
    // 6. 轮询等待发送完成 (实际应用中多用 DIO0 中断引脚处理)
    while ((SX1278_ReadReg(REG_IRQ_FLAGS) & 0x08) == 0) {
        HAL_Delay(1);
    }
    
    // 7. 清除中断标志并切回接收模式等待下一次轮询
    SX1278_WriteReg(REG_IRQ_FLAGS, 0x08);
    SX1278_WriteReg(REG_OP_MODE, MODE_LONG_RANGE_MODE | MODE_RXCONTINUOUS);
}

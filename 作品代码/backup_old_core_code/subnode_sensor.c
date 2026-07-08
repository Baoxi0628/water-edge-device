/**
 * @file    subnode_sensor.c
 * @brief   水利次节点底层传感采集与 LoRa 通信模块 
 * @details 负责水位、雨量、流量等传感器的硬件级采集，并通过 UART(LoRa) 响应网关轮询
 *          该代码用于组会展示“传感采集模块”和“LoRa轮询模块”的底层实现逻辑。
 */

#include "stm32f1xx_hal.h"
#include "sensor_hal.h"

// --- 宏定义与结构体 ---
#define LORA_ADDR_THIS_NODE 0x01
#define CMD_POLL_REQUEST    0xA1
#define CMD_POLL_RESPONSE   0xA2

// 传感数据结构体 (与网关端解包格式对齐)
#pragma pack(1)
typedef struct {
    uint8_t  header;       // 帧头 0xAA
    uint8_t  node_addr;    // 节点地址
    uint8_t  cmd_code;     // 命令码
    uint16_t water_level;  // 水位 (mm)
    uint16_t rain_pulses;  // 雨量脉冲累加值
    uint16_t flow_pulses;  // 流量脉冲频率 (Hz)
    int16_t  temperature;  // 温度 (0.1℃)
    uint16_t humidity;     // 湿度 (0.1%)
    uint16_t vbat_mv;      // 节点电池电压 (mV)
    uint16_t crc16;        // CRC16校验
    uint8_t  tail;         // 帧尾 0x55
} SensorPayload_t;
#pragma pack()

// --- 全局变量 ---
volatile uint16_t g_rain_count = 0;  // 雨量计脉冲计数 (中断中更新)
volatile uint16_t g_flow_count = 0;  // 流量计脉冲计数 (中断中更新)
extern UART_HandleTypeDef huart2;    // LoRa 通信串口
extern ADC_HandleTypeDef hadc1;      // ADC 采集电池与模拟水位

uint8_t lora_rx_buffer[10];

/**
 * @brief 初始化次节点系统外设
 * 对应技术报告 2.3.2(1) 系统初始化模块
 */
void SubNode_Init(void) {
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();        // 初始化脉冲捕获中断引脚
    MX_ADC1_Init();        // 初始化水位与电压 ADC
    MX_I2C1_Init();        // 初始化温湿度 I2C
    MX_USART2_UART_Init(); // 初始化 LoRa 串口
    
    // 开启 LoRa 串口中断接收，等待网关轮询
    HAL_UART_Receive_IT(&huart2, lora_rx_buffer, 5);
}

/**
 * @brief 外部中断回调函数：处理脉冲型传感器 (雨量、流量)
 * 对应技术报告 2.3.2(2) 传感采集模块中的脉冲捕获
 */
void HAL_GPIO_EXTI_Callback(uint16_t GPIO_Pin) {
    // 简单的软件消抖逻辑
    static uint32_t last_rain_time = 0;
    uint32_t now = HAL_GetTick();

    if (GPIO_Pin == RAIN_SENSOR_PIN) {
        if ((now - last_rain_time) > 50) { // 50ms 消抖
            g_rain_count++;
            last_rain_time = now;
        }
    } 
    else if (GPIO_Pin == FLOW_SENSOR_PIN) {
        g_flow_count++; // 流量通常频率较高，可能采用定时器捕获，此处简化展示
    }
}

/**
 * @brief 采集所有现场数据
 */
void Collect_All_Sensors(SensorPayload_t *payload) {
    // 1. 读取温湿度 (I2C)
    AHT20_Read(&payload->temperature, &payload->humidity);

    // 2. 读取水位与电池电压 (ADC)
    HAL_ADC_Start(&hadc1);
    HAL_ADC_PollForConversion(&hadc1, 10);
    payload->water_level = HAL_ADC_GetValue(&hadc1); // 简化: ADC转毫米需根据传感器标定
    
    HAL_ADC_Start(&hadc1);
    HAL_ADC_PollForConversion(&hadc1, 10);
    payload->vbat_mv = (HAL_ADC_GetValue(&hadc1) * 3300) / 4095 * 2; // 假设有分压电阻

    // 3. 读取脉冲计数值并清零流量(频率)
    payload->rain_pulses = g_rain_count;
    payload->flow_pulses = g_flow_count;
    g_flow_count = 0; // 流量算作一段时间内的频率，雨量算作累计
}

/**
 * @brief LoRa 串口接收中断回调：响应网关轮询
 * 对应技术报告 2.3.2(3) LoRa 轮询模块 (主发从收防冲突)
 */
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart) {
    if (huart->Instance == USART2) {
        // 解析轮询帧：帧头 0xAA, 节点地址, 命令码 0xA1, CRC, 帧尾 0x55
        if (lora_rx_buffer[0] == 0xAA && 
            lora_rx_buffer[1] == LORA_ADDR_THIS_NODE && 
            lora_rx_buffer[2] == CMD_POLL_REQUEST) {
            
            SensorPayload_t tx_data = {0};
            tx_data.header = 0xAA;
            tx_data.node_addr = LORA_ADDR_THIS_NODE;
            tx_data.cmd_code = CMD_POLL_RESPONSE;
            tx_data.tail = 0x55;

            // 现场采样
            Collect_All_Sensors(&tx_data);

            // 计算 CRC16
            tx_data.crc16 = Calculate_CRC16((uint8_t*)&tx_data, sizeof(SensorPayload_t) - 3);

            // 通过 LoRa 模块发回网关
            HAL_UART_Transmit(&huart2, (uint8_t*)&tx_data, sizeof(SensorPayload_t), 100);
        }

        // 重新开启接收中断
        HAL_UART_Receive_IT(&huart2, lora_rx_buffer, 5);
    }
}

/**
 * @brief C程序入口
 */
int main(void) {
    SubNode_Init();
    
    // 次节点主循环极简，主要逻辑在中断中完成，以降低功耗
    while (1) {
        HAL_Delay(1000); 
        // 可在此处加入低功耗睡眠逻辑 (Stop/Standby Mode)
    }
}

# 水利现代化边缘智能网关 (UniKnect Pro) 作品代码
## 目录结构
```text
作品代码/
├─ gateway_micropython/   # UniKnect Pro 网关端代码 (MicroPython)
│  ├─ drivers/            # 硬件驱动层 (HW Drivers)
│  ├─ protocols/          # 协议层 (LoRa / MQTT)
│  ├─ services/           # 服务层 (滤波 / 缓存 / 云端同步)
│  ├─ config.py           # 全局配置文件
│  ├─ edge_core.py        # 边缘核心调度 (FreeRTOS 任务)
│  └─ main.py             # 网关入口
│
├─ subnode_stm32/         # 次节点感知层代码 (STM32 C 语言)
│  ├─ sensor_hal.h        # 统一硬件抽象头文件
│  ├─ app_main.c          # 次节点初始化与外设句柄声明
│  ├─ subnode_sensor.c    # 传感器采集与中断 (含 main 函数)
│  ├─ subnode_lora.c      # LoRa 射频 SPI 驱动 (SX1278)
│  ├─ subnode_protocol.c  # LoRa 协议帧处理与 CRC
│  └─ aht20_driver.c      # AHT20 温湿度 I2C 驱动
│
├─ frontend_dashboard/    # 前端大屏展示与设备管理
│  └─ src/                # Vue3 前端源码
│
└─ backup_old_core_code/  # (备份) 早期核心代码草稿
```

## 各模块功能说明
### 1. gateway_micropython
基于 **UniKnect Pro 开发板 + QuecPython** 的边缘网关核心代码，实现“低功耗多节点采集 + 弱网断点续传 + OneNET 云端同步”三位一体的高可靠闭环。
| 文件 | 功能描述 |
| :--- | :--- |
| `config.py` | 节点表、轮询周期、OneNET 三元组、SD 卡路径等全局配置 |
| `drivers/hw_driver.py` | 封装 `LoRaUART`、`BatteryMonitor`、`LCDDisplay`、`Network4G` 等硬件抽象 |
| `protocols/lora_protocol.py` | LoRa 帧组装、CRC16 校验、数据解包 |
| `services/sensor_filter.py` | 滑动滤波、异常值剔除、多源数据对齐 |
| `services/cache_manager.py` | SD 卡影子缓存的写入、读取、清理与补发控制 |
| `services/onenet_client.py` | MQTT 连接状态机与上报服务 |
| `edge_core.py` | 多任务调度：`Sensor Task` / `Edge Task` / `MQTT Task` / `Cache Task` |
| `main.py` | 系统入口与启动调度 |

### 2. subnode_stm32
基于 **STM32F103C8T6 + AHT20 温湿度 + 脉冲式雨量/流量计** 的低功耗感知节点代码，负责现场数据采集并通过 LoRa 响应网关轮询。
| 文件 | 功能描述 |
| :--- | :--- |
| `sensor_hal.h` | 统一头文件，包含管脚定义与所有模块函数声明 |
| `app_main.c` | 外设句柄声明与 STM32CubeMX 生成的初始化占位 |
| `subnode_sensor.c` | `HAL_GPIO_EXTI_Callback` 中断消抖、传感器读取、数据聚合 (含 main 函数) |
| `subnode_lora.c` | SPI 读写 SX1278 寄存器、Tx/Rx 模式切换、数据包发送 |
| `subnode_protocol.c` | CRC 计算、帧解析与响应逻辑 |
| `aht20_driver.c` | AHT20 温湿度 I2C 驱动示例 |

### 3. frontend_dashboard
基于 **Vue3 + Element Plus + ECharts** 的水利监测云平台界面，包含：
- 设备管理（网关与次节点在线状态）
- 实时监测大屏（水位、雨量、温度、流量趋势图）
- 弱网数据补发记录展示
- 告警配置与推送

## 高可靠特性
本系统针对野外水利场景做了多重高可靠性设计：
1. **通信可靠**：主发从收的 LoRa 星型轮询协议，避免信道碰撞；MQTT QoS=1 + 本地 SD 影子缓存
2. **供电可靠**：UPS 不间断供电，通过 `ADC_BAT` 实时监测电压并实现分级告警
3. **感知可靠**：脉冲消抖、滑动滤波与异常值剔除
4. **数据可靠**：从采集到上传全链路 CRC 校验；支持 SD 卡本地断点续传

## 组会 / 答辩重点代码展示
优先展示以下文件与核心函数：
| 文件 | 推荐展示函数/代码块 |
| :--- | :--- |
| `gateway_micropython/edge_core.py` | 四个 FreeRTOS 任务定义，以及 `cache_queue` 入队逻辑 |
| `gateway_micropython/services/cache_manager.py` | `append()`、`replay()` 与 `clear()` |
| `subnode_stm32/subnode_sensor.c` | `HAL_GPIO_EXTI_Callback()` 消抖与 `HAL_UART_RxCpltCallback()` 响应轮询 |
| `subnode_stm32/subnode_lora.c` | `SX1278_WriteReg()` 与 `LoRa_Transmit()` |

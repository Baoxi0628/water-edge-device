"""
@file    config.py
@brief   网关提交版配置文件
@details 集中维护 4G、MQTT、LoRa、缓存和调度参数，便于作品代码统一管理。
"""

DEVICE_ID = "UniKnect_Gateway_01"

MQTT_CONFIG = {
    "server": "mqtt.heclouds.com",
    "port": 1883,
    "client_id": DEVICE_ID,
    "username": "product_id",
    "password": "token_or_api_key",
    "publish_topic": "$sys/product/device/dp/post/json",
    "subscribe_topic": "$sys/product/device/cmd/request/+",
    "keepalive": 120,
}

LORA_CONFIG = {
    "uart_id": 1,
    "baudrate": 9600,
    "tx_pin": 4,
    "rx_pin": 5,
    "poll_interval_ms": 5000,
    "response_timeout_ms": 700,
    "node_list": [0x01, 0x02, 0x03],
}

POWER_CONFIG = {
    "adc_pin": 0,
    "adc_ref_mv": 3300,
    "adc_resolution": 4095,
    "divider_ratio": 2,
    "low_battery_mv": 3600,
}

CACHE_CONFIG = {
    "cache_file": "SD:cache_payload.txt",
    "cache_limit": 256,
    "resend_batch_size": 20,
    "resend_interval_ms": 100,
}

DISPLAY_CONFIG = {
    "title_1": "UniKnect Pro",
    "title_2": "Water Gateway",
}

SENSOR_LIMITS = {
    "water_min": 0,
    "water_max": 10000,
    "rain_max": 50000,
    "flow_max": 5000,
    "temp_min": -40.0,
    "temp_max": 85.0,
    "hum_min": 0.0,
    "hum_max": 100.0,
}


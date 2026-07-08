"""
@file    onenet_client.py
@brief   OneNET MQTT 客户端封装
"""

from config import MQTT_CONFIG

try:
    from umqtt import MQTTClient
except ImportError:
    MQTTClient = None


class OneNetClient(object):
    def __init__(self):
        self.client = None
        self.connected = False
        if MQTTClient:
            self.client = MQTTClient(
                MQTT_CONFIG["client_id"],
                MQTT_CONFIG["server"],
                port=MQTT_CONFIG["port"],
                user=MQTT_CONFIG["username"],
                password=MQTT_CONFIG["password"],
                keepalive=MQTT_CONFIG["keepalive"],
            )

    def connect(self):
        if not self.client:
            self.connected = True
            return True
        self.client.connect()
        self.connected = True
        return True

    def publish_payload(self, payload):
        if not self.connected:
            raise OSError("mqtt not connected")
        if not self.client:
            return True
        self.client.publish(MQTT_CONFIG["publish_topic"], payload, qos=1)
        return True

    def disconnect(self):
        if self.client and self.connected:
            try:
                self.client.disconnect()
            except Exception:
                pass
        self.connected = False


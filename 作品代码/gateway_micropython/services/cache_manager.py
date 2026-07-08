"""
@file    cache_manager.py
@brief   SD 影子存储管理
"""

from config import CACHE_CONFIG

try:
    from quectel import File
except ImportError:
    File = None


class CacheManager(object):
    def __init__(self):
        self.file_path = CACHE_CONFIG["cache_file"]

    def append(self, payload):
        if File:
            with File.open(self.file_path, "a") as fp:
                fp.write(payload + "\n")
            return
        with open(self.file_path.replace("SD:", "./"), "a", encoding="utf-8") as fp:
            fp.write(payload + "\n")

    def read_all(self):
        if File:
            if not File.exists(self.file_path):
                return []
            with File.open(self.file_path, "r") as fp:
                return [line.strip() for line in fp.readlines() if line.strip()]
        try:
            with open(self.file_path.replace("SD:", "./"), "r", encoding="utf-8") as fp:
                return [line.strip() for line in fp.readlines() if line.strip()]
        except OSError:
            return []

    def clear(self):
        if File:
            if File.exists(self.file_path):
                File.remove(self.file_path)
            return
        try:
            import os
            os.remove(self.file_path.replace("SD:", "./"))
        except OSError:
            pass


import json
import os
from dataclasses import dataclass
from loguru import logger

DEFAULT_DOWNLOAD_URL = ""


@dataclass
class SyncConfig:
    download_url: str = DEFAULT_DOWNLOAD_URL
    schedule_file: str = ""
    last_sync_time: str = ""
    last_error: str = ""


def load_config(plugin_dir: str) -> SyncConfig:
    config_path = os.path.join(plugin_dir, "config.json")
    try:
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info(f"配置已加载：{config_path}")
            return SyncConfig(
                download_url=data.get("download_url", DEFAULT_DOWNLOAD_URL),
                schedule_file=data.get("schedule_file", ""),
                last_sync_time=data.get("last_sync_time", ""),
                last_error=data.get("last_error", ""),
            )
        else:
            logger.warning("找不到配置文件，创建一个默认配置")
            cfg = SyncConfig()
            save_config(cfg, config_path)
            return cfg
    except Exception as e:
        logger.error(f"配置加载失败：{e}")
        return SyncConfig()


def save_config(config: SyncConfig, config_path: str) -> None:
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump({
            "download_url": config.download_url,
            "schedule_file": config.schedule_file,
            "last_sync_time": config.last_sync_time,
            "last_error": config.last_error,
        }, f, indent=2, ensure_ascii=False)
    logger.info(f"配置已保存：{config_path}")

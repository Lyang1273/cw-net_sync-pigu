import os
from datetime import datetime
from pathlib import Path
from ClassWidgets.SDK import CW2Plugin, PluginAPI
from loguru import logger
from .config import load_config, save_config
from .remote import fetch
from . import notify

SCHEDULES_DIR = "./configs/schedules"


class Plugin(CW2Plugin):
    def __init__(self, api: PluginAPI):
        super().__init__(api)
        self._config = load_config(self.plugin_dir)

    @property
    def plugin_dir(self):
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    def on_load(self):
        super().on_load()
        if self._config.download_url:
            self._download_and_replace()

    def on_unload(self):
        logger.info("NetworkSync unloaded")

    def _download_and_replace(self):
        url = self._config.download_url
        filename = self._config.schedule_file or url.rstrip("/").split("/")[-1] or "schedule.json"
        dest = os.path.join(SCHEDULES_DIR, filename)
        try:
            remote_bytes = fetch(url)
            if os.path.exists(dest) and Path(dest).read_bytes() == remote_bytes:
                self._config.last_error = ""
                logger.info(f"课表已是最新，跳过替换: {dest}")
            else:
                ask = notify.notify("更新课程表", "远程课程表有一些更改，你想要使用远程课程表替换本地课程表吗？", ["替换", "忽略"])
                if ask == "替换":
                    os.makedirs(SCHEDULES_DIR, exist_ok=True)
                    Path(dest).write_bytes(remote_bytes)
                    self._config.last_sync_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    self._config.last_error = ""
                    logger.info(f"课程表已更新: {dest}")
        except Exception as e:
            self._config.last_error = str(e)
            logger.error(f"课程表下载失败: {e}")
        save_config(self._config, os.path.join(self.plugin_dir, "config.json"))
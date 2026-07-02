import json
from dataclasses import asdict
from pathlib import Path

from app.config.app_settings import AppSettings
from app.settings import ROOT_DIR


class ConfigManager:
    def __init__(self):
        self.config_path = ROOT_DIR / "config.json"
        self.settings = AppSettings()

    def load(self):
        if not self.config_path.exists():
            self.save()
            return self.settings

        try:
            with open(self.config_path, "r", encoding="utf-8") as file:
                data = json.load(file)

            self.settings = AppSettings(**data)

        except Exception:
            self.settings = AppSettings()
            self.save()

        return self.settings

    def save(self):
        with open(self.config_path, "w", encoding="utf-8") as file:
            json.dump(
                asdict(self.settings),
                file,
                indent=4,
                ensure_ascii=False
            )

    def set_download_folder(self, folder: str):
        self.settings.download_folder = folder
        self.save()
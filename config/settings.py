from pathlib import Path
import json
import shutil


class Settings:

    def __init__(self):

        self.config_dir = Path(__file__).parent

        self.default_file = self.config_dir / "default_settings.json"

        self.settings_file = self.config_dir / "settings.json"

        self.data = {}

        self.load()

    # --------------------------------------------------

    def load(self):
        """读取配置文件"""

        # 第一次运行
        if not self.settings_file.exists():
            shutil.copy2(
                self.default_file,
                self.settings_file
            )

        # 读取默认配置
        with open(
            self.default_file,
            "r",
            encoding="utf-8"
        ) as f:
            default_data = json.load(f)

        # 读取用户配置
        with open(
            self.settings_file,
            "r",
            encoding="utf-8"
        ) as f:
            self.data = json.load(f)

        # 自动补充缺失项（软件升级时非常有用）
        updated = False

        for key, value in default_data.items():

            if key not in self.data:

                self.data[key] = value

                updated = True

        if updated:
            self.save()

    # --------------------------------------------------

    def save(self):
        """保存配置"""

        with open(
            self.settings_file,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                self.data,
                f,
                indent=4,
                ensure_ascii=False
            )

    # --------------------------------------------------

    def reset(self):
        """恢复默认配置"""

        shutil.copy2(
            self.default_file,
            self.settings_file
        )

        self.load()

    # --------------------------------------------------

    def get(self, key, default=None):

        return self.data.get(
            key,
            default
        )

    # --------------------------------------------------

    def set(self, key, value):
        self.data[key] = value
        self.save()

    # --------------------------------------------------

    def contains(self, key):

        return key in self.data


settings = Settings()
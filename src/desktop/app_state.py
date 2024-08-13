from dataclasses import dataclass, asdict
import tomlkit as toml


@dataclass
class AppState:
    # mode
    spin_rod: bool = False
    float_rod: bool = False
    bottom_rod: bool = False

    float_power: int = 60
    bottom_power: int = 60
    bottom_rod_interval: int = 20
    enable_bottom_poll: bool = False

    unmarked_release_enabled: bool = False
    config_file: str = 'local_config.toml'

    def load_state(self) -> None:
        """加载配置文件到状态容器"""
        try:
            with open(self.config_file, "r", encoding='utf8') as f:
                loaded_state = toml.load(f)
                settings = loaded_state.get("Settings", {})
                for key, value in settings.items():
                    setattr(self, key, value)
        except FileNotFoundError:
            # 如果文件不存在，使用默认状态
            pass

    def save_state(self) -> None:
        """将状态容器的内容保存到配置文件"""
        with open(self.config_file, "w") as configfile:
            toml.dump({"Settings": asdict(self)}, configfile)

    def change_mode(self, value):
        pass

    def on_unmarked_release_enabled(self,  value):
        self.unmarked_release_enabled = value

    def on_bottom_power_changed(self, value):
        self.bottom_power = int(value)

    def on_float_power_changed(self, value):
        self.float_power = int(value)

    def on_bottom_rod_interval_changed(self, value):
        self.bottom_rod_interval = int(value)

    def on_enable_bottom_poll_changed(self, value):
        self.enable_bottom_poll = bool(value)

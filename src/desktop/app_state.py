from dataclasses import dataclass, asdict
import tomlkit as toml


@dataclass
class AppState:
    spin_rod: bool = False
    float_rod: bool = False
    bottom_rod: bool = False
    unmarked_release_enabled: bool = False
    config_file: str = 'local_config.toml'

    def load_state(self) -> None:
        """加载配置文件到状态容器"""
        try:
            loaded_state = toml.load(self.config_file)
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

    def __setattr__(self, name: str, value: bool) -> None:
        """设置状态，并自动保存"""
        super().__setattr__(name, value)
        if name in {"spin_rod", "float_rod", "bottom_rod", 'unmarked_release_enabled'}:
            self.save_state()

    def on_unmarked_release_enabled(self,  value):
        self.unmarked_release_enabled = value

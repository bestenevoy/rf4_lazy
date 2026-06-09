# Russian Fishing 4 自动钓鱼工具

RF4 游戏自动化脚本，支持浮子杆（AI 视觉识别）、纺车杆、水底杆三种模式。

## 功能

- 自动抛竿、收竿、拉鱼、收鱼
- 力度条颜色检测，防止断线
- 按鱼竿状态自动切换流程
- AI 模型检测鱼是否咬钩（浮子杆）
- 鱼获标记检测（达标、星鱼、蓝冠鱼自动截图）
- 未达标鱼自动释放
- 昼夜自动开灯/关灯
- Qt UI 界面（app.py）及 CLI 模式（main.py）

## 环境要求

| 依赖 | 版本 |
|------|------|
| Python | >= 3.10 |
| CUDA | 可选（推荐） |
| 游戏分辨率 | 1280 x 768 |
| 窗口模式 | 有边框 |

## 安装

```bash
pip install -r requirements.txt
```

游戏需以**管理员权限**运行脚本，否则键鼠模拟可能失效。

## 使用

### CLI 模式

```bash
python main.py -m float_rod   # 浮子杆（AI 模式）
python main.py -m spin        # 纺车杆
python main.py -m bottom      # 水底杆
python main.py -m train       # 训练 AI 模型
```

### UI 模式

```bash
python app.py
```

### 热键

| 按键 | 功能 |
|------|------|
| F2 | 停止 |
| F3 | 启动 |
| F4 | 截图 |
| 1-5 | 切换鱼竿（CLI 模式） |

## 配置

- `config.toml` — 全局配置（游戏设置、模型路径等）
- `local_config.toml` — 本地配置（运行时状态，已被 `.gitignore` 排除）

## 项目结构

```
├── main.py              CLI 入口
├── app.py               Qt UI 入口
├── config.toml          全局配置
├── src/
│   ├── rf4.py           核心逻辑（状态机、三种鱼竿流程）
│   ├── controller.py    键鼠控制
│   ├── ai.py            AI 模型定义、训练、预测
│   ├── window.py        窗口控制
│   └── state.py         状态枚举
├── utils/
│   ├── __init__.py      工具函数、日志、配置加载
│   ├── memkit.py        游戏内存读取
│   ├── rf_util.py       游戏内时间计算
│   └── libs/kmbox/      硬件键鼠模拟库
├── models/              AI 模型权重
├── datasets/            训练数据集
├── screenshots/         截图输出
└── logs/                运行日志
```

## 注意事项

- 此工具仅供学习研究使用
- 键鼠模拟含 kmbox 硬件方案，腾讯等大厂游戏可能存在检测风险
- config.toml 中的密码字段建议留空或使用环境变量

# LeHome CLI

[![PyPI](https://img.shields.io/pypi/v/lehome?color=087f73)](https://pypi.org/project/lehome/) [![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-306998)](pyproject.toml) [![Distribution](https://github.com/YifanLiu-AI/lehome/actions/workflows/distribution.yml/badge.svg)](https://github.com/YifanLiu-AI/lehome/actions/workflows/distribution.yml)

把 LeHome 衣物操作挑战赛的 8 个 Bash 入口打进一个 Python 包。用同一条命令查看脚本版本、检查比赛工作目录，或在 Linux 上进入交互菜单。

[比赛代码](https://github.com/YifanLiu-AI/lehome-challenge) · [命令路由](src/lehome_cli/commands.py) · [脚本清单](src/lehome_cli/bundle/manifest.json)

## 先确认你拿到了哪个版本

机器上有 [uv](https://docs.astral.sh/uv/) 即可。下面两条命令只查看帮助和版本，不启动仿真或安装 Isaac Lab。

```bash
uvx --from lehome==0.2.2 lehome --help
uvx --from lehome==0.2.2 lehome version
```

复现实验请同时记录 `package_version` 和 `bundle_version`。源码版 0.2.2 的脚本清单标识为 `233e512a629ba483`。使用其他版本时以命令输出为准。

## 检查工作目录

在自己可写的目录运行。首次执行 `doctor` 会把脚本解包至 `$DATA_ROOT/.lehome-cli/runtime/current`，后续会检查版本与文件摘要。不要把自定义脚本放进这个托管目录。

```bash
export DATA_ROOT="$HOME/lehome-work"
export LEHOME_REPO_URL="https://github.com/YifanLiu-AI/lehome-challenge.git"
uvx --from lehome==0.2.2 lehome doctor
```

| 输出 | 如何处理 |
|---|---|
| `runtime_current: yes` | 本地脚本与包内清单一致。 |
| `work_repo: <missing>` | 确认比赛仓内有 `pyproject.toml`、`configs/` 和 `scripts/eval.py`，从该仓目录重试。 |
| `source_sync: unavailable` | 未找到维护者的原始脚本目录，普通用户可以忽略。 |

## 命令边界

| 入口 | 用途 |
|---|---|
| `menu`、`all` | 交互菜单或原始脚本入口。无参数且非交互时只显示帮助。 |
| `step1`、`step2`、`step3` | 初始化依赖、构建与下载、配置 Shell 环境。可能安装系统依赖、改动启动文件或下载大型资源。 |
| `ai`、`git`、`diff`、`vpn` | 透传至对应的 [历史脚本](src/lehome_cli/bundle/v1)。执行前核对目标仓、路径和网络配置。 |

完整脚本以 Linux、Ubuntu 和 Bash 为目标。Python 包可安装并不代表本机能运行 GPU 仿真。旧脚本有独立的仓库地址及默认值，环境变量不会重写其所有内部路径。

## 在本地验证分发包

从仓库根目录运行，无需模型、摄像头、数据集或 GPU。

```bash
uv run --no-project --with . python -m unittest discover -s tests -v
uv build --wheel
```

测试检查八个脚本的文件长度与 SHA-256、参数透传、环境覆盖、帮助及错误退出码。更新包内脚本时，用 `python tools/import_runtime.py --source /path/to/lehome_cli` 从获授权的源目录重新生成清单，再检查差异。不要单独改写清单中的摘要。

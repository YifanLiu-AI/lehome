# LeHome CLI · 2026 比赛机脚本

**这是参加 LeHome Challenge 时用来准备 Ubuntu 比赛机的八个脚本。** 换机器时，用一个菜单就能找到安装环境、准备数据和比较代码的命令。比赛结束后保留这份记录，方便查当时的配置。

[![Distribution](https://github.com/YifanLiu-AI/lehome/actions/workflows/distribution.yml/badge.svg)](https://github.com/YifanLiu-AI/lehome/actions/workflows/distribution.yml) [![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-306998)](pyproject.toml) [![Scripts](https://img.shields.io/badge/competition_scripts-8-087f73)](src/lehome_cli/bundle/manifest.json)

[比赛实验与叠衣服策略](https://github.com/YifanLiu-AI/lehome-challenge) · [原始用途](docs/PRD.md) · [比赛脚本](src/lehome_cli/bundle/v1/)

## 看当时的配置

装好 [uv](https://docs.astral.sh/uv/) 和 Git，运行下面一行。它检查打包的脚本和比赛目录，不会启动训练或安装仿真器。

```bash
uvx --from git+https://github.com/YifanLiu-AI/lehome.git lehome status
```

在比赛仓库里运行时，结果类似这样。

```text
LeHome CLI 0.3.0.dev0
脚本检查  8/8 个文件与清单一致
比赛目录  /home/lin/lehome-challenge
训练配置  act, dp, smolvla
下一步    在比赛目录中进入 robotrace，运行 uv run --locked python trace_plan.py check。
```

普通账号看不到比赛机的 `/root/data` 时，会自动略过这个位置。看到「还没找到 lehome-challenge」时，进入有权限读取的比赛仓库再执行一次。只想从几份实验数据看机器人叠得怎么样，可以直接[看两次尝试的对比](https://github.com/YifanLiu-AI/lehome-challenge/tree/main/robotrace)。

## 比赛期间怎么用

运行 `lehome menu` 后输入数字，或直接执行对应命令。

| 用途 | 菜单 | 命令 |
|---|:---:|---|
| 只看目录和配置 | s | `lehome status` |
| 准备系统依赖和 Python 环境 | 2 | `lehome step1` |
| 构建 Isaac Lab，下载素材和演示数据 | 3 | `lehome step2` |
| 设置 Bash 启动项与缓存目录 | 4 | `lehome step3` |
| 比较本地代码与远端的差异 | 7 | `lehome diff` |
| 准备脚本目录并查看详细版本 | 9 | `lehome doctor` |

菜单 2 到 4 会安装软件、下载大文件或修改 Shell 设置。比赛机使用 `/root/data` 布局，复盘前先看[脚本里的路径](src/lehome_cli/bundle/v1/)。历史 PyPI 版和这份源码的命令有差别，复现以上输出请使用本仓库。

## 从源码核对脚本

```bash
git clone https://github.com/YifanLiu-AI/lehome.git
cd lehome
uv run --locked python scripts/test.py
uv run --locked lehome status
```

[命令与菜单](src/lehome_cli/) · [八个脚本的校验清单](src/lehome_cli/bundle/manifest.json) · [测试](tests/test_distribution.py) · [打包配置](pyproject.toml)

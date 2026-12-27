# LeHome CLI

换了一台比赛机，代码放在哪儿？上次用的训练配置还在吗？**运行 `lehome status`，就能看到比赛目录、可用的训练配置和下一步。** 要装环境、下载衣物素材或者比较本地改动，也可以从同一个菜单开始。

[![PyPI](https://img.shields.io/pypi/v/lehome?color=087f73)](https://pypi.org/project/lehome/) [![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-306998)](pyproject.toml) [![Distribution](https://github.com/YifanLiu-AI/lehome/actions/workflows/distribution.yml/badge.svg)](https://github.com/YifanLiu-AI/lehome/actions/workflows/distribution.yml)

[比赛项目](https://github.com/YifanLiu-AI/lehome-challenge) · [只想试试两种叠衣服策略？](https://github.com/YifanLiu-AI/lehome-challenge/tree/main/robotrace)

## 先看这台机器上有什么

装好 [uv](https://docs.astral.sh/uv/) 和 Git，在终端执行下面一行。它会从 GitHub 取当前版本，检查八个脚本和比赛目录。第一次试用不需要 GPU。

```bash
uvx --from git+https://github.com/YifanLiu-AI/lehome.git lehome status
```

如果你已经在 `lehome-challenge` 目录里，会看到类似这样的结果。

```text
LeHome CLI 0.3.0.dev0
脚本检查  8/8 个文件与清单一致
比赛目录  /home/lin/lehome-challenge
训练配置  act, dp, smolvla
下一步    在比赛目录中进入 robotrace，运行 uv run --locked python trace_plan.py check。
```

看到「还没找到 lehome-challenge」？进入放着比赛代码的目录再试一次。如果还没下载代码，可以先运行 `git clone https://github.com/YifanLiu-AI/lehome-challenge.git`。

## 经常用，装一次就好

在 Ubuntu 比赛机上安装当前版本。打开菜单后输入 `s` 看状态，输入 `0` 退出。

```bash
uv tool install git+https://github.com/YifanLiu-AI/lehome.git
lehome menu
```

| 我想… | 菜单 | 直接运行 |
|---|:---:|---|
| 查看比赛目录和已有配置 | s | `lehome status` |
| 准备系统依赖和 Python 环境 | 2 | `lehome step1` |
| 构建 Isaac Lab，下载素材和演示数据 | 3 | `lehome step2` |
| 设置 Bash 启动项与缓存目录 | 4 | `lehome step3` |
| 比较本地代码与远端的差异 | 7 | `lehome diff` |
| 查看每个脚本的位置与版本 | 9 | `lehome doctor` |

菜单 2 到 4 会安装软件、下载大文件或修改 Shell 设置。它们沿用了比赛机的 `/root/data` 布局，运行前请先看[脚本中的路径](src/lehome_cli/bundle/v1/)。只想验证训练参数时，打开 [RoboTrace](https://github.com/YifanLiu-AI/lehome-challenge/tree/main/robotrace) 即可。

## 排查常见问题

**找不到 `status` 命令。** PyPI 版 `0.2.2` 还没有这个命令。先用上面的 `uvx` 命令试试 GitHub 版，或用 `lehome version` 查看已安装的版本。

**没有权限写入默认目录。** 用自己的目录运行 `doctor`。工具会把脚本放到指定目录下的 `.lehome-cli/runtime/current`。

```bash
DATA_ROOT="$HOME/lehome-work" lehome doctor
```

看到 `runtime_current: yes` 就表示脚本和安装包一致。`source_sync: unavailable` 只影响维护者比对原始脚本。

<details>
<summary>从源码验证打包结果</summary>

在本仓库根目录运行。测试会检查八个文件的大小和 SHA-256，并验证菜单、命令参数和状态提示。

```bash
uv run --no-project --with . python -m unittest discover -s tests -v
uv build --wheel
```

[命令列表](src/lehome_cli/commands.py) · [脚本清单](src/lehome_cli/bundle/manifest.json) · [导入脚本](tools/import_runtime.py)

</details>

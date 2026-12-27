# LeHome CLI · 比赛机准备记录

这份工具为 LeHome Challenge 2026 比赛期间换机、装环境和对照脚本而写。比赛结束后保留当时的做法，方便复盘。没有长期维护计划。

| 当时要解决的问题 | 保留的入口 | 复盘时核对 |
|---|---|---|
| 换到另一台 Ubuntu 比赛机，原脚本散落在不同目录 | `lehome menu` | 菜单与命令行调用相同的脚本 |
| 搞不清机器上有哪些比赛代码 | `lehome status` | 比赛目录、训练配置、八个脚本与清单的对应关系 |
| 两台机器跑出来不同 | `lehome version` 和 `lehome doctor` | 区分安装包版本、脚本版本与实际路径 |

只复盘时使用 `status`，它不会运行安装脚本。比赛用的训练配置、模拟器版本和样例数据在 [lehome-challenge](https://github.com/YifanLiu-AI/lehome-challenge)。

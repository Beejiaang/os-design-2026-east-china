# 12 月 3 日后续协作安排

远端核对：main 为 `54ef9281905b5316010b5484d62795fb8fb092ab`，PR #3 已合并。核心链路与 RC1 材料已存在；本轮优先把此前仅在本地的 B 修复、中文讲解和功能验收上传，再做目标环境与人员验收。以下日期是内部建议，不是赛事通知。

## 我们按顺序完成的事

| 顺序 | 你和团队配合 | 代理推进 | 完成证据 |
|---|---|---|---|
| 1 代码接入 | 阅读 PR 与 B 讲解，记录不理解的地方 | 核对 main、重跑测试、上传独立分支与 PR | PR 差异、测试日志、源文件哈希 |
| 2 目标系统复验 | 启动现有 openEuler 虚拟机并用普通用户登录；告知系统是否启动及终端是否可用 | 带你核对环境与连接，再执行测试、完整流程和结果检查 | 真实系统版本、commit、完整日志和原始输出 |
| 3 人员交叉验收 | 请非实现者按指南亲自运行，记录操作者、问题和理解；B 能解释参考算法和异常结果 | 协助定位问题、修复和整理证据 | 人员填写的复验记录，不预勾通过 |
| 4 材料与平台 | 队长核实导师、报名审核和官方 GitLab；C 组织真实视频 | 协助版本一致性、文档、视频脚本与提交检查 | 可访问视频、GitLab 地址、平台接收记录 |

建议在 12/06 内完成代码审查及目标机复验；12/13 前补齐人员验收、实验和视频材料；12/20 保留为仓库原计划的内部提交核验点。报名和官方要求以队长登录后的实际状态及最新通知确认。本页没有重新核实官方截止，不将历史日期当成延期通知。

## 你现在需要操作到哪里

先启动 openEuler 虚拟机并登录，暂时不用更改权限、内核参数或安装另一个 Linux。告诉代理“已登录，终端可用”，再确定当前连接方式；不要把密码、密钥或证件写进仓库。

Windows 也可以先学习：在项目根目录运行 `python experiments/verify_workload.py --output results/my-check-20261203 --rows 10000`，打开 validation.json 和 normal/stdout.log，对照 [B 讲解](../implementation/member-b-guide.md) 的手算样例。

## openEuler 中的复验顺序

以下在完整 Git 克隆中运行；本聊天此前恢复的文本快照没有 Git 历史，不能作为干净源码性能基线。已有未提交改动先保留，不直接切换覆盖。

```bash
git status --short
git fetch origin
git switch --track origin/feat/b-validation-handoff-20261203
git rev-parse HEAD
python3 --version
cat /etc/os-release
uname -r
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[report]'
export PYTHONPATH="$PWD/src"
python -m runner doctor
```

分支已存在时使用 `git switch feat/b-validation-handoff-20261203`，无需重复创建。doctor 未通过就保存错误，先定位环境。通过后逐条运行并检查退出状态：

```bash
python experiments/verify_workload.py --output results/b-functional-openeuler --rows 10000
OSDESIGN_INTEGRATION=1 python -m unittest discover -s tests -v
python experiments/run_pipeline.py --output results/b-pipeline-openeuler
git status --short
```

每次使用新输出目录。完整流程默认三档配额、每档一次预热及五次测量；检查逐次状态、清理、功能校验和汇总完整性。保存整份结果，不只截图成功提示。负载源码哈希变化后重新采集后续数据，旧 RC1 及旧实验不重写。

## 尚未完成的事项

新 B 版本的 openEuler 复验、非实现者验收、视频、报名/导师/GitLab 与官方提交仍需要实际证据。上传 PR 不等于合并，GitHub 发布不等于正式提交。统计规则仍是探索性信号，本轮不扩大准确率或根因声明。

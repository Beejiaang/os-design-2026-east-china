# 12 月 3 日 B 发布前检查

基于 main `54ef9281905b5316010b5484d62795fb8fb092ab`。本轮集成此前本地完成的 B 修复、七场景功能验收入口、12 项新增测试方法、中文注释与讲解，准备独立分支 `feat/b-validation-handoff-20261203`。用户已授权上传，合并与官方提交另行验收。

## 本轮实际检查

- Windows：`PYTHONPATH=src python -m unittest discover -s tests -v`，41 项中 32 通过、9 系统项跳过。PowerShell 实际设置方式为 `$env:PYTHONPATH='src'`。
- Ubuntu WSL：`PYTHONPATH=src OSDESIGN_INTEGRATION=1 python3 -m unittest discover -s tests -v`，41 项全部通过、0 跳过，包括临时服务的配额、失败、超时、中断及清理。
- Windows 与 WSL 分别运行 `experiments/verify_workload.py --output results/member-b-20261203-<平台> --rows 10000`，各七项检查通过。失败输入的非零退出是预期拒绝，不属于成功性能样本。
- 对照固定远端提交核验 src、原测试及 schemas 的 20 个未修改文件，忽略恢复文本快照带来的末尾空白后内容一致。B 的三个原有实现文件采用已保存的基线补丁，另外新增验收器和专属测试；没有覆盖 A/C 实现。

日志、完整功能验收输出与源码 SHA256 位于 `evidence/member-b/recheck-20261203/`。11 月的原始证据另外保留，不修改日期和版本。本地仍为源码快照，测试是代理实测而非干净 Git 检出性能基线；上传通过 GitHub 的 Git 对象接口，以真实 main 树为底创建新提交，保留所有原有二进制和历史文件。

## 变更边界

run 1.1、config 1.0、correctness v1 无变更。合法输入的 Linux 结果仍保持规范字节输出；负载源码哈希已变化，后续实验需记录新版本，不能把 RC1 的旧实验说成本次修复后的实测。详见 [边界修复](member-b-boundaries.md)、[功能验收说明](member-b-learning.md) 与 [操作讲解](../implementation/member-b-guide.md)。

目标 openEuler 的新版复验、非实现者验收、正式视频以及报名/导师/GitLab 状态待团队配合。PR 发布不代表这些完成，按 [后续协作安排](../project/next-steps-20261203.md) 接续。

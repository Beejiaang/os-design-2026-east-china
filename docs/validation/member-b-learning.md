# B 继续推进：功能验收入口与讲解

日期：2026-11-17（北京时间）；基于 GitHub main `54ef9281905b5316010b5484d62795fb8fb092ab` 的本地未提交修复。

新增 `experiments/verify_workload.py`，只依赖标准库，在全新目录保存真实输入、参考答案、argv、stdout/stderr、各项检查和源码哈希。固定四种正常变体与三种非法输入场景，失败证据保留，错误输入被拒绝视为对应检查通过；不设置资源配额或作性能结论。新增两个测试方法验证错误答案、无法启动、超时与禁止覆盖。

对生成器、聚合、独立参考和原生对照增加中文注释，解释类型检查、固定字节、额外工作量和 finally 清理。用户学习入口为 [成员 B 讲解](../implementation/member-b-guide.md)。run 1.1/config 1.0/correctness v1 均无变更。

本轮 Windows 与 WSL 分别实际执行 `python experiments/verify_workload.py --output results/member-b-learning-windows-final --rows 10000` 和 `python3 experiments/verify_workload.py --output results/member-b-learning-wsl-final --rows 10000`，各 7 项功能检查通过。原始输出独立保存，异常场景保留非零退出码。它们是功能验收，不纳入性能统计。

首次新增单测因替换共享 subprocess.run 而意外影响 platform.platform 的内部命令，Windows 出现 1 个错误，WSL 出现 3 个错误；不是实际功能验收失败。修正为仅替换本模块导入的 run_command，保留初次失败日志。最终 Windows Python 3.12.10：41 项中 32 通过、9 系统项跳过；WSL Python 3.14.4 完整系统测试：41 项全部通过、0 跳过，包含实际临时服务运行/清理。命令仍为 `PYTHONPATH=src OSDESIGN_INTEGRATION=1 python3 -m unittest discover -s tests -v`。

完整测试的最终日志、两个功能验收原始目录与源码哈希保存在 `evidence/member-b/learning-20261117/`。源码仍为未提交文本快照。本轮尝试 WSL Git clone 也因连接 github.com:443 失败；远端 main 已只读核验未变化。补丁与打包文件用于完整克隆接续，未推送、未建 PR、未合并。目标 openEuler 新源码复验、干净提交性能实验与非实现者验收仍待完成。

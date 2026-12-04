# B 负载边界与异常清理验证

日期：2026-11-17（北京时间）。角色 B；基于 GitHub main、PR #3 已合并提交 `54ef9281905b5316010b5484d62795fb8fb092ab`。

## 源码状态

原聊天工作目录不存在，Windows Git clone 网络连接失败，改由 GitHub 连接器恢复固定提交的文本源码、协议和测试。该目录没有 Git 历史、二进制交付材料和历史证据归档，不是完整克隆。本轮是未提交修复，不能作为正式性能基线。随附补丁用于正常克隆中的角色分支集成。

## 问题与修复

| 问题 | 修复与新增验证 |
|---|---|
| Windows print 产生 CRLF，精确校验器要求 LF | 写固定 UTF-8/LF 字节；3 档 passes × 5 档 extra-percent 共 15 次真实 CLI 输出检查 |
| 负载接受越界 value/组号，SQLite 参考器拒绝或抛 OverflowError | 两个独立实现均显式检查输入范围；8 类错误输入、最大合法组号、正负边界、空表 |
| 原生对照在 finally 再次解析坏快照，可能跳过 cleanup | 验证快照结构，finally 无条件调用自有 UUID 的 cleanup；无路径时由 systemd 查询；4 类坏快照、启动失败、超时、取消、清理失败均保留最终记录 |
| 非法 max 周期、双负预算/周期被误认有效 | 验证正周期、正预算与类型；非法值均拒绝 |
| GNU time 单项有限但 user+system 溢出 | 相加后再次检查有限值；拒绝溢出夹具 |

另检查 16 组种子/规模/组数组合的 SQLite 独立结果、输入不覆盖，以及错误值、重复键、布尔冒充整数、附加文本和空输出的拒绝行为。清理分支单测使用 mock，不冒充真实服务实验；系统测试另行执行。故障夹具不作为 measured 性能数据。

## 实际执行

- 修复前首批 9 个新方法出现 23 个子测试失败、5 个错误，保留 before.log。随后新增取消/超时方法，总计新增 10 个测试方法。
- Windows / Python 3.12.10：`$env:PYTHONPATH='src'; python -m unittest discover -s tests -v`，39 项中 30 通过、9 项 Linux 系统测试跳过。
- Ubuntu 26.04.1 LTS / WSL2 6.18.33.2 / x86_64 / Python 3.14.4：doctor supported=true；`PYTHONPATH=src OSDESIGN_INTEGRATION=1 python3 -m unittest discover -s tests -v`，39 项全部通过、0 跳过。包含真实配额、任务失败、超时、后代清理、中断、worker 崩溃和恢复。
- 日志与源码 SHA256 清单位于 `evidence/member-b/boundaries-20261117/`。测试临时目录由 unittest 清理，日志不是完整性能原始数据归档。

## 兼容和交接

run 1.1、config 1.0、correctness v1 不变，A/C 无字段迁移。合法生成输入的 Linux 输出字节不变。负载源码哈希和输入检查开销发生变化，后续性能实验必须在新干净提交重新采集，不能沿用旧版本标签。原生对照继续保留原有状态语义。

下一步在完整克隆建立 `feat/b-boundary-validation`，应用补丁、检查差异、提交，在目标 openEuler 跑完整测试和 pipeline。WSL 验证不替代 openEuler 或非实现者人工验收。本轮未推送、未建 PR、未合并、未正式提交；RC1 和历史原始证据未重写。

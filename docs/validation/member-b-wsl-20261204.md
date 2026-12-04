# 12 月 4 日成员 B 全流程复验

Ubuntu 26.04.1 LTS、WSL2、Python 3.14.4 上的 41 项系统与单元测试全部通过。功能验收器的 7 个场景均符合预期。三档 CPU 配额实验处理固定种子生成的 20 万行、1000 个候选组，每档预热 1 次、正式测量 5 次。

| 本次施加的配额 | 正式样本数 | 实际耗时中位数（秒） |
|---|---:|---:|
| 未施加本地配额 | 5 | 0.3613 |
| 一个逻辑 CPU 的 100% | 5 | 0.3149 |
| 一个逻辑 CPU 的 50% | 5 | 0.3875 |

18 份 result.json 的退出码、配额核验与清理均正常。逐个核对 stdout、SQLite 参考答案及对应 SHA256 全部通过。离线重算报告返回 complete=true、eligible=15、excluded=3、issues=[]，HTML 与初次生成的文件字节一致。中位数描述本次短负载在这台主机上的结果，宿主机竞争和小样本波动会影响各档耗时。

实验将 PR #4 的 `325dc0c` 上的 36 个运行、配置和测试文件逐个按 Git blob SHA 核对后复制到独立目录，创建本地验证快照 `71f28dc`。运行记录中的 git_commit 指向该本地快照。实验前后工作树干净。队友 openEuler 上的新版复验和非实现者手动验收继续待办。

[原始运行归档](../../evidence/member-b/wsl-20261204/wsl-run.tar.gz) 包含系统检查、测试日志、功能验收输出、每次最终记录与日志、输入参数、SQLite 参考结果、汇总及两份 HTML。为减少重复数据，归档省略 pipeline/input.csv；按 input.json 的 rows、groups_requested、seed 调用 workloads.dataset.generate 可重建，再核对 [校验清单](../../evidence/member-b/wsl-20261204/audit.json) 中的输入 SHA256。用下列命令复现，输出目录须为新目录。

```bash
export PYTHONPATH="$PWD/src"
python3 -m runner doctor
OSDESIGN_INTEGRATION=1 python3 -m unittest discover -s tests -v
python3 experiments/verify_workload.py --output results/b-functional --rows 10000
python3 experiments/run_pipeline.py --output results/b-pipeline --rows 200000 --groups 1000 --repeats 5 --warmups 1
python3 -m report results/b-pipeline/experiment --output results/b-pipeline/recomputed.html
cmp results/b-pipeline/report.html results/b-pipeline/recomputed.html
```

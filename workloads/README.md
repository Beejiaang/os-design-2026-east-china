# B：负载源码区

先读 [成员 B 讲解](../docs/implementation/member-b-guide.md)。在仓库根目录运行 `python experiments/verify_workload.py --output results/my-first-check --rows 10000`，即可保存七项功能验收证据；Linux 使用 python3。每次用新目录，完整配额实验另需 Linux 环境。

已实现：`dataset.py` 生成固定输入并通过 SQLite 独立计算参考结果；`group_aggregate.py` 为单进程整数分组 count/sum 负载。`--passes 2` 是输出一致的受控变慢变体。运行入口在 experiments/run_pipeline.py；生成数据和结果进入被忽略的 results/。详见 [实现与测量边界](../docs/implementation/pipeline.md)。

先读 [Agent 交接](../docs/handoff/agent-handoff.md) 和 [数据协议](../docs/contracts/data-contract.md)。`examples/cpu_probe.py` 是 A 的探针，不能当正式聚合负载。

聚合 CLI 新增 `--extra-percent 0..100`：在完整正确聚合后额外处理输入前缀，不改变最终输出。供 validate_regression.py 构造受控边界样本；比例是额外工作量参数，不保证相同比例的耗时增长。默认 0，原命令兼容。

输入范围：表头为 `group,value`，每行两列整数；组号为 0 至 2^63-1，值为 -10000 至 10000。负载与独立 SQLite 校验器都拒绝越界输入。仅含表头的 CSV 输出零行、空组；生成器仍要求正行数。CLI 输出固定 UTF-8/LF 字节，可在 Windows 校验功能；配额执行仍要求 Linux。新增验收见 [B 边界验证](../docs/validation/member-b-boundaries.md)。


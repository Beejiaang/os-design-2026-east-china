# 评审导读

队友已完成实测并通过验收（据团队成员确认）。正式视频仍待制作。

先读 [RC5 设计与测试报告](../demo/delivery/设计与测试报告_RC5.pdf)，末两章给出 12 月 1 日复测和 AI 辅助开发记录。现场讲解使用 [RC5 答辩稿](../demo/presentation/答辩材料_RC5.pptx)。运行步骤见[工程包入口](../demo/delivery/README.md)，团队及平台状态见[提交清单](project/submission-checklist.md)。

| 深入查看 | 用途与入口 |
|---|---|
| 规则依据 | [统一口径](project/project-contract.md)、[平台准备](project/platform-readiness.md)说明范围、赛事来源与未确认事项 |
| 实现细节 | [系统设计](implementation/system-design.md)、[完整流程](implementation/pipeline.md)、[数据协议](contracts/data-contract.md)说明执行、校验、判定和边界 |
| 验证证据 | [集成验证](validation/pipeline-validation.md)、[对照验证](validation/comparison-validation.md)、[冻结验证](validation/release-validation.md)按源码提交追溯原始归档及 SHA256 |
| 教学材料 | [两个实验](implementation/teaching-experiments.md)、[人员复验指南](validation/peer-reproduction.md)用于动手运行和记录，不代表教学效果或人工验收 |
| 协作过程 | [当前交接](handoff/agent-handoff.md)、[AI 使用](records/ai-usage.md)、[文档总索引](README.md)区分代理实测、人员贡献与阶段状态 |

代理实测通过不能替代非实现者验收、统计显著性或官方接收；提交清单中的人工事项继续保留待办。

RC2 后续实测可从[评分项与现场演示](validation/quota-evidence.md)进入，包含可直接打开的节流证据报告。

[跨登录会话复测](validation/login-session.md)展示同一虚拟机重连 SSH 后的正向对照，以及 CPU 亲和性变化时的拒绝。

[独立批次方案](validation/threshold-holdout-plan.md) · [完整逐组结果](../evidence/improvement/holdout-rc5.json) · [教师参考答案](implementation/teaching-answer-key.md)

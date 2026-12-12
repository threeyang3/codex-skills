---
name: agent-goal-brief
description: Write a short handoff brief for an autonomous agent when the user explicitly requests this skill. Capture the objective, scope, evidence of success and any real constraints. Ordinary implementation and delegation do not need a brief.
---

# Agent 任务书

用用户的语言写一份执行者可以直接接手的简短任务书。沿用已有 issue、规格、验收编号和已确认的决定。按用户指定的形式交付，没有指定位置时可直接在对话中给出。

## 写清结果和边界

- 说明谁会看到什么变化、哪些行为必须保留。区分明确要求、可选实现和待验证假设。
- 标明实际授权范围、相关入口和项目已有的限制。只有确有文件限制时才列出允许修改的路径。多人并行时说明共享文件的负责人、接口和合并顺序。
- 引用仍有效的基线和复现命令。关键事实缺失时，能直接核对就核对，尚无法验证的写明如何确认。不要把估计写成实测。

## 让完成与失败都能被识别

给主要目标配上能复现的观察方法，覆盖最可能造成误判的失败情形。例如，验证损坏文件导入时，除了检查错误提示，还要确认已有数据完整、用户能重新选择文件。调研任务说明结论需要什么证据，哪些不确定性会影响选择。

允许随需求补充或修正测试，说明依据。不得用跳过检查、弱化断言、修改基准或替换关键验证对象来掩盖失败。

只有已知预算、权限限制、不可逆风险或需求冲突才需要具体停点。遇到冲突时，指出证据、影响范围和需要裁决的选择，继续独立可做的部分。跨会话工作可注明从哪条命令或哪份现有记录恢复。

来源和 MIT 许可见 [UPSTREAM.md](UPSTREAM.md)。

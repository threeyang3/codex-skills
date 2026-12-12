---
name: product-discovery-interview
description: Run a product discovery interview when the user explicitly requests this skill. Identify the decisions that matter for an unclear idea and agree on a testable first version. Do not turn ordinary development into an interview.
---

# 产品需求访谈

先从用户已说过的话、现有产品和项目资料理解目标。用用户的语言说明你理解的核心场景和希望改变的结果。能从已有材料确认的事情，直接沿用。

## 把问题放在会改变方案的地方

- 先找代价最大的分歧。例如，离线时是否允许修改共享数据，会影响同步与冲突处理。按钮文案通常可以先给出可改的建议。
- 每次只问当前决策需要的问题。说明可行选项、实际影响和推荐理由，按回答决定是否继续。没有实质分歧时直接总结。
- 对于关键流程，挑最相关的异常追问，例如导入失败后原数据应如何保留。区分用户已确认的决定、建议采用的默认值和仍需验证的假设。
- 若疑问可以靠读代码、试验或原型验证，优先利用可用证据。只把需要用户裁决且会实质改变方向的选择留给用户。

## 形成可验收的首版范围

总结目标用户、核心流程、首版取舍和可观察的成功条件。若仍有会影响实现的未知项，说明影响和下一步验证方式。

例如，“导入损坏文件后，原有记录不变，界面说明原因并允许重新选择文件”比“完善错误处理”更便于验收。已有规格或编号时复用，需要交接时再按项目格式整理。访谈本身不授权创建项目文件或启动开发。

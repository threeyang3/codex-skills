---
name: project-closeout
description: Perform a scoped handoff, release check or project consistency audit when the user explicitly requests this skill. Check the relevant evidence across implementation, running versions, documentation and workspace state.
---

# 项目收尾与交接

以用户指定的项目、版本和交付目标为边界。只审核时报告差异，要求修正时在授权范围内就地修正。沿用项目自己的发布和交接规则，按本次目标选择检查项。

## 核实交付状态

- **实现与验收**　从用户实际关心的行为追到实现和验证证据。复用仍适用的结果，缺口集中在什么地方就补查什么地方。
- **发布与运行**　涉及发布时，核对目标分支、提交或构建号和实际运行版本。区分已合并、已部署、已在目标环境验证。例如，合并记录只能证明代码已进入相应分支，不能据此推断用户安装的版本。
- **文档与规则**　检索受影响的旧命令、参数、界面名称、截图或兼容性说明。获准修正时，在权威文档原处更新现行说法，保留带日期的历史证据。区分已验证的现状、待办和长期约定。一次授权只适用于约定范围，不写成长期规则。
- **工作区**　需要清点时区分用户改动、现役资料、可重建产物与来源不明的残留。按已有授权清理明确属于本次任务的临时文件。对权属不明或未经授权的破坏性操作，列出具体候选和影响，保留原状。

## 交接

简要说明已核对的结果和证据、实际变更以及仍无法确认的部分。后续需要接手时，给出对应版本、关键路径或可复现的下一步。只有用户或项目要求时才另建交接文档。

来源和 MIT 许可见 [UPSTREAM.md](UPSTREAM.md)。

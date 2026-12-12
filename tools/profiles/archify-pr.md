---
name: archify-pr
description: 仅在点名要求时用 Archify 为分支差异或 PR 制作可核对的变更图。
---

# Archify PR 本地适配

普通 PR 创建、总结和评审不触发制图或推荐。明确要求变更图时，按 [PR 结构和命令](references/pr-workflow.md) 准备 manifest，通过 `bin/archify-pr.mjs` 调用配套的 archify 核心。用 merge-base 和实际 head 固定范围，区分新增、变更、删除及必要的上下文。

按需用 `pr preflight --mode on-demand` 核对范围，执行 `pr validate` 和 `pr build`，检查静态图及其来源。需要视觉复核时仅用后台内置浏览器，跳过依赖外部浏览器的导出路径。画图本身不授权上传。明确获准附加后再核对目标、版本和 `pr attach --dry-run` 的差异，保留已有描述。

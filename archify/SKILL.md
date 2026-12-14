---
name: archify
description: 受托制作可交互的架构图、时序图、工作流、数据流、ER 图等独立 HTML，或用 Archify 分析仓库。包含明确要求的 PR 变更图。普通 PR 评审无需制图。
---

# Archify 制图

使用已安装的 Archify 核心、渲染器和示例。只做用户要求的图或页面，不主动推荐附加报告。下文提及的示例、指南与结构文件在本机工具目录内。候选稿和输出路径相对于当前工作区。

```sh
root="$HOME/.local/share/codex-skill-tools/archify"
cli="$root/bin/archify.mjs"
export ARCHIFY_UPDATE_CHECK_DISABLED=1
```

若未安装核心，先说明限制。需要 PR 或分支变更图时看[变更图](references/pull-requests.md)。

## 构图与证据

- 按问题选择 architecture、workflow、sequence、dataflow、lifecycle、erd、class、tree、timeline 或 waterfall。在 `schemas/<type>.schema.json` 与 `examples/*.<type>.json` 中查对应结构，参考布局指南 `references/authoring-defaults.md`。已有候选稿沿用用户指定的布局和内容。
- 从代码绘图时参阅仓库取证 `references/repository-authoring.md`，核对入口、数据方向、关键分支和来源。区分工作树与已提交版本。多页图用同目录文件名配置 `href`、`drilldowns` 和 `meta.parentHref`，回查导航目标。
- 仓库分析按 Code Analysis `modules/code-analysis/docs/USAGE.md` 使用 `code-analysis prepare`。用户要求专题页时看 Explainer `references/explainer-authoring.md`，使用 `finalize explainer`，不加浏览器参数。需要离线故事时参考 Story `references/story-authoring.md` 的静态或交互式路径。

## 静态交付与视觉复核

每次任务用单独目录存放候选稿、HTML 与回执。普通图的 `meta.output` 填相对于工作目录的 HTML 路径。`deliver` 已校验候选稿并检查成品，成功后用 `check` 核对落盘文件与来源回执。

```sh
node "$cli" deliver "$type" "$candidate" "$output" --json &&
  node "$cli" check "$output" --require-provenance --json
```

确认两份回执均为 `ok: true`，且 `provenance` 为 `current`。仅在单独诊断候选稿时用 `validate`。SVG 从候选稿直接生成，用 `node "$cli" export-svg "$type" "$candidate" "$svg" --theme light --json`。代码图的 `deliver`、`export-svg` 和 `validate` 加 `--repo-root "$repo"`，质量选项与候选稿匹配。

不要启动外部浏览器，跳过配套参考中的普通图 `finalize`、`browser-check`、`visual-check`、HTML 转 SVG、自动打开及录屏步骤。需要视觉验收时只用宿主内置浏览器在后台检查最终 HTML 的布局、标签、交互与跨页链接。分别说明静态检查和实际查看范围，无法查看时说明缺口。内置浏览器复核不产生原版 `browser-check` 回执。

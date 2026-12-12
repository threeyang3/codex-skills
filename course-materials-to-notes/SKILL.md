---
name: course-materials-to-notes
description: Build or maintain multi-lecture course packs, archive course sources, review existing course notes, or reconstruct a textbook or lecture faithfully on request. Skip standalone concept questions, homework solutions and file conversions.
---

# 课程资料与学习笔记

先确定本次要交付的范围。已有项目沿用其目录、命名、修订记录和验证工具。局部审校只读相关原文、意见和必要依赖，无需初始化资料库、重下全课或重新生成全部笔记。

## 按任务选用

- **归档**。核对课程年份、已发布讲次和来源，区分当年核心资料、往年复用、补充阅读和缺件。复用已验证的本地材料。只有用户要求时才生成笔记。
- **学习笔记**。整课先理清讲次与先修关系，逐讲读正文。参考[编写与审校规则](references/authoring-review.md)和[讲次模板](assets/lecture-note-template.md)按学科裁剪。新建笔记可标 🔴 必须掌握、🟠 重点理解、🟢 了解即可，注明这是学习建议。按阅读器选择公式和导航格式。
- **原文重建**。仅按明确要求重建。保留章节、定义、证明与例题，公式对照原页核实上下标、矩阵和编号。辨识不清时注明页码和疑点。
- **审校**。核对审查基准、原始资料和推导，逐项判断是否成立，修正后检查相关解释、假设、例题和自测。按项目习惯记录变更，有集中记录时复用，如 `REVISION_NOTES.md`。

主要结论标出来源文件和实际页码，区分 PDF 页序与印刷页码。区分原结论、独立推导、辅助直觉和外部补充，保留原资料疑点。对重要数学或算法内容核对符号、维度、假设、更新顺序和关键中间步骤。需要时回看原页，不能仅凭目录或 OCR 猜测。

## 建库与资料变更

- 新库可用 `materials/`、`notes/`、README、`source_manifest.tsv` 和 `checksums.sha256`。记录作者、来源及获取日期，不保存认证信息或私人绝对路径。下载遵守当前体积、授权和重试限制。
- 采用随附校验器时，UTF-8 TSV 字段至少包括 `lecture, role, original_path, source_url, target_path, status`。本地来源可用 `local:`。状态为 `downloaded` 或 `unavailable`，缺件的 `target_path` 留空并另记原因。
- 用 URL 和内容哈希去重，跨讲引用保留各自清单行。文件名冲突不能覆盖不同内容。核对格式和可解析性，排除登录页或错误页后再建立 SHA-256 基线。后续先比对差异，保留意外替换的证据。

## 按范围验证

- 归档只核清单、资源和哈希。局部修订验证受影响的内容、链接和渲染。复杂公式或表格在目标阅读器中后台抽查，无法核实的部分说明限制。
- 整套笔记符合上述清单格式和 `notes/Lecture-01_Topic.md` 命名时，优先复用项目验证器，也可直接运行 `python3 <skill-dir>/scripts/verify_pack.py <pack-root>`。仅在交付需要独立验证器时复制 [verify_pack.py](scripts/verify_pack.py) 到 `tools/`，先检查已有版本，避免覆盖项目定制。
- `--expected-lectures Lecture-01,Lecture-02` 要求清单和笔记都覆盖指定讲次，可配 `--expected-notes N`。省略讲次参数时，已下载讲次须有笔记，仅有缺件记录的讲次可暂缺。脚本要求存在笔记，只检查结构、哈希、部分链接和公式定界符。数学正确性需独立推导或数值核验。
- 仅在维护校验器或验证其兼容性时，从技能根目录运行 `python3 -m unittest discover -s scripts -p 'test_*.py'`。

用户要求同步时再参考 [GitHub 交付](references/github-delivery.md)。交付说明位置、覆盖和缺件、重要修正及实际验证范围，区分本地完成、远端同步和 CI 结果。

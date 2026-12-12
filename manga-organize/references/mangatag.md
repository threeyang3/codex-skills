# MangaTag 标注与验证

## 入口与资料来源

优先使用本机 `mangatag` CLI 或 MangaTag 工作台。如果命令不在 PATH 中，先定位 MangaTag 的工作树，再检查其虚拟环境中的 `.venv/bin/mangatag`。具体能力以 `mangatag scan FILE`、命令的 `--help` 和项目 README 为准。

- 先读同卷封面、版权页、原目录、内嵌书目或书签。书目按作品、版本和卷区分。已核实的名称、作者、绘者、出版社、出版语言、原文语言、阅读方向、卷号、ISBN 或日期写入适当字段。单行本卷号用 `volume`，只有确实需要阅读器显示为 ComicInfo 期号时才另设 `issue`。
- 可用 `mangatag metadata search --book FILE --source mangabaka` 找作品，或 `mangatag metadata search ISBN --source ndl` 查对应日版书目。当前版优先用该版书内证据与出版社或书目馆记录。区分原作开始年份、日版单卷发行日期和当前版出版日。不同版本的 ISBN、卷标题、译者不可移用，无法确定的字段留空并记录来源。
- 核对书目所指的对象。出版社、ISBN 等取当前卷版；Bangumi 等在线作品条目需匹配漫画正篇与对应作品，动画、前传或合集条目只作旁证。来源帖的分辨率、汉化或拼版说明可作为版别线索，和书内样本交叉核对。

## 章节取证

- 用可靠的原生目录、书内目录和章节内容确定起点。通过首格、章头、上一话末页或同版在线页图核对实际阅读单元。OCR、印刷页码、文件名、外版目录和页数差只用来找候选。OCR 不可用时先走已有目录、章头图像或同版对照；依赖安装按用户现有决定办。
- 区分逐页索引和按章导航。发生双页拼版、特殊封面、附页、重页、缺页或跨卷续话时，按卷定位。跨页锚到包含章节起点的图；剧情先于标题页时锚到正文起点；跨卷续话可注明上、下或续。记下卷、话、实际页位和依据。同一卷可有多个章节起始于同一阅读单元。
- 先按代表卷和异常版式跑通映射，之后逐卷复用规则。把已确认、起点未确证、实际缺失、重复段和续篇分别登记。只写能定位的起点，保留已核实的旧目录。分话单文件没有需另设的内目录时记为「无需章节」并说明原因。

## 写入和回读

- `mangatag metadata get FILE` 查看原生和完整视图；`mangatag chapters export FILE` 导出可读回的章节结构；`mangatag chapters detect FILE --ocr --start-page 1 --max-pages 8` 可尝试找候选。CLI 的 `--page` 从 1 起，JSON 的 `start.index` 从 0 起。以 `open_book(path).units()` 的实际资源确认锚点。
- CLI 的写入默认只预览，加 `--apply` 后才保存。批量同时改书目和章节，可用 MangaTag 的 `comicapi.book.open_book`、`Chapter` 与 `comicapi.book.save.save_copy(book, destination, metadata, chapters, provenance=...)` 在一次导出中写入。先检查已有内容，再组装修改后的清单。需要保留源格式但原生写入受限时，把书复制到成品工作区，用 `--sidecar` 或 `save_sidecar` 写入对应侧车。
- CBZ 主要写 ComicInfo，原生 Bookmark 每张图最多一条，完整层级或同页多条留在侧车。EPUB 原生目录用 NCX/Nav，PDF 用书签；保留原布局和阅读顺序。MangaTag 的 MOBI 原生目录只读，按话目录可交付为侧车，原文件和 NCX 保留。若交付要求指定阅读器可见，先验证该阅读器的原生、侧车和书库目录优先级。
- 有完整成品时，对每本运行 `mangatag verify FILE`，检查 `results` 覆盖的文件，回读版别、卷号、封面、页数、目录顺序、锚点和侧车匹配。纯标注或重包装核对原图内容与顺序，转格式另核对重映射。每种版式和异常点至少验证代表跳转；用户指定阅读器时，在该阅读器实际打开目标来源并验证落页。解析器测试只记录为解析验收，书库登记、缓存解析和阅读器实际跳转各自记录。
- 大套按卷并行审目录或导出，用一份主清单汇总每组结果。已本地验收的分组可先上传暂存。接续时复用同一版文件已核对的映射和验收记录，只重新验证发生变化的步骤。

## 复用漫笺核验记录生成 MOBI 侧车

适用于保留 MOBI 原文件、已有逐页定位与已验收按话起点的任务。可用已核验的 MOBI SHA-256 和记录的网盘身份对账（完整路径、文件 ID、大小及远端版本字段）。身份一致时只取旧侧车。若仍需定位原生 NCX 或页图，优先用现有远程阅读或按范围读取；遵守用户的整册下载限制。

- 从已核验的原生页位提取实际物理页和 `mobi-record-N`；用零基物理页填 `start.index`，源 NCX `filepos` 可留作片段。MangaTag 的 Kindle `units()` 可能指向 HTML/spine，普通写入命令未必接受阅读器的图像记录。使用 [侧车生成脚本](../scripts/build_mobi_chapter_sidecars.py) 生成到独立目录，保留原侧车的书目、ID 和来源字段。
- 脚本参数为 `--native NATIVE.json --reviewed CHAPTERS.json --source-dir OLD --output-dir EMPTY`。两份 JSON 的卷表均为 `volumes`。原生卷提供 `remote_path`、`unchanged_sha256`、`anchors`（`page`、`page_id`、`record_number`、`html_filepos`），按话卷提供 `remote_path`、`source_fingerprint`（`mobi-sha256:<摘要>`）、`verified_entries`（`chapter`、`page`、`title`、`pageId`）。`page` 从 1 起，`chapter` 是卷内按阅读顺序排列的正整数编号。输入需已有匹配 SHA-256 的旧侧车。旧侧车含目录时先核对并显式合并。脚本默认预览，复核后加 `--apply`。
- 源 MOBI 保持原 SHA-256，核对新版侧车的匹配和章节页位。漫笺的侧车解析器优先使用已有非空内嵌目录，实际打开流程还可能使用书库内已有目录。验收时区分当前跳转来自内嵌、同名侧车或书库记录；用户只要求替换云端文件时，保持书库记录原样。

## 已核实阅读器页位的 MOBI 侧车

仅当原始侧车还没有章节时，使用 [build_mobi_chapter_sidecars.py](../scripts/build_mobi_chapter_sidecars.py) 批量生成独立副本。先按下式预览，确认各卷和章节总数后加 `--apply` 写入独立空目录，回读并抽查实际跳转。

```sh
python3 scripts/build_mobi_chapter_sidecars.py --native native.json --reviewed reviewed.json --source-dir original --output-dir staged
```

两份 JSON 均按 `volumes` 数组中唯一的 `remote_path` 配对。原生记录提供书的 `unchanged_sha256` 和 `anchors`（`page`、`page_id`、`record_number`、`html_filepos`）。复核记录提供 `source_fingerprint`（`mobi-sha256:` 加上述摘要）和按章排列的 `verified_entries`（`chapter`、`page`、`pageId`、`title`）。页码从 1 起，阅读器 ID 末段从 0 起。若已有章节或摘要不符，先核对版本和合并范围。

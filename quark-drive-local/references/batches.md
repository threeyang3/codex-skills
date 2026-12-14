# 批次核验

使用 `node "$DRIVE" --help` 查看各操作的 JSON 字段。路径一律使用绝对路径。把查询结果、候选方案和执行记录留在同一个私有工作区。仅把用户明确委托的改动纳入方案，列清总数、代表项和遗漏项。范围、冲突处理或命名规则有歧义时先澄清。用已获授权的最终方案执行，避免重复索要相同授权。

## 按目标核对完整性

- **指定文件或上传**　核对账号、目标目录、重复项和重名风险。已确认的 FID 或本地上传路径可直接复用清单。上传用 `paths` 指定本地绝对路径数组，`parent-fid` 指定网盘目录。清单过期、路径内容有变或存在歧义时，只补查受影响的项。只授权个别文件时不要上传父目录。
- **全部搜索结果**　`read search` 自动翻页。按 `artifact.data.file_path` 读取完整 JSONL，核对行数与 `artifact.data.count`，对照 `result.data.total` 排查重复或遗漏。`file_list` 只供预览。
- **整个目录**　`read browse` 默认只取首页。用 `{"parent-fid":"目录FID","all":true}` 让 CLI 逐页取齐直属项。确认 `result.data.hasMore` 为 `false`，并将 JSONL 与返回的数量核对。有 `task-dir` 时路径和数量在 `result.data.file_path`、`result.data.count`，否则看 `artifact.data`。只有请求含子目录内容时才对范围内的每个子目录重复查询，按目录 FID 去重。分页失败、清单不全或数量差异无法解释时，先补查再执行依赖完整范围的操作。

## 批量改名

1. 对照查询结果中的完整 FID、原名与所在目录，去掉重复对象，并检查同一目录中待用名称与既有名称的冲突。带签名的 FID 可用最后一个竖线后的非空标识辅助去重，提交时保留完整值。
2. 准备 `schema_version` 为 1 的 JSON 文件，顶层 `items` 包含 1 至 5000 个对象。每项提供字符串 `fid`、`old_name`、`new_name`。分批时各自保留独立的文件和批次号。
3. 用 `write rename` 提交 `items-file`。保留返回的 `batch_id` 和 `record_file`，区分已完成、失败和结果未知的项。响应不明时核对原记录，避免生成新批次重提。用户要求整批撤销时，向 `write rename-revert` 提供该批的 `batch-id`、`record-file`。

## 目录整理

1. 用 `read file-organize init` 在私有位置建立任务。查询目录时传入对应的 `task-dir`，按上面的范围核对清单。
2. 在任务目录准备 JSON 方案，使用 `version` 4。新目录放入 `new_folders` 数组，每项包含以 `s_` 开头的 `plan_id`、现有锚点的 `parent_fid` 和不含父级跳转的相对 `path`。移动放入 `operations` 数组，每项含 `op`（值为 `move`）、`to`（目标 FID 或新目录的计划编号）及 `items`。每个对象只出现一次，带上查询返回的 `fid`、`parent_fid` 和 `origin_name`（取原文件名），有改名需求才填 `new_name`。
3. 先用 `read file-organize check` 核验 `task-dir` 和 `proposal-file`，核对预览、目录冲突、遗漏项和授权范围。以原文件运行 `write file-organize apply`，把对应预览的 `preview.plan_digest` 填入 `digest`。若方案变更，重新校验。续办用原任务目录和 `resume`，不新建任务。仅在用户要求撤销时用 `write file-organize undo`。

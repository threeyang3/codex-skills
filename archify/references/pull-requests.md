# PR 与分支变更图

只在明确要求时制作。用 `git merge-base`、目标分支和实际 head 固定比较范围，检查改名和工作区差异。保留理解变更所需的上下文，区分新增、修改和删除。普通评审或创建 PR 不需要生成图。

按工具目录中的 `references/pr-review.md` 准备 manifest。沿用主说明中的 `cli` 与浏览器限制。只检查范围时可省略 `--init "$pack"`。生成模板后填写标题和视图，再校验和构建。

```sh
node "$cli" pr preflight --repo-root "$repo" --base "$base" --head "$head" --mode on-demand --init "$pack" --json
node "$cli" pr validate "$manifest" --repo-root "$repo" --json
node "$cli" pr build "$manifest" --out-dir "$out" --repo-root "$repo" --json
```

核对静态图、图例、来源和比较的提交。视觉复核只用后台内置浏览器。用户明确要求把图附到 PR 时再核对目标与版本，用 `pr attach --dry-run` 检查拟写入内容，保留原描述和已有附件。

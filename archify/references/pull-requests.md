# PR 与分支变更图

只在明确要求时制作。普通评审或创建 PR 不需要生成图。沿用主说明中的 `cli` 与浏览器限制，参阅工具目录中的 `references/pr-review.md`。

`pr preflight` 会计算目标分支与实际 head 的共同祖先，返回 `baseSha` 和 `headSha`。只检查范围或已有清单时省略 `--init "$pack"`。

```sh
node "$cli" pr preflight --repo-root "$repo" --base "$base" --head "$head" --mode on-demand --init "$pack" --json
```

按这两个提交检查改名和增删改，单独标明未提交的工作区差异。在 `$pack/pr-pack.json` 填好标题、摘要和视图，保留理解变更所需的上下文。`pr build` 会校验清单、视图与提交，仅在单独诊断时用 `pr validate`。

```sh
node "$cli" pr build "$pack/pr-pack.json" --out-dir "$out" --repo-root "$repo" --json
```

确认回执中的 `revisions.verified` 为 `true`，核对静态图、图例、来源和比较的提交。视觉复核只用后台内置浏览器。用户明确要求把图附到 PR 时再核对目标与版本，用 `pr attach --dry-run` 检查拟写入内容，保留原描述和已有附件。

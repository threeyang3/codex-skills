# 个人 Codex Skills

仓库维护 14 个可独立安装的技能。安装后可直接用 `$技能名` 点名。标为「手动」的入口在 `agents/openai.yaml` 中设置了 `policy.allow_implicit_invocation: false`。其余技能按任务选择，日常开发无需先访谈、写任务书或做全项目审计。

| 技能 | 调用 | 适用范围 |
| --- | --- | --- |
| [product-discovery-interview](product-discovery-interview/SKILL.md) | 手动 | 需求访谈，明确会影响首版范围的选择 |
| [agent-goal-brief](agent-goal-brief/SKILL.md) | 手动 | 给独立执行者写任务书，注明目标、真实限制与验收依据 |
| [project-closeout](project-closeout/SKILL.md) | 手动 | 按指定范围检查交接、发布状态或工程资料 |
| [product-documentation](product-documentation/SKILL.md) | 按需 | 撰写产品文档，制作演示素材。仅拍摄时读取[截图指南](product-documentation/references/screenshots.md) |
| [product-demo-visuals](product-demo-visuals/SKILL.md) | 手动 | 兼容以前的截图调用，可独立安装 |
| [course-materials-to-notes](course-materials-to-notes/SKILL.md) | 按需 | 课程归档、逐讲笔记、原文重建和局部审校 |
| [homework-delivery](homework-delivery/SKILL.md) | 按需 | 完整作业、实验报告与提交包。简短答疑直接处理 |
| [hpc-agent](hpc-agent/SKILL.md) | 按需 | 仅在目标确定为共享 h100-15 集群时管理任务 |
| [model-training](model-training/SKILL.md) | 按需 | 在指定环境复现官方配方、做自研实验或恢复训练 |
| [private-static-site-deploy](private-static-site-deploy/SKILL.md) | 按需 | 在 Cloudflare Workers Static Assets 与 Access 上部署或审查私有静态站点 |
| [manga-organize](manga-organize/SKILL.md) | 按需 | 漫画整理、修版、续做、章节与书目验证、按授权归档 |
| [manjian-library](manjian-library/SKILL.md) | 按需 | 查找、登记及整理漫笺书库 |
| [mediabase-maintenance](mediabase-maintenance/SKILL.md) | 按需 | 维护指定的 MediaBase 文娱库及配套插件 |
| [quark-drive-local](quark-drive-local/SKILL.md) | 按需 | 通过已核验版本的本机夸克 CLI 操作用户指定文件 |

### 使用前提

- `hpc-agent` 依赖已配置的集群连接与远端 CLI。`model-training` 按实际环境选择调度方式，只有经过验证的监督与续训机制才能支持无人值守恢复。两项技能源自 [hpc-agent](https://github.com/threeyang3/hpc-agent) 的 `skills/`，此处单独维护。
- `agent-goal-brief` 与 `project-closeout` 分别改编自 [khazix-skills](https://github.com/KKKKhazix/khazix-skills) 的 leader 和 neat-freak。目录内保留了[任务书来源](agent-goal-brief/UPSTREAM.md)和[收尾流程来源](project-closeout/UPSTREAM.md)及 MIT 许可。
- `quark-drive-local` 依赖本地已授权的厂商 CLI 和 Node.js 18+。保留原 CLI 文件，单独禁用原版 `quarkclouddrive` 技能即可。用 `node quark-drive-local/scripts/drive.cjs --check` 离线核对构建。升级后需重新检查厂商版本。封装拒绝会话参数，不能保证厂商零遥测。

## 第三方技能的本地适配

[prepare_codex.py](tools/prepare_codex.py) 使用本机已有的上游包，在独立暂存目录生成副本。仓库只提供[适配说明](tools/profiles)和修改逻辑，不分发上游程序。Python 3.9+，不安装软件、不改动源目录、不更新应用配置。请使用未经适配的上游目录，输出位置不可已有同名技能。

```sh
python3 tools/prepare_codex.py /path/to/upstream/archify /path/to/staging
```

- `frontend-design`、`hv-analysis`、`archify-pr` 改为手动调用。横纵分析报告默认不署名。
- `obsidian-cli`、`obsidian-markdown`、`json-canvas` 仅用于对应工具、语法和文件格式。
- `storage-analyzer` 默认按范围只读分析。整机盘点显式使用 `--full`，交互服务需要 `--interactive`，不会自动打开浏览器。
- `archify` 基于 3.3 的本机版，保留原生渲染、来源核验和静态 SVG 导出，关闭外部浏览器入口。按生成的说明使用内置浏览器复核，不将人工检查记为原版 browser-check。

上游版本变化时先核对脚本差异，再重建并测试。安装前检查目标是否为共享链接，备份原目录及链接，避免向其他客户端写入专属规则。切换到新副本后核对 Codex 发现的路径和调用策略。第三方自动更新可能替换适配内容。

## 用 CC Switch 安装和更新

1. 在 CC Switch 的 **Skills → 仓库管理** 添加并启用 `threeyang3/codex-skills`，分支填 `main`，目录留空，从仓库根目录发现 skill。
2. 安装新 skill 时，打开 **Skills → 发现**，点击 **刷新仓库**，搜索 skill 名称。在 **安装到** 选择 **Codex**，再点击 **安装**。
3. 更新已安装的 skill 时，在 **Skills** 中选择 **检查更新**，选中要更新的条目并确认。若预期的更新未出现，先确认改动已进入 GitHub 的 `main`，再核对安装来源。
4. 在 **已安装** 中确认条目的来源为 `threeyang3/codex-skills`，且 **Codex** 已启用。若同名条目显示为「本地导入」，先把需要保留的改动合入仓库，再卸载该条目并从 **发现** 页安装仓库版本。

## 发布新建或修改的 Skill

GitHub 的 `main` 是 CC Switch 的更新来源。在仓库工作副本中编辑和提交，发布后通过 CC Switch 同步到 Codex。CC Switch 更新会用仓库内容替换安装副本，请先把要保留的修改合入 Git。

1. 有仓库写权限时，先进入 `codex-skills` 工作副本，检查并处理未提交的改动，再同步 `main`。首次贡献可先克隆仓库。

   ```sh
   git status --short --branch
   git switch main
   git pull --ff-only origin main
   ```

2. 新建 skill 时，在仓库根目录添加同名目录，放入 `SKILL.md` 和所需的脚本、模板或参考资料，并在 README 中登记。修改已有 skill 时，编辑对应目录。
3. 提交前核对 `SKILL.md` 的 `name`、`description`、相对链接和配套文件，运行相关本地检查。只暂存本次要公开的文件，确认差异中没有凭据、个人信息或私有资料。
4. 提交并推送到 `main`。以下以修改 `manga-organize` 为例，如果同时修改了 README，也将其暂存。

   ```sh
   git add -- manga-organize/
   git diff --cached --check
   git diff --cached
   git commit -m "Update manga-organize skill"
   git push origin main
   ```

   使用 PR 时，合并到 `main` 后再按上面的步骤安装或检查更新。

## 本地验证

在仓库根目录运行课程校验器的单元测试和夸克封装的离线模拟测试。两者都不需要云盘账户。

```sh
python3 -m unittest discover -s course-materials-to-notes/scripts -p 'test_*.py'
node --test quark-drive-local/scripts/drive.test.cjs
```

课程笔记包可用 `python3 course-materials-to-notes/scripts/verify_pack.py <pack-root>` 检查。按课程范围选用 `--expected-notes` 和 `--expected-lectures`。结构检查不能证明数学内容正确。

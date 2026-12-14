# 个人 Codex Skills

仓库维护 28 个可独立安装的技能。安装后可直接用 `$技能名` 点名。标为「手动」的入口在 `agents/openai.yaml` 中设置了 `policy.allow_implicit_invocation: false`。其余技能按任务选择，日常开发无需先访谈、写任务书或做全项目审计。

| 技能 | 调用 | 适用范围 |
| --- | --- | --- |
| [skill-manager](skill-manager/SKILL.md) | 按需 | 管理技能来源、排查冲突、选择性合并更新，复核模型升级后仍需保留的限制 |
| [product-discovery-interview](product-discovery-interview/SKILL.md) | 手动 | 需求访谈，明确会影响首版范围的选择 |
| [agent-goal-brief](agent-goal-brief/SKILL.md) | 手动 | 给独立执行者写任务书，注明目标、真实限制与验收依据 |
| [project-closeout](project-closeout/SKILL.md) | 手动 | 按指定范围检查交接、发布状态或工程资料 |
| [product-documentation](product-documentation/SKILL.md) | 按需 | 撰写产品文档，制作演示素材。仅拍摄时读取[截图指南](product-documentation/references/screenshots.md) |
| [frontend-design](frontend-design/SKILL.md) | 手动 | 新界面与视觉改版探索 |
| [theme-site](theme-site/SKILL.md) | 按需 | 为歌手、作家、演员等设计与制作主题网站、粉丝站和作品展馆，支持多版预览及审美评审 |
| [hv-analysis](hv-analysis/SKILL.md) | 手动 | 用横纵分析法做比较研究 |
| [archify](archify/SKILL.md) | 按需 | 架构图、流程图、专题页和明确需要的 PR 变更图 |
| [course-materials-to-notes](course-materials-to-notes/SKILL.md) | 按需 | 课程归档、逐讲笔记、原文重建和局部审校 |
| [humanities-notes](humanities-notes/SKILL.md) | 按需 | 整理人文社科课堂随记，保留个人思考，用同讲材料补漏，默认写回 Obsidian |
| [homework-delivery](homework-delivery/SKILL.md) | 按需 | 完整作业、实验报告与提交包。简短答疑直接处理 |
| [hpc-agent](hpc-agent/SKILL.md) | 按需 | 仅在目标确定为共享 h100-15 集群时管理任务 |
| [model-training](model-training/SKILL.md) | 按需 | 在指定环境复现官方配方、做自研实验或恢复训练 |
| [private-static-site-deploy](private-static-site-deploy/SKILL.md) | 按需 | 在 Cloudflare Workers Static Assets 与 Access 上部署或审查私有静态站点 |
| [wrangler](wrangler/SKILL.md) | 按需 | Wrangler 命令、目标环境、配置与资源绑定、版本发布及回滚 |
| [workers-best-practices](workers-best-practices/SKILL.md) | 按需 | Workers 运行时的请求隔离、异步任务、流式响应与平台接口 |
| [workers-development](workers-development/SKILL.md) | 按需 | 复现和调试 Worker 请求、绑定与日志，区分模拟数据和真实资源 |
| [manga-organize](manga-organize/SKILL.md) | 按需 | 漫画整理、修版、续做、章节与书目验证、按授权归档 |
| [manjian-library](manjian-library/SKILL.md) | 按需 | 查找、登记及整理漫笺书库 |
| [mediabase-maintenance](mediabase-maintenance/SKILL.md) | 按需 | 维护指定的 MediaBase 文娱库及配套插件 |
| [quark-drive-local](quark-drive-local/SKILL.md) | 按需 | 通过已核验版本的本机夸克 CLI 操作用户指定文件 |
| [storage-analyzer](storage-analyzer/SKILL.md) | 按需 | 分析磁盘和目录占用，按需生成存储报告 |
| [obsidian-cli](obsidian-cli/SKILL.md) | 按需 | 运行中 Obsidian 的索引、命令和插件调试 |
| [obsidian-markdown](obsidian-markdown/SKILL.md) | 按需 | 双链、嵌入、提示块等 Obsidian 语法 |
| [json-canvas](json-canvas/SKILL.md) | 按需 | JSON Canvas 白板文件 |
| [eagle](eagle/SKILL.md) | 按需 | 查询与管理本机 Eagle 素材库 |
| [realman1-camera-calibration](realman1-camera-calibration/SKILL.md) | 按需 | 机械臂腕部与固定相机的标定、复核和归档 |

原 `$product-demo-visuals` 改用 `$product-documentation`，注明只要截图。原 `$archify-pr` 改用 `$archify`，注明需要 PR 变更图。旧入口可在更新后卸载。

## 使用前提

- 三个 Workers 技能按需独立使用，改编自 [Cloudflare Skills](https://github.com/cloudflare/skills/tree/a1a43d22585ad23bc4e51dc45dd70be030315939/skills)。每个目录保留原版 Apache-2.0 许可与来源。按项目现有工具工作，不附带 CLI、账号或插件。Workers Static Assets 与 Access 的私站部署仍由 `private-static-site-deploy` 处理。

- `hpc-agent` 依赖已配置的集群连接与远端 CLI。`model-training` 按实际环境选择调度方式，只有经过验证的监督与续训机制才能支持无人值守恢复。两项技能源自 [hpc-agent](https://github.com/threeyang3/hpc-agent) 的 `skills/`，此处单独维护。
- `agent-goal-brief` 与 `project-closeout` 分别改编自 [khazix-skills](https://github.com/KKKKhazix/khazix-skills) 的 leader 和 neat-freak。目录内保留了[任务书来源](agent-goal-brief/UPSTREAM.md)和[收尾流程来源](project-closeout/UPSTREAM.md)及 MIT 许可。
- 三个笔记与白板技能改编自 [Obsidian Skills](https://github.com/obsidianmd/obsidian-skills/tree/9c9560a870fd490b0e1a847f2c8401a50e2d931d/plugins/obsidian/skills)，各自保留 MIT 许可。`obsidian-cli` 需要开启 CLI 的 Obsidian。笔记和 JSON Canvas 的格式说明可以独立使用。
- `humanities-notes` 可直接编辑 Markdown 文件。可选的 `~/.local/share/codex-skill-tools/humanities-notes/course-root.txt` 只在本机保存一行课程目录路径，未指定笔记库时用于定位。

### 单独管理本机工具

CC Switch 更新时会替换技能目录。配套程序、登录状态和设备资料放在 `~/.local/share/codex-skill-tools/`，更新技能时无需重装这些工具。首次在新设备使用时按需准备。

| 子目录 | 所需内容 |
| --- | --- |
| `archify/` | 已适配 [Archify 3.3.5](https://github.com/tt-a1i/archify/releases/tag/v3.3.5)，兼容 3.3.4。使用原生静态检查和内置浏览器复核 |
| `hv-analysis/` | 可选的报告结构和 HTML、PDF 转换器，默认不填作者 |
| `storage-analyzer/` | 可选的整机扫描与报告工具。整机扫描需要 `--full`，交互服务需要 `--interactive`。回收范围见[存储分析](storage-analyzer/SKILL.md) |
| `eagle/` | Eagle 工具的 `scripts/eagle-api-cli.js` 及 `references/`，运行时需本机 Eagle MCP 插件 |
| `realman1-camera-calibration/` | 自备设备说明 `LOCAL.md`、私有 `references/` 与 `scripts/` |
| `quarkclouddrive/` | Node.js 18+ 与已授权的厂商 CLI。保留两个脚本和私有数据相对位置，见[使用说明](quark-drive-local/SKILL.md) |

[prepare_runtime.py](tools/prepare_runtime.py) 仅用于表中前三种工具的首次准备或上游程序换版。在完整仓库中用 Python 3.9+ 从未适配的上游目录生成新目录，保留许可与原文。脚本不会安装软件或改动原目录。升级时先审查版本差异，再暂存、验证和替换对应工具。示例使用 Archify 的本地上游目录。

```sh
python3 tools/prepare_runtime.py /path/to/upstream/archify /path/to/staging
```

横纵分析和存储分析按 [Khazix 上游版本](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96)各自的完整技能目录核对摘要。存储分析只接受此次核验的版本，准备时还要用到仓库中的[路径检查](tools/storage_policy.py)、系统说明与许可。旧安装可从换版前的备份恢复。

夸克封装只接受核验过的主脚本和工作脚本组合。用 `node quark-drive-local/scripts/drive.cjs --check` 离线核对，厂商升级后需复核。封装拒绝传递会话参数，无法保证厂商零遥测。

## 技能管理

可直接说「用 `$skill-manager` 复查哪些流程可以放宽，先给建议」或「检查第三方技能更新，保留个人改动」。管理技能会区分现状检查与实际变更。模型或工具升级后，优先通过真实任务核对效果，保留必要的授权、隐私和验证条件。

[维护说明](skill-manager/references/maintenance.md) 介绍本机维护目录和现有检查工具。可选的 `~/.local/share/codex-skill-tools/skill-manager/workspace.txt` 只存一行维护目录的绝对路径，方便在其他项目定位本机工作副本。未设置时仍可做技能审查和改写。

## 用 CC Switch 安装和更新

1. 在 CC Switch 的 **Skills → 仓库管理** 添加并启用 `threeyang3/codex-skills`，分支填 `main`，目录留空，从仓库根目录发现 skill。
2. 安装新 skill 时，打开 **Skills → 发现**，点击 **刷新仓库**，搜索 skill 名称。在 **安装到** 选择 **Codex**，再点击 **安装**。
3. 更新已安装的 skill 时，在 **Skills** 中选择 **检查更新**，选中要更新的条目并确认。若预期的更新未出现，先确认改动已进入 GitHub 的 `main`，再核对安装来源。
4. 在 **已安装** 中确认条目的来源为 `threeyang3/codex-skills`，且 **Codex** 已启用。若同名条目显示为「本地导入」，先把需要保留的改动合入仓库，再卸载该条目并从 **发现** 页安装仓库版本。

建议用软链接让 `~/.codex/skills/<名称>` 指向 `~/.cc-switch/skills/<名称>`。避免在 `~/.agents/skills` 安装同名副本。更新完成后可开新会话使用新版。

在已同步到目标版本的仓库根目录核对来源、登记哈希、实际文件和链接。适用于 CC Switch 4.0.52 默认目录，检查不联网也不更新安装。

- `python3 tools/check_install.py theme-site skill-manager` 只检查列出的技能。
- `python3 tools/check_install.py --installed` 跳过完全未安装的项，仍检查残留目录、失效链接及已撤下的旧登记。
- `python3 tools/check_install.py` 严格核对全库，未安装也会报告异常。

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

在仓库根目录按改动范围运行维护工具、课程校验器和夸克封装的离线测试。无需云盘账户或访问真实用户资料。

```sh
python3 -m unittest discover -s tools -p 'test_*.py'
python3 -m unittest discover -s course-materials-to-notes/scripts -p 'test_*.py'
node --test quark-drive-local/scripts/drive.test.cjs
```

课程笔记包可用 `python3 course-materials-to-notes/scripts/verify_pack.py <pack-root>` 检查。按课程范围选用 `--expected-notes` 和 `--expected-lectures`。结构检查不能证明数学内容正确。

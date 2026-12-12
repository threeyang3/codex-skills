---
name: wrangler
description: 处理 Cloudflare Wrangler 命令、项目配置、环境与资源绑定、预览、发布或回滚。适用于明确指定 Wrangler 或由项目脚本使用它的任务。仅修改 Worker 业务逻辑或普通网页时无需触发。
---

# Wrangler 命令与配置

先弄清此次命令实际作用于哪个项目、环境和资源。已有脚本、锁文件、项目内 Wrangler 版本和命令帮助最能说明本机行为。涉及版本差异时查 [Wrangler 命令](https://developers.cloudflare.com/workers/wrangler/commands/)与项目内 `wrangler/config-schema.json`。沿用项目现有工具，避免仅因出现 Cloudflare 就安装 Wrangler、改用另一套 CLI 或升级依赖。

## 配置为什么没有生效

- 从运行目录、脚本参数和构建输出定位实际使用的 `wrangler.jsonc`、`wrangler.json` 或 `wrangler.toml`。若框架生成部署配置，修改生成它的源文件，重建后核对目标值。
- 对照[环境继承规则](https://developers.cloudflare.com/workers/wrangler/environments/)检查目标环境自己的变量与绑定。默认环境可用不能证明 staging 也已声明所需资源。
- [Cloudflare Vite 插件](https://developers.cloudflare.com/workers/vite-plugin/reference/cloudflare-environments/)在开发或构建时用 `CLOUDFLARE_ENV` 选择环境。构建产物可能已经展开为单一环境。选错时用正确环境重新构建，避免用发布参数强行切换。
- 核对绑定名与资源标识，留意省略标识触发自动创建，以及发布覆盖控制台现有变量或路由的可能性。密钥值不进入源码、命令参数或日志。

## 发布的实际影响

按本次授权区分只读检查、试打包、上传新版本、切换流量与修改数据。运行前检查相关项目脚本是否带有部署、登录或自动打开浏览器等副作用。需要验证打包且当前版本支持时，可在隔离输出目录使用 `wrangler deploy --dry-run --outdir <目录>`。试打包无法证明线上权限、流量或访问控制正确。

- 核对目标账号、Worker、环境与资源。预览地址的访问限制和绑定隔离分别确认。涉及 Workers Static Assets 与 Access 的私站交付时沿用项目的私站部署流程，避免重复发布。
- [密钥变更](https://developers.cloudflare.com/workers/configuration/secrets/)也可能触发发布。`wrangler secret put` 会立即部署，需要暂存时查当前版本的 `wrangler versions secret`。
- [代码回滚](https://developers.cloudflare.com/workers/versions-and-deployments/rollbacks/)不会一并还原关联数据。按受影响的部分核对版本、流量和资源状态，说明尚未验证的部分。

改编自 Cloudflare 的 [wrangler](https://github.com/cloudflare/skills/tree/a1a43d22585ad23bc4e51dc45dd70be030315939/skills/wrangler)，已重写触发条件、操作范围和验证建议。保留 [Apache-2.0 许可](LICENSE)。

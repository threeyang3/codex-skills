---
name: private-static-site-deploy
description: Deploy, migrate or verify a private static site on Cloudflare Workers Static Assets with Zero Trust Access, custom domains and optional GitHub builds. Use when this stack is selected. Skip public sites, full-stack backends and general hosting comparisons.
---

# 部署私有静态站点

按本次请求选择配置、迁移、发布或只读核验。仅核验时不修改远端。先确认目标账号、仓库、域名、Worker、访问名单和允许变动的范围，复用已经确认的信息。仅操作获授权的资源。生产 DNS、仓库可见性、停用旧入口或删除工作流超出已有授权时，先说明影响并取得同意。

## 核对现有环境

- 先查已有 GitHub 仓库权限、站点入口、Access 应用、策略和自动构建。按任务使用可用的连接器、API 或已登录 CLI。只为缺失的登录、授权或敏感凭据交接请求用户操作。
- GitHub App 仅申请目标仓库权限，Cloudflare 令牌限定到需要的账号、区域和操作。凭据通过受保护的登录界面或密钥存储录入，避免出现在聊天、命令输出、仓库和构建日志中。
- 复用现有 Zero Trust 团队和身份提供商。首次接入时核实当前套餐、允许的登录方式及 OAuth 回调地址。Google 登录可参考 `https://<team-name>.cloudflareaccess.com/cdn-cgi/access/callback`，以实际团队配置为准。按访问要求选择 Google 或邮件一次性验证码，不默认放宽有效期。
- 复用已托管的域名。确需迁移 DNS 时，核对现有记录、邮件 MX、验证 TXT、DNSSEC 与注册商设置，准备切换及回滚方案。不要默认改动根域名、名称服务器或其他站点的代理状态。

## 先保护入口，再上传私有内容

1. 核实源仓库私有性和构建输出。排除密钥、缓存、日志、源文件及无关资料。旧站仍公开时，禁止将私有内容同步到旧站或继续使用可直接访问的公开源站。
2. 先为目标域名和所有受保护路径建立或复核 `self_hosted` Access 应用。检查匹配顺序、例外规则和放行范围，默认只允许指定身份。例如邮箱规则可使用 `{"decision":"allow","include":[{"email":{"email":"<owner-email>"}}]}`。登录方式和访问授权分别核验。
3. 在首次部署前关闭 `workers.dev` 与预览地址，检查已有别名和旧部署。新增入口先用无敏感内容的测试页验证保护生效。只在受保护域名或本地调试，禁止临时开放私有内容。
4. 根据项目配置使用受支持的 Wrangler、Workers 上传 API 或已有构建系统部署。绑定的自定义域名、证书、静态资源目录和环境必须与 Access 覆盖范围一致。保留最近可回滚的安全版本。

新建站点可参考以下 `wrangler.jsonc`，替换占位符并按实际构建目录和已验证的兼容日期调整。已有项目保留适用配置。

```jsonc
{
  "$schema": "node_modules/wrangler/config-schema.json",
  "name": "<worker-name>",
  "compatibility_date": "<YYYY-MM-DD>",
  "workers_dev": false,
  "preview_urls": false,
  "routes": [
    { "pattern": "<subdomain>.<domain>", "custom_domain": true }
  ],
  "assets": { "directory": "./dist" }
}
```

## 自动部署仅在需要时配置

沿用本机和仓库 CI 规则。推送或触发前先本地验证，核对分支、路径和本次提交的已有结果，避免重复部署。每个环境保留一个有效部署入口。切换前核对回滚路径，按授权停用重复部署，保留安全、合并、发布检查及工作流的其他职责。

- **Cloudflare Workers Builds**。复用指定仓库的连接和受限构建令牌，核对 `branch_includes`、`path_includes`、`root_directory`、`build_command` 和 `deploy_command`。关闭不需要的预览。只有直接提交构建产物时才适用 `dist/**` 与 `wrangler.jsonc` 的路径示例。远端构建还需覆盖源码、依赖锁文件和构建配置。
- **GitHub Actions**。使用兼容的 Wrangler 版本，通过受保护的环境提供 `CLOUDFLARE_ACCOUNT_ID` 和受限的 `CLOUDFLARE_API_TOKEN`。用 `workflow_dispatch` 或按分支和路径触发，缓存依赖。只自动取消已被取代的验证任务。
- 部署和发布独立于可自动取消的验证流程，按站点和环境串行。仅设 `cancel-in-progress: false` 仍可能替换排队中的任务。支持多项排队时可用 `concurrency: { group: "cloudflare-<site>-<environment>", queue: max, cancel-in-progress: false }`。不支持或队列已满时，等前一项完成再触发。
- 失败先查日志及已部署版本，确认修复或瞬时故障后再重试必要部分。配额或计费受阻时停止重试。

## 上线验收与迁移

- 用未登录的真实请求检查首页、深层链接和代表性静态文件。确认进入预期 Access 登录流程或被拒绝，响应中没有私有内容。单一状态码或登录按钮不足以证明权限正确。
- 通过获授权的登录会话核对预期身份提供商、允许用户的页面内容、资源与导航。有可用的未授权测试身份时验证拒绝路径。按本机浏览器规则后台检查，缺少登录条件时说明未测项。
- 核对 `workers.dev`、预览 URL、历史别名与旧公开源站。新站验证通过后，按迁移授权停用旧 GitHub Pages 等入口并复测。如果旧入口尚可公开取得相关内容，明确报告风险，不能宣称私有化完成。
- 对照实际 Worker 版本、部署来源、构建路径和访问配置。检查本次变更和构建日志是否泄露凭据。报告已核验范围、未完成的切换或需用户处理的登录步骤，避免展示敏感值。

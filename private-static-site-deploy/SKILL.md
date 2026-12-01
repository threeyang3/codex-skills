---
name: private-static-site-deploy
description: Configure and deploy private static websites using GitHub private repositories, Cloudflare Workers Static Assets, Cloudflare Zero Trust Access (Google OAuth / One-Time PIN), custom domains, and path-filtered automatic deployment. Use when publishing personal notes, internal docs, or private static apps with zero public exposure; not for public showcase sites or full-stack dynamic backends.
---

# 私有静态网站配置与部署（Cloudflare Workers + Zero Trust Access）

本 skill 将静态网站从本地项目或公开 GitHub Pages 迁移/部署为**代码私有 + 网站私有**的长期可维护架构，基于 **GitHub Private Repository + Cloudflare Workers Static Assets + Cloudflare Zero Trust Access**，并支持自定义域名、第三方登录（如 Google）和按需自动部署（避免高频提交浪费构建额度）。

## 触发边界

- **适用于**：个人学习笔记、科研实验记录、内部知识库、带隐私数据的静态站点部署或私有化改造；为已有站点绑定自定义域名、接入 Cloudflare Access 登录验证、配置防高频触发的自动部署。
- **不适用于**：纯公开展示站（直接用 GitHub Pages 即可）、需要服务端数据库/复杂后端的动态应用、或在无用户授权情况下修改生产 DNS / 删除现有公开站点。

## 核心安全原则（零暴露顺序）与 API 优先执行

- **API 优先，尽量免去用户手动点控制台**：只要当前会话具备 Cloudflare MCP（`cloudflare_cloudflare` 的 `execute` 工具）或已登录 `cf` / `wrangler` CLI，Agent 应**直接通过 API 完成所有 Cloudflare 操作**（Access 应用与白名单、Worker 静态资源部署、自定义域名绑定、关闭 `workers.dev`、以及 Git 构建触发器配置），**不得让用户重复进控制台手动填写**。
- **仅在首次账号基建缺失时引导用户点控制台**：只有当账号尚未开通 Zero Trust、未配置第三方 OAuth（需输入 Client Secret）、域名尚未迁入 Cloudflare（需在注册商改 NS）、或 GitHub App 尚未授权时，才由用户执行一次性控制台操作。

部署或切换域名时必须严格遵守以下顺序，确保隐私数据 **0 秒公网裸奔**：

1. **先建 Access 保护应用**（绑定目标域名与放行白名单），再公开或绑定 Worker 路由。
2. **关闭未受保护的副入口**：绑定自定义域名后，务必关闭默认 `*.workers.dev` 路由和 `preview_urls`。
3. **不给公开源站套壳**：不要把公开 GitHub Pages 留作源站（别人可绕过域名直接访问 `*.github.io`）；应直接用 Cloudflare Workers Static Assets 托管，并在验证通过后停用旧 GitHub Pages。
4. **绝不在代码或聊天中明文提交凭据**：API Token、OAuth Client Secret 仅由用户在控制台或 GitHub Secrets 中直接填写。

---

## 阶段一：一次性基础设施准备（账号级复用）

以下 3 项在同一个 Cloudflare 账号下只需完成一次，后续新建任意私有站点均可直接复用：

### 1. 开通 Cloudflare Zero Trust（Free 套餐）
- 在 Cloudflare Zero Trust 控制台选择 **Free** 套餐（免费支持 50 用户）并设置 Team Name，得到登录域 `<team-name>.cloudflareaccess.com`。
- 默认自带 **One-time PIN（邮箱一次性验证码）** 登录方式。

### 2. 接入 Google（或 GitHub）一键登录（可选，推荐）
1. 在 Google Cloud Console → 凭据 → 创建 **OAuth 2.0 客户端 ID（Web 应用）**，将授权重定向 URI 填为：
   ```text
   https://<team-name>.cloudflareaccess.com/cdn-cgi/access/callback
   ```
2. 在 Cloudflare Zero Trust 控制台左侧进入 **Integrations → Identity providers**（中文：**集成 → 身份提供商**）→ **Add new identity provider** → 选择 **Google**（个人账号选 `Google`，非 `Google Workspace`），填入 Client ID 与 Client Secret 并保存。
3. 接入后所有挂在该账号下的 Access 应用均可自动复用该 Google 登录入口，但依然只放行各自白名单里的邮箱。

### 3. 将根域名 DNS 托管到 Cloudflare（如需自定义域名）
1. 在 Cloudflare 控制台添加根域名 `<domain>`，选择 **Free** 套餐并扫描现有 DNS 记录。
2. **核对并防坑**：
   - 与原域名注册商的 DNS 记录逐条核对，尤其注意漏扫的验证类 `TXT` 记录（例如 GitHub Pages 的 `_github-pages-challenge-<user>`）以及邮箱 `MX`/`TXT` 记录，缺失需手动补齐。
   - 若根域名或 `www` 仍指向原有 GitHub Pages，将对应 `A`/`CNAME` 记录的代理状态设为 **灰色云朵（仅 DNS / DNS only）**，防止影响原站 HTTPS 证书续签或触发重定向循环。
3. 在原域名注册商处关闭 DNSSEC（如有），将 NS 名称服务器替换为 Cloudflare 提供的两条 `*.ns.cloudflare.com`，等待状态变为 **Active**。

---

## 阶段二：单站点配置与部署流程

每新建一个私有静态站点，按以下 5 步执行：

### 1. 准备仓库与 `wrangler.jsonc`
- 确保 GitHub 仓库为 **Private**，并添加 `.gitignore`（忽略 `.DS_Store`、`node_modules/`、`*.log` 等）。
- 在仓库根目录创建 `wrangler.jsonc`（使用当天日期作为 `compatibility_date`，开启静态资源目录与可观测性）：

```jsonc
{
  "$schema": "node_modules/wrangler/config-schema.json",
  "name": "<worker-name>",
  "compatibility_date": "<YYYY-MM-DD>",
  "workers_dev": false,
  "preview_urls": false,
  "routes": [
    {
      "pattern": "<subdomain>.<domain>",
      "custom_domain": true
    }
  ],
  "assets": {
    "directory": "./dist"
  },
  "observability": {
    "enabled": true,
    "traces": {
      "enabled": true
    }
  }
}
```

> 若暂不绑定自定义域名、先用 `*.workers.dev` 调试，可临时设 `"workers_dev": true` 并省略 `routes`，待绑定自定义域名后再改回 `"workers_dev": false`。

### 2. 创建 Cloudflare Access 应用与白名单策略（先于公开路由）
通过 Cloudflare API 或控制台创建 `self_hosted` Access 应用：
- **Domain**：`<subdomain>.<domain>`
- **Session Duration**：推荐 `730h`（1 个月，减少频繁重复验证；也可按敏感度设为 `24h`）
- **Allow Policy**：`decision: "allow"`，`include` 中填写允许访问的邮箱列表（如 `[{ "email": { "email": "<owner-email>" } }]`）
- **Auto redirect**：若仅保留 Google 一种登录方式，可开启 `auto_redirect_to_identity: true` 跳过中转选择页；若保留邮箱验证码作备用，则保持 `false`。

### 3. 部署 Workers Static Assets 并绑定域名
- **首次部署**：可通过 Cloudflare Workers Direct Upload API（`assets-upload-session` → 分桶上传 `assets/upload?base64=true` → `PUT /workers/scripts/<name>`）、本地 `wrangler deploy` 或下方的 Git 自动构建完成。
- **绑定自定义域名**：将 `<subdomain>.<domain>` 附加到 `<worker-name>`（`PUT /accounts/{account_id}/workers/domains`，`enabled: true`, `previews_enabled: false`），Cloudflare 会自动签发免费 HTTPS 证书；同时确保原 `workers.dev` 路由已关闭（`enabled: false`）。

### 4. 配置按需自动部署（避免高频提交浪费构建额度）

**方案 A：Cloudflare Workers Builds 直接联动 GitHub（推荐，优先由 Agent 通过 API 全自动完成）**

1. **优先 API 自动配置**（前提：账号下已通过 Cloudflare GitHub App 授权目标仓库，且已有可用的 build token）：
   - 查询现有构建令牌：`GET /accounts/{account_id}/builds/tokens`（复用已有 `build_token_uuid`，无需重建）。
   - 绑定仓库连接：`PUT /accounts/{account_id}/builds/repos/connections`（连接对应 GitHub 私有仓库）。
   - 创建按需构建触发器：`POST /accounts/{account_id}/builds/triggers`，关键参数：
     - `branch_includes`: `["main"]`
     - `path_includes`: `["dist/**", "wrangler.jsonc"]`（**切勿包含 `*`**，否则过滤失效）
     - `root_directory`: `"/"`
     - `build_command`: `""`（纯静态站点留空；有构建脚本则填如 `node build.mjs`）
     - `deploy_command`: `"npx wrangler deploy"`
     - 关闭预览构建（私有站无需公开预览且省额度）
2. **仅在首次授权 GitHub App 时由用户在控制台操作**：
   - 进入 **Workers & Pages → `<worker-name>` → Settings → Build → Connect** 完成一次 GitHub App 授权（建议授权范围选 All repositories，后续新仓库即可 100% 走上方 API 自动绑定，无需再进控制台）。
   - 若在控制台手动填写，注意 **「根目录/路径」填 `/`**（不要填通配符），取消勾选 **「启用预览构建」**，并在 **「构建监视路径 → 包括路径」** 删掉 `*`、只保留 `dist/**` 与 `wrangler.jsonc`。
3. 如仓库此前存在 GitHub Actions 部署文件，**删除旧 workflow**，避免同一推送触发双重部署。

**方案 B：GitHub Actions 部署（备选，适合需完全手动点击触发的场景）**
- 使用 `cloudflare/wrangler-action@v3`，**务必显式指定 `wranglerVersion: "4"`**（默认旧版 3.90.0 不支持纯静态 `wrangler.jsonc` 无 `main` 入口）。
- 配置 `on.push.paths: ["dist/**", "wrangler.jsonc"]`、`on.workflow_dispatch` 与 `concurrency: { group: "cloudflare-deploy", cancel-in-progress: true }`。
- Secrets 仅需配置 `CLOUDFLARE_ACCOUNT_ID` 和使用 Cloudflare「Edit Cloudflare Workers」模板生成的受限 `CLOUDFLARE_API_TOKEN`。

### 5. 停用旧公开入口（如曾启用 GitHub Pages）
确认新域名登录与页面渲染完全正常后，停用 GitHub Pages（`DELETE /repos/<owner>/<repo>/pages`）并移除旧 `pages.yml`。

---

## 阶段三：上线验收清单

交付前必须用真实请求核验以下 5 项，不凭想象宣布完成：

1. **鉴权拦截验证**：对目标域名执行 `curl -sI https://<subdomain>.<domain>/`，确认返回 `HTTP/2 302` 且 `location` 指向 `https://<team-name>.cloudflareaccess.com/cdn-cgi/access/login/...`、`www-authenticate` 包含 `Cloudflare-Access`。
2. **登录方式验证**：跟进登录页确认预期的 Google 登录按钮（及备用 OTP）正常渲染。
3. **副入口关闭验证**：确认 `<worker-name>.<account-subdomain>.workers.dev` 已禁用（`enabled: false`, `previews_enabled: false`），且旧 GitHub Pages 已停用（如适用）。
4. **构建触发器核验**：核对 Cloudflare Builds 触发器的 `branch_includes`（`["main"]`）、`path_includes`（不含 `*`，仅含 `dist/**` 与 `wrangler.jsonc`）与 `root_directory`（`/`）。
5. **仓库清洁**：确认 `wrangler.jsonc` 与当前远端配置一致，无重复部署 workflow，无明文密钥进入 Git 历史。

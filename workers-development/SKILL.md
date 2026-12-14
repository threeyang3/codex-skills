---
name: workers-development
description: 运行、复现和诊断 Cloudflare Workers 的开发环境、请求、绑定和运行时故障，或分析指定线上 Worker 的日志与追踪。适用于 Wrangler、cf 或 Cloudflare Vite 项目。普通前端调试无需触发。
---

# Workers 开发与调试

从能复现故障的最小请求入手。先区分开发服务没启动、请求没进入目标 Worker、处理逻辑出错和绑定调用失败。可复用已有日志或运行中的实例，不必为解释报错重启服务。

## 本地复现

按项目现有的开发脚本、环境和运行时版本选择 `wrangler dev`、`cf dev` 或 Vite。检查启动脚本是否会自动打开浏览器、调试器或登录页。遵守主机窗口限制，需要页面交互时仅用后台内置浏览器，不启动外部 Chrome 或 Chromium。

**本地进程可能访问真实资源。** 从所选环境的配置和启动输出核对[绑定去向](https://developers.cloudflare.com/workers/local-development/)。设为 `remote: true` 的绑定会访问远端。写测试数据、重放请求或触发定时任务前，核对数据库、对象存储、队列及外部服务的实际目标。只读排查时优先使用已有记录、模拟绑定或脱敏样例。

- 以开发服务实际监听的地址和端口为准。核对路由、方法、请求头和响应，再用已有追踪定位失败的绑定或子请求。
- 支持 [Local Explorer](https://developers.cloudflare.com/workers/local-development/local-explorer/) 时，可从本地开发服务的 `/cdn-cgi/local/explorer/api` 获取 OpenAPI 描述，按需选择只读操作。接口不可用时核对当前工具版本和启动提示，也可直接使用日志或测试。不要向生产域名探测本地接口。
- 修改后，能安全重放时用同一输入验证。可能重复写入、发信、扣费或触发下游时，用保留故障条件的脱敏样例和隔离绑定验证，说明与线上环境的差异。必要时补一个边界用例。只关闭自己启动且不再需要的服务。

## 线上取证

按账号、Worker、版本、时间窗口和请求标识缩小[可观测数据](https://developers.cloudflare.com/workers/observability/)范围。隐藏密钥、Cookie 和个人内容。没有日志时先说明缺口，避免擅自开启持续采集、发布调试代码或重放有副作用的生产请求。区分本地复现与线上已恢复。

改编自 Cloudflare 的 [workers-development](https://github.com/cloudflare/skills/tree/a1a43d22585ad23bc4e51dc45dd70be030315939/skills/workers-development)，已重写调试路径、浏览器限制与远程操作边界。保留 [Apache-2.0 许可](LICENSE)。

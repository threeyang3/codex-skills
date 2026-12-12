---
name: workers-best-practices
description: 编写、改进或审查 Cloudflare Workers 运行时代码，处理请求隔离、异步生命周期、流式响应、绑定类型和平台兼容性。纯 CLI 操作、静态页面修改或单纯部署无需触发。
---

# Workers 运行时实践

围绕实际改动和故障风险选取检查点。以当前项目的运行时、兼容日期、标志和生成类型为依据。仅在涉及具体版本、行为或限额时查[官方实践](https://developers.cloudflare.com/workers/best-practices/workers-best-practices/)及相应 API。小改动不必扩展为全项目审计。

## 请求和资源的生命周期

- 同一实例可以先后或交错处理多个请求。把用户身份、请求对象和请求相关的 I/O 留在对应处理上下文中。可复用的只读配置无须每次重建。
- 决定响应成败的操作应在返回成功前确认结果。允许在响应后完成的短任务可交给 [`ctx.waitUntil(...)`](https://developers.cloudflare.com/workers/runtime-apis/context/)，保留方法接收者并处理失败。需要持久化、重试或长时间执行时，评估队列或工作流及其幂等性。
- 大响应或未知大小的内容优先透传或[流式处理](https://developers.cloudflare.com/workers/runtime-apis/streams/)。注意读取正文会消耗流，避免为记录日志而完整缓冲或复制。需要解析时按实际风险限制输入规模。

## 平台接口与验证

- 资源可通过绑定访问时优先使用绑定。检查当前环境生成的类型与实际声明是否相符。使用 Wrangler 的项目可用 [`wrangler types`](https://developers.cloudflare.com/workers/languages/typescript/) 重新生成。平台基类方法通过实例访问绑定，避免用类型断言掩盖缺失的接口或资源。
- 消息、工作流步骤、持久化存储和网络帧的序列化要求各异，按实际跨越的边界核对。升级[兼容日期](https://developers.cloudflare.com/workers/configuration/compatibility-dates/)或启用兼容标志前评估相关行为变化。
- 用最接近风险的证据验证。例如交错发送不同用户的请求检查状态串用，模拟下游失败验证成功响应是否过早，或用大响应确认流式路径。类型检查能发现接口漂移，实际绑定和生命周期问题还需覆盖对应运行时行为。标明哪些结论来自代码，哪些经过实测。

改编自 Cloudflare 的 [workers-best-practices](https://github.com/cloudflare/skills/tree/a1a43d22585ad23bc4e51dc45dd70be030315939/skills/workers-best-practices)，已按运行时风险重写，删除与当前任务无关的固定流程。保留 [Apache-2.0 许可](LICENSE)。

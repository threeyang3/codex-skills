---
name: storage-analyzer
description: 分析指定目录或磁盘的存储占用，按请求提供可回收空间估算或存储报告。进程与 RAM 分析不在此范围。
---

# 存储分析

默认只读。只问剩余空间就查文件系统容量。局部请求只统计目标及必要的下级目录，在 macOS 和 Linux 上用 `du -skx` 避免跨卷。跳过符号链接和 Windows 联接点。分析或生成报告不等于授权清理。

## 确定盘点范围

[上游工具](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/storage-analyzer)（[MIT 许可](LICENSE)）的本机适配版位于 `root="$HOME/.local/share/codex-skill-tools/storage-analyzer"`。只有整机盘点才用 `python3 "$root/scripts/scan.py" --full`。按系统参考 [macOS](references/macos.md)、[Windows](references/windows.md) 或 [Linux](references/linux.md) 盘点提示。

扫描覆盖常见目录，有体积门槛和条数上限。核对 `warnings` 和各组的 `denied`，说明跳过的卷及未读全的路径。Linux 上确认挂载点、设备或存储池的归属。分组可能嵌套，避免重复累计父子目录。注明回收量是估算值，硬链接、压缩、快照和废纸篓保留都会影响实际释放量。

## 判断能否回收

- 只把已核实可再生的具体缓存列为绿色。例如 `~/.cache/pip/http-v2`。目录进入 `dev_caches` 分组仅代表扫描过。
- `~/.cargo`、`~/.m2`、`~/.gradle`、`~/.npm` 等工具根目录可能含凭据、配置、工具链和自建包。模拟器与 CoreSimulator、安装包和镜像、项目及依赖、Git 仓库与 worktree（含 `.git` 指针文件）、用户资料和应用数据都要单独判断，不整目录标绿。给出适合该项的应用内或系统管理入口。
- 不确定的项明确说明风险，排除在可回收总量之外。用户已授权具体操作时遵守授权的对象和方式，不扩大到其父目录或其他同类项。

## 按需报告

通常直接回答。要报告时按 `scripts/build_report.py` 的字段说明准备 UTF-8 JSON，保留 `system` 的磁盘字段，未读全的路径写入 `denied`。默认用 `python3 "$root/scripts/build_report.py" analysis.json report.html` 生成静态报告。报告含本机路径，分享前按需脱敏。

仅在明确要求交互式清理时运行 `python3 "$root/scripts/server.py" analysis.json --interactive`。绿色项的 `path` 和 `top5` 中标绿的路径都须指向已核实的缓存。只把确认的绝对路径放入 `trash_paths`，绿色项限于该缓存范围，黄色项只允许逐个将 Downloads 直属文件移入废纸篓。具体范围见工具目录内的 `scripts/storage_policy.py`。遇到拒绝时说明原因，不改权限或绕过校验。只用内置浏览器访问本机回环地址，不自动打开应用。由用户在页面逐项确认，结束时关闭本次服务并核实退出。服务闲置 30 分钟会退出。

---
name: storage-analyzer
description: 分析指定目录或磁盘的存储占用，按请求提供可回收空间估算或存储报告。进程与 RAM 分析不在此范围。
---

# 存储分析

默认只读。先按问题选范围，局部请求用 `du -sk` 等只统计目标路径及必要的下级目录，避免跟随符号链接。只问剩余空间时使用文件系统容量信息即可。

可选工具位于 `root="$HOME/.local/share/codex-skill-tools/storage-analyzer"`。只有整机存储盘点才用 `python3 "$root"/scripts/scan.py --full`，其默认覆盖的是常见目录，需标明遗漏或权限不足的范围。

区分可再生缓存、需要确认的个人数据与系统或应用管理的文件。避免重复累计父子目录，说明可释放空间的估算依据。按需参考 工具目录内的 `references/macos.md` 或 `references/windows.md`。

通常直接回答。需要报告时按 `scripts/build_report.py` 的字段说明准备分析 JSON，默认运行 `python3 "$root"/scripts/build_report.py analysis.json report.html` 生成无操作权限的静态报告。不要自动打开窗口。

只有明确要求交互式清理界面时才提供 `python3 "$root"/scripts/server.py analysis.json --interactive`。逐项核实处理范围，限制在已确认的目录，避免加入有原始资料的目录、链接或目标不明的路径。使用宿主允许的内置浏览器查看回环地址，清理由用户在页面确认，结束后关闭服务。没有获得删除授权时不要代为删除任何资料。

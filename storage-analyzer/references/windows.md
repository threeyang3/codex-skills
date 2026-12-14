# Windows 盘点提示

- 用扫描结果中的系统盘和各盘符分别核算。确认当前机器上的真实位置。用 `Get-Item -Force` 查看 LinkType 和 Target，跳过联接点及符号链接。PowerShell 以 UTF-8 保存结果，工具也可读带 BOM 的 JSON。
- `%LOCALAPPDATA%`、`%APPDATA%` 和 `%TEMP%` 可能有应用数据、配置、未保存文件和运行中程序。浏览器配置可能有书签和登录态，不把父目录当作缓存。
- 核实后可列出 `%LOCALAPPDATA%\pip\Cache` 等具体缓存。`%USERPROFILE%` 下的 `.cargo`、`.npm`、`.gradle`、`.m2` 和工具安装目录分别核实。保留项目、依赖和含 `.git` 目录或指针文件的工作区。
- 下载目录里的 exe、msi 和其他安装包逐个核实是否需要保留。Program Files、WinSxS、Windows Update、休眠文件、虚拟内存和回收站由系统管理。Windows 回收站操作可能受卷和系统设置限制，不能假设一定可恢复。

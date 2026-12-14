# macOS 盘点提示

- 复查目录用 `du -skx`。DeviceFS、已挂载的磁盘镜像和其他卷按所属设备另计。APFS 共享块、快照及系统可清除空间会影响实际回收量。
- `~/Library/Caches` 下先按应用定位。确认可重建的 pip 或 uv 缓存可列为候选。不要整清 Caches。浏览器配置、`~/Library/Application Support`、`Containers` 和 `Group Containers` 可能含账号、离线内容或原始资料。按 bundle id 识别所属应用，优先用应用本身管理。
- `~/.cargo`、`~/.gradle`、`~/.m2`、`~/.npm` 可能包含配置、凭据、自建包或已装命令。先分辨具体缓存子目录。`~/Library/Developer/Xcode/DerivedData` 按项目判断构建产物。`CoreSimulator` 可能包含模拟器状态和测试资料，交由 Xcode 管理。
- 下载的 dmg、pkg 和归档文件可能是保留的离线副本，逐个核实。`/Applications` 下应用、系统目录和快照不列为缓存。
- 交互服务在本用户已有的 `~/.Trash` 内放置同卷目标，不调用访达。权限不足就停止，实际释放量以磁盘复测为准。

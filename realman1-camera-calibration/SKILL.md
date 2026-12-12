---
name: realman1-camera-calibration
description: 用 ChArUco 标定或复核 Realman1 腕部相机、固定相机与机械臂基座之间的外参。适用于离线求解、受控采样、验证和归档。
---

# 相机标定

本机设备说明与脚本位于 `~/.local/share/codex-skill-tools/realman1-camera-calibration/`。从该目录的 `LOCAL.md` 核对设备、坐标约定和归档位置。缺少资料时只处理有依据的部分，避免猜测设备参数或沿用过期配置。

- 只复核已有数据时使用 `scripts/` 下对应的离线求解器。标定固定相机前核实腕部外参与当前支架、工具坐标系和安装姿态仍匹配。
- 真机采集按 `references/realman1-collection.md` 执行。按本次运动授权核对设备、板尺寸与固定情况、控制状态、可视范围和净空。运动前通过 MoveIt 2 规划和碰撞检查，保持停止条件有效，状态不明时停止。停稳后再配对图像与实测位姿。
- 按 `references/validation-and-archive.md` 核对坐标链、变换方向和单位。用独立留出姿态检查重投影及板位姿一致性，未达标的结果明确标为候选。按本地约定保存 YAML、样本、采集条件与时间，复核索引和校验清单。

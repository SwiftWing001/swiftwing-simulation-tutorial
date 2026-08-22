# SwiftWing 仿真平台使用手册

SwiftWing 仿真平台面向固定翼无人机的决策、规划与控制算法验证。平台基于 ROS Noetic、PX4 SITL 和 Gazebo Classic，将飞行状态获取、MAVROS 通信和基础控制封装为可复用模块，使上层算法能够通过统一的 ROS 话题接入。

## 平台组成

| 模块 | 作用 |
| --- | --- |
| `uav_controller` | 固定翼、垂起固定翼和多旋翼的底层控制与状态封装 |
| `single_demo` | 圆、倾斜圆、Lissajous、多项式、螺旋上升等单机轨迹示例 |
| `multi_demo` | 领航—跟随与分布式一致性编队示例 |
| `px4_launch` | 单机和 6 机 PX4 SITL 启动文件 |
| `docker` | 固定版本环境的 Docker 构建模板 |

## 支持范围

- 单机模型：固定翼 `plane_catapult`、垂起固定翼 `standard_vtol`、多旋翼 `iris`。
- 单机轨迹：圆轨迹、倾斜圆、Lissajous 曲线、多项式轨迹、螺旋上升。
- 多机示例：6 架固定翼或垂起固定翼的领航—跟随编队、分布式一致性编队。
- 上层接口：速度向量与姿态指令两种控制输入。

本手册对应源码中使用的 `PX4 v1.15.0 + Ubuntu 20.04 + ROS Noetic + Gazebo Classic` 组合。ROS 2、ArduPilot 和传感器扩展不属于当前版本的已提供功能。

## 推荐阅读顺序

1. 按[本机环境配置](1仿真平台环境配置.md)准备 ROS、PX4、MAVROS 和 Python 依赖。
2. 按[快速开始](3仿真demo快速上手.md)完成第一次单机仿真。
3. 阅读[`single_demo`](5single_demo功能包.md)并替换为自己的上层算法。
4. 需要多机仿真时，再阅读[`multi_demo`](6multi_demo功能包.md)和[Launch 文件](7launch文件使用.md)。

!!! warning "仿真安全说明"
    仿真结果不能直接证明实机飞行安全。将算法迁移到实机前，请重新检查坐标系、单位、限幅、失控保护、通信链路和飞行场地，并先完成地面测试与低风险飞行验证。

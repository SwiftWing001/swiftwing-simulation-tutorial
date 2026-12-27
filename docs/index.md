# SwiftWing 仿真平台开发手册

平台基于 ROS Noetic、PX4 SITL 和 Gazebo Classic，支持固定翼、垂起固定翼和多旋翼仿真。首次使用时，建议先跑通固定翼圆轨迹，再切换机型或尝试多机编队。

<div class="sim-summary"><span><b>3 种机型</b>单机仿真</span><span><b>6 架飞机</b>编队示例</span><span><b>225 个</b>函数与方法</span></div>

## 环境与首次运行

1. **选择安装方式。** 在本机配置依赖时，请看[本机安装](1仿真平台环境配置.md)。使用容器时，请看 [Docker 部署](2使用Docker部署仿真环境.md)。两种方式任选其一。
2. **运行[固定翼圆轨迹示例](3仿真demo快速上手.md)。** 在第一个终端启动仿真环境，确认 MAVROS 已连接 PX4，再在第二个终端运行控制示例。
3. **切换仿真场景。** 查看 [Launch 启动文件](7launch文件使用.md)，选择单机或多机配置。启动异常时可查阅[常见问题](8相关链接.md)。

## 功能包与示例

| 功能包 | 用途 |
| --- | --- |
| [`uav_controller`](4uav_controller功能包.md) | 读取飞行状态、调用 MAVROS 服务和控制不同机型 |
| [`single_demo`](5single_demo功能包.md) | 运行圆、倾斜圆、Lissajous 曲线、多项式和螺旋轨迹示例 |
| [`multi_demo`](6multi_demo功能包.md) | 运行多机路径跟踪、领航跟随和分布式一致性编队示例 |
| [`px4_launch`](7launch文件使用.md) | 启动单机或 6 机的 PX4 SITL、Gazebo 和 MAVROS |
| [`docker`](2使用Docker部署仿真环境.md) | 使用 Ubuntu 20.04、ROS Noetic 和 PX4 容器模板 |

## 平台架构与控制器

[架构与运行链路](guide/architecture.md)　·　[坐标系、话题与服务](guide/coordinates-and-interfaces.md)

```text
上层轨迹/编队算法
    ↓ 期望速度或姿态
uav_controller
    ↓ MAVROS setpoint / service
PX4 SITL
    ↔ Gazebo Classic
```

按机型查看控制器实现：[固定翼](guide/controller-fw.md)　·　[垂起固定翼](guide/controller-vtol.md)　·　[多旋翼](guide/controller-rotor.md)

## 轨迹与编队

[导航向量场（GVF）](guide/gvf.md)　·　[分段多项式轨迹](guide/polynomial-trajectory.md)　·　[多机路径跟踪与编队](guide/multi-uav.md)

## 开发指南

[二次开发流程](guide/secondary-development.md)　·　[使用本地 Agent 开发](guide/local-agent-development.md)

## API 参考

[函数与方法总览](reference/index.md)收录 24 个 Python 文件中的 225 个函数和方法。侧栏按功能包分组。查找同名文件时，请先确认它属于哪个包。

- **控制器**　[`uav_controller/spawn_uav.py`](reference/controller-spawn-uav.md) 封装多机示例的状态读取与控制指令发布。
- **单机示例**　[`single_demo/spawn_uav.py`](reference/single-spawn-uav.md) 提供单机状态读取和控制接口。
- **多机示例**　从[领航节点](reference/leader-node.md)、[跟随节点](reference/follower-node.md)或[一致性节点](reference/consensus-node.md)查看调用关系。

## 版本与支持

本手册对应 Ubuntu 20.04 LTS、ROS Noetic、PX4 Autopilot v1.15.0、Gazebo Classic 和 Python 3。6 机编队示例适用于固定翼或垂起固定翼。

[版本与适用范围](guide/version-notes.md)　·　[常见问题与相关链接](8相关链接.md)

ROS 2、ArduPilot、混合机型编队和新增传感器不属于当前源码已经提供的功能，详见[当前版本说明与边界](guide/version-notes.md)。

!!! warning "仿真安全说明"
    仿真结果不能直接证明实机飞行安全。迁移前请重新验证坐标系、单位、限幅、估计器、通信链路、失控保护和人工接管流程，并先完成地面测试与低风险飞行验证。

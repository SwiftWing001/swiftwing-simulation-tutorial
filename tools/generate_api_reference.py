#!/usr/bin/env python3
"""Generate source-aligned API reference pages for the SwiftWing simulation Wiki."""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = REPO_ROOT.parent / "_参考源码" / "swiftwing-simulation"
OUTPUT_ROOT = REPO_ROOT / "docs" / "reference"


SOURCE_PAGES = {
    "uav_controller/scripts/uav_model_lib/FW_class.py": (
        "fw-class",
        "FW_class.py",
        "固定翼状态、MAVROS 通信、模式切换、姿态/推力控制以及速度向量转换。",
    ),
    "uav_controller/scripts/uav_model_lib/VTOL_class.py": (
        "vtol-class",
        "VTOL_class.py",
        "垂起固定翼的多旋翼/固定翼状态管理、转换服务和两阶段控制。",
    ),
    "uav_controller/scripts/uav_model_lib/Rotor_class.py": (
        "rotor-class",
        "Rotor_class.py",
        "多旋翼状态订阅、自动起飞以及位置、速度、加速度设定值发布。",
    ),
    "uav_controller/scripts/uav_model_lib/spawn_uav.py": (
        "controller-spawn-uav",
        "uav_controller/spawn_uav.py",
        "供多机示例读取状态、向统一控制话题发布指令的轻量封装。",
    ),
    "uav_controller/scripts/uav_model_lib/myPID.py": (
        "pid",
        "myPID.py",
        "带 P/I/D 分项限幅、总输出限幅和状态边界保护的离散 PID。",
    ),
    "uav_controller/scripts/uav_model_lib/useful_function.py": (
        "utilities",
        "useful_function.py",
        "姿态、经纬度相对坐标和速度—纵向控制量转换工具。",
    ),
    "uav_controller/scripts/vector_vtol.py": (
        "vector-vtol-node",
        "vector_vtol.py",
        "垂起固定翼控制节点的控制指令回调。其主循环在模块顶层实现。",
    ),
    "uav_controller/scripts/get_local_pose.py": (
        "ground-truth-node",
        "get_local_pose.py",
        "把 Gazebo ModelStates 中的真值状态转发为单机或多机视觉位姿/速度话题。",
    ),
    "single_demo/scripts/uav_lib/spawn_uav.py": (
        "single-spawn-uav",
        "single_demo/spawn_uav.py",
        "单机算法读取 MAVROS 与 Gazebo 状态、发送速度/姿态命令的主要开发接口。",
    ),
    "single_demo/scripts/gvf_lib/gvf_circle.py": (
        "gvf-circle",
        "gvf_circle.py",
        "二维圆轨迹隐式函数、梯度、切向量与归一化导航向量场。",
    ),
    "single_demo/scripts/gvf_lib/gvf_inclined_circle.py": (
        "gvf-inclined-circle",
        "gvf_inclined_circle.py",
        "圆柱面与倾斜平面交线的三维导航向量场。",
    ),
    "single_demo/scripts/gvf_lib/gvf_lissajous.py": (
        "gvf-lissajous",
        "gvf_lissajous.py",
        "带辅助路径参数的三维 Lissajous 参数曲线导航向量场。",
    ),
    "single_demo/scripts/gvf_lib/gvf_poly.py": (
        "gvf-poly",
        "gvf_poly.py",
        "多项式参数轨迹的高维 GVF、混合收敛矩阵与圆轨迹兼容实现。",
    ),
    "single_demo/scripts/gvf_lib/Polynomial.py": (
        "polynomial",
        "Polynomial.py",
        "分段三次多项式的系数、位置以及一至三阶导数计算。",
    ),
    "single_demo/scripts/gvf_lib/PolynomialTraj.py": (
        "polynomial-traj",
        "PolynomialTraj.py",
        "多维三次多项式轨迹、误差导数、曲率/挠率与路径参数管理。",
    ),
    "single_demo/scripts/plottrajectory3d.py": (
        "trajectory-plotter",
        "plottrajectory3d.py",
        "订阅无人机位姿并生成多种参考轨迹的三维绘图工具。",
    ),
    "multi_demo/scripts/swarm_lf/DesirePath.py": (
        "desire-path",
        "DesirePath.py",
        "二维折线路径投影、提前点和期望速度计算。",
    ),
    "multi_demo/scripts/swarm_lf/PathFollow.py": (
        "path-follow",
        "PathFollow.py",
        "基于双积分质点模型和连续时间 LQR 的领航路径跟踪器。",
    ),
    "multi_demo/scripts/swarm_lf/Follower.py": (
        "follower",
        "Follower.py",
        "把机体系编队偏移映射到航迹坐标系，并用 LQR 跟踪领航者。",
    ),
    "multi_demo/scripts/swarm_lf/ConsensusFollow.py": (
        "consensus-follow",
        "ConsensusFollow.py",
        "融合路径收敛项、图拉普拉斯一致性项和 LQR 的分布式编队控制器。",
    ),
    "multi_demo/scripts/swarm_lf/FormationFun.py": (
        "formation-functions",
        "FormationFun.py",
        "圆形与紧凑矩形编队偏移生成函数。",
    ),
    "multi_demo/scripts/leader_uav.py": (
        "leader-node",
        "leader_uav.py",
        "领航者 ROS 集成：更新状态、计算姿态并广播领航状态。",
    ),
    "multi_demo/scripts/follower_uav.py": (
        "follower-node",
        "follower_uav.py",
        "跟随者 ROS 集成：订阅领航信息并计算编队控制量。",
    ),
    "multi_demo/scripts/consensus_uav.py": (
        "consensus-node",
        "consensus_uav.py",
        "一致性编队 ROS 集成：按图拓扑交换参考点并计算控制量。",
    ),
}


EXACT_NOTES = {
    "CircleCommunicationMGenerate": "生成环形双邻居通信拓扑对应的图拉普拉斯矩阵。",
    "Eular2Quater": "把滚转、俯仰、偏航欧拉角转换为四元数，返回顺序为 x、y、z、w。",
    "Orien2Eular": "把 x、y、z、w 四元数转换为滚转、俯仰、偏航角。",
    "GPS2Relative": "以给定经纬度为原点，用局部球面近似换算水平相对坐标。",
    "Relative2GPS": "把局部水平位移换算回经纬度增量。",
    "Velocity2Force": "用源码内经验有理函数把速度映射为纵向控制量，并执行上下限处理。",
    "Vec2Ori": "把期望速度向量转换为爬升率、偏航角、滚转角和轴向加速度需求。",
    "tecsControl": "根据速度、高度变化率和加速度构造能量/能量分配误差，输出纵向控制量与俯仰角。",
    "MotionControl": "按控制类型组装 MAVROS 设定值消息，并发布到 PX4。",
    "FlyModeTrans": "调用 MAVROS VTOL 转换服务，在多旋翼态和固定翼态之间请求切换。",
    "FlyStateCB": "把 MAVROS ExtendedState 的 VTOL 状态码映射为内部飞行阶段字符串。",
    "control_send": "把上层数组封装成速度 Vector3 或姿态 Float64MultiArray，并发布到统一控制话题。",
    "gazebo_model_state_callback": "从 Gazebo 模型数组中按机型/编号提取位姿和速度，写入待发布缓存。",
    "RiccatiEqSolve": "求解连续代数 Riccati 方程，返回用于构造 LQR 增益的矩阵 P。",
    "PointLineDistance": "计算点到有限线段的最近距离和最近点。",
    "NearestP": "遍历路径线段寻找最近投影点，并在转角附近计算提前点和期望速度。",
    "NearestWayIndex": "返回当前位置最接近的路径段编号。",
    "GetDesireStatus": "根据当前位置返回路径上的期望位置与期望速度。",
    "DesireStatusCal": "根据参考路径或领航者状态与编队偏移计算期望位置和速度。",
    "Acal": "根据当前状态与期望状态计算二维加速度控制量，并执行加速度/速度边界处理。",
    "AngleCal": "把二维加速度分解为切向与法向分量，计算轴向加速度和带符号滚转角。",
    "CircleForm": "按给定成员数和相邻弧长生成圆形编队二维偏移。",
    "RectangleCompact": "按成员数和间距生成紧凑矩形网格偏移。",
    "GetGuideV": "叠加曲线切向项与曲面误差收敛项，并归一化得到三维导航方向。",
    "GetGuidVec": "在扩展状态空间中叠加参数曲线的传输项与误差收敛项，输出导航向量。",
    "GetConvergeVec": "根据误差梯度（可结合 Hessian 调整）计算指向目标流形的收敛向量。",
    "GetTransVec": "根据约束函数雅可比的楔积/叉积计算沿目标流形的传输向量。",
    "GetVec": "组合传输项与收敛项并归一化，输出含路径参数速度的 GVF 向量。",
    "GetPhi": "计算当前位置相对隐式曲面或参数轨迹的约束误差。",
    "GetJacobin": "计算隐式曲面约束对空间位置的雅可比向量。",
    "GetPhiJacobian": "更新缓存并返回轨迹约束函数的雅可比矩阵。",
    "GetEJacobian": "更新缓存并返回标量误差能量的梯度。",
    "GetEHessian": "更新缓存并返回标量误差能量的 Hessian 近似。",
    "AdjustFun": "根据最小特征值计算使矩阵保持正定裕量所需的对角修正量。",
    "HesLenCal": "按选择的方法计算 Hessian 修正后的目标谱长度。",
    "AutoVel": "根据相邻路径段方向自动生成各关键点的三次多项式边界速度。",
    "AutoTlist": "按路径段长度和内部参考速度分配每段的路径参数区间。",
    "AdjustT": "对闭合路径循环路径参数，对开放路径执行端点钳位。",
    "FindIndex": "查找路径参数所在的分段多项式区间。",
    "PhiCal": "计算实际位置与参数轨迹期望位置之间的逐维误差。",
    "PhiJacobianCal": "构造位置—路径参数扩展空间中的轨迹误差雅可比。",
    "EJacobianCal": "计算二次误差能量对位置和路径参数的梯度。",
    "EHessianCal": "计算误差能量 Hessian 的源码近似形式。",
    "TangentCal": "计算并归一化参数轨迹的一阶导数，得到单位切向量。",
    "TangentVCal": "返回参数轨迹未归一化的一阶导数。",
    "GetDesireP": "按路径参数分别求各维分段多项式位置。",
    "GetSampleTraj": "等间隔采样路径参数，返回参考轨迹点与对应参数。",
    "CurveCal": "基于分段多项式系数计算三维曲率、挠率及副法向量。",
    "CurveCal2": "用一至三阶导数计算挠率的另一种实现。",
    "ThetaCal": "对挠率沿路径参数积分，更新移动标架旋转角。",
    "MCal": "构造从端点位置/速度约束到三次多项式系数的映射矩阵。",
    "ACal": "根据每段端点条件与映射矩阵计算多项式系数。",
    "TCal": "生成当前分段的多项式基向量。",
    "dTCal": "生成多项式基向量的一阶导数。",
    "ddTCal": "生成多项式基向量的二阶导数。",
    "GetPos": "计算当前路径参数对应的分段多项式位置。",
    "GetD": "计算当前路径参数对应的一阶导数。",
    "GetDD": "计算当前路径参数对应的二阶导数。",
    "Get3D": "计算当前路径参数对应的三阶导数。",
    "GetMandPara": "返回当前分段的系数映射矩阵和端点位置/速度参数。",
    "get_omega": "计算圆轨迹的切向项减去径向误差收敛项，并归一化。",
    "get_tau": "把单位径向梯度旋转 90°，得到顺时针或逆时针切向量。",
    "get_grad": "计算圆心到当前位置方向的单位梯度；圆心处返回零向量。",
    "update_phi": "更新当前位置到目标圆的有符号径向距离。",
    "update_error": "更新并保存圆轨迹误差。",
    "calculate": "计算离散 PID 输出，包含分项限幅、积分抗饱和和总输出限幅。",
}


@dataclass
class FunctionInfo:
    qualname: str
    signature: str
    line: int
    calls: list[str]
    writes: list[str]
    docstring: str


def node_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = node_name(node.value)
        return f"{prefix}.{node.attr}" if prefix else node.attr
    return ""


def signature_for(node: ast.FunctionDef) -> str:
    args = ast.unparse(node.args)
    return f"{node.name}({args})"


def collect_functions(tree: ast.Module) -> list[FunctionInfo]:
    result: list[FunctionInfo] = []

    def visit(body: list[ast.stmt], parents: list[str]) -> None:
        for node in body:
            if isinstance(node, ast.ClassDef):
                visit(node.body, parents + [node.name])
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                calls: set[str] = set()
                writes: set[str] = set()
                for child in ast.walk(node):
                    if isinstance(child, ast.Call):
                        name = node_name(child.func)
                        if name:
                            calls.add(name)
                    if isinstance(child, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                        targets = child.targets if isinstance(child, ast.Assign) else [child.target]
                        for target in targets:
                            for item in ast.walk(target):
                                if (
                                    isinstance(item, ast.Attribute)
                                    and isinstance(item.value, ast.Name)
                                    and item.value.id == "self"
                                ):
                                    writes.add(item.attr)
                result.append(
                    FunctionInfo(
                        qualname=".".join(parents + [node.name]),
                        signature=signature_for(node),
                        line=node.lineno,
                        calls=sorted(calls),
                        writes=sorted(writes),
                        docstring=(ast.get_docstring(node) or "").strip(),
                    )
                )
                visit(node.body, parents + [node.name])

    visit(tree.body, [])
    return sorted(result, key=lambda item: item.line)


def classify(name: str) -> str:
    lower = name.lower()
    if name == "__init__":
        return "初始化"
    if name == "__del__":
        return "资源清理"
    if lower.endswith("cb") or "callback" in lower:
        return "ROS 回调"
    if name in {"SingleTest", "LineTest"}:
        return "离线测试入口"
    if name in {"DesireVelCB", "DesireAttCB", "gazebo_model_state_callback"}:
        return "ROS 回调"
    if name.startswith(("Get", "get_", "Nearest", "Point")):
        return "算法查询/计算"
    if name.startswith(("Set", "set_", "Mode", "Arming", "arming", "takeoff", "Manual", "Land")):
        return "飞行状态控制"
    if name in {"MotionControl", "control_send", "FlyModeTrans"}:
        return "控制接口"
    return "内部计算/辅助"


def description(info: FunctionInfo) -> str:
    short_name = info.qualname.split(".")[-1]
    if short_name in EXACT_NOTES:
        return EXACT_NOTES[short_name]
    if short_name == "__init__":
        owner = info.qualname.rsplit(".", 1)[0]
        return f"初始化 `{owner}` 的参数、状态缓存以及所需的通信或算法对象。"
    if short_name == "__del__":
        return "注销订阅并关闭服务代理，释放该对象持有的 ROS 资源。"
    if short_name.startswith(("local_pose", "LocalPose")):
        return "读取位姿消息并更新位置与四元数姿态缓存。"
    if short_name.startswith(("global_pose",)):
        return "读取 NavSatFix 消息并更新经纬度和高度缓存。"
    if "vel" in short_name.lower() and short_name.lower().endswith("cb"):
        return "读取速度消息并更新对应坐标系下的速度缓存。"
    if "acc" in short_name.lower() and short_name.lower().endswith("cb"):
        return "读取 IMU 加速度并根据姿态转换到全局坐标系，同时扣除重力项。"
    if "state" in short_name.lower() and short_name.lower().endswith("cb"):
        return "读取 MAVROS 状态消息并更新解锁或飞行模式状态。"
    if short_name == "mavros_subscriber":
        return "创建该对象所需的 MAVROS、真值和控制话题订阅者。"
    if short_name == "mavros_publisher":
        return "创建 MAVROS 设定值或统一控制话题发布者。"
    if short_name == "mavros_client":
        return "等待并创建解锁、模式、起飞或 VTOL 转换服务代理。"
    if short_name == "StatusUpdate":
        return "更新控制器内部状态；离线基类还会按双积分模型推进状态。"
    if short_name == "OriCal":
        return "调用加速度控制器并转换为偏航、滚转和轴向加速度指令。"
    if short_name == "PitchCal":
        return "根据期望高度变化率与水平速度计算俯仰角。"
    if short_name.startswith("Get"):
        return "计算并返回名称所指的轨迹、误差或几何量。具体定义见本页所属模块说明。"
    if short_name.startswith("update") or short_name == "Update":
        return "更新输入对应的内部缓存，避免后续计算重复执行。"
    if info.docstring:
        return " ".join(info.docstring.split())
    return "源码内部辅助函数；结合签名、状态写入和主要调用可定位其在调用链中的职责。"


def render_page(source_rel: str, title: str, overview: str, functions: list[FunctionInfo]) -> str:
    lines = [
        f"# `{title}` API 参考",
        "",
        overview,
        "",
        f"- 源码路径：`{source_rel}`",
        f"- 本页函数/方法数：**{len(functions)}**",
        "- 行号对应本文档生成时采用的源码版本；源码调整后应重新生成本页。",
        "",
        "!!! note \"阅读方式\"",
        "    本页用于快速检索签名与调用关系。核心控制和算法推导请先阅读“开发指南”中的对应章节。",
        "",
    ]
    for info in functions:
        role = classify(info.qualname.split(".")[-1])
        lines.extend(
            [
                f"## `{info.qualname}`",
                "",
                f"```python\n{info.signature}\n```",
                "",
                f"- **源码位置**：第 {info.line} 行",
                f"- **类别**：{role}",
                f"- **作用**：{description(info)}",
                f"- **主要调用**：{', '.join(f'`{x}`' for x in info.calls[:10]) if info.calls else '无显式函数调用'}",
                f"- **写入状态**：{', '.join(f'`self.{x}`' for x in info.writes) if info.writes else '不直接写入对象属性'}",
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def render_index(rows: list[tuple[str, str, int, str]]) -> str:
    total = sum(row[2] for row in rows)
    lines = [
        "# API 参考总览",
        "",
        "本节按源码文件列出当前 Python 实现中的全部有效函数和方法，包括公共接口、ROS 回调、控制核心、内部辅助函数与离线测试入口。三引号字符串中停用的旧代码不计入有效 API。",
        "",
        f"当前共收录 **{total}** 个有效函数/方法，分布在 **{len(rows)}** 个源码文件中。",
        "",
        "| 模块 | 函数/方法数 | 内容 |",
        "| --- | ---: | --- |",
    ]
    for slug, title, count, overview in rows:
        lines.append(f"| [`{title}`]({slug}.md) | {count} | {overview} |")
    lines.extend(
        [
            "",
            "## 接口稳定性",
            "",
            "当前源码没有单独声明稳定的公共 Python API。开发时建议把 `single_demo/scripts/uav_lib/spawn_uav.py` 中的状态属性与 `control_send()` 视为上层主要入口；控制器类和算法库中的其他方法应按源码版本管理。",
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    if not SOURCE_ROOT.exists():
        raise SystemExit(f"Source repository not found: {SOURCE_ROOT}")
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    rows: list[tuple[str, str, int, str]] = []
    for source_rel, (slug, title, overview) in SOURCE_PAGES.items():
        source_path = SOURCE_ROOT / Path(source_rel)
        tree = ast.parse(source_path.read_text(encoding="utf-8"), filename=str(source_path))
        functions = collect_functions(tree)
        (OUTPUT_ROOT / f"{slug}.md").write_text(
            render_page(source_rel, title, overview, functions), encoding="utf-8", newline="\n"
        )
        rows.append((slug, title, len(functions), overview))
    (OUTPUT_ROOT / "index.md").write_text(render_index(rows), encoding="utf-8", newline="\n")
    print(f"Generated {len(rows)} pages with {sum(row[2] for row in rows)} functions/methods")


if __name__ == "__main__":
    main()

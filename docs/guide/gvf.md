# 导航向量场（GVF）算法

GVF（Guidance Vector Field）把“沿路径前进”和“向路径收敛”合成为一个连续向量场。单机示例将单位导航向量乘以巡航速度，再通过 `/control_signal/vector` 发送给机型控制器。

## 通用结构

对于由隐式函数 `φ(p)=0` 描述的路径，源码中的向量场可以概括为：

```text
guide = tangent - K · error · gradient
```

- `tangent`：沿目标路径的传输项；
- `error · gradient`：垂直于目标路径的收敛项；
- `K`：收敛增益；
- 最后通常按空间速度部分归一化。

增益越大，远离路径时收敛越强，但指令方向变化也可能更激烈。调参应同时观察横向误差、滚转角、速度变化和数值稳定性。

## 二维圆轨迹

目标圆心为 `c`，半径为 `r`。`gvf_circle.circle` 使用有符号径向误差：

```text
φ(p) = ||p-c|| - r
grad φ = (p-c) / ||p-c||
tau = R90 · grad φ
omega = tau - k φ grad φ
```

`get_tau()` 通过 90° 旋转矩阵选择顺时针或逆时针方向；`get_omega()` 将切向项与收敛项相加并归一化。圆心处梯度没有定义，源码返回零向量作为保护。

`circle_track.py` 的默认参数为：

| 参数 | 默认值 |
| --- | ---: |
| 半径 | 100 m |
| 收敛增益 `k` | 0.03 |
| 巡航速度 | 15 m/s |
| 目标高度 | 50 m |

高度方向没有使用圆 GVF，而是直接令 `v_z = 50 - z`。

## 倾斜圆：两个隐式曲面的交线

`gvf_inclined_circle.py` 用圆柱面与倾斜平面的交线描述三维倾斜圆。

圆柱约束：

```text
φ1(p) = ||p_circle - c_circle|| - r
```

倾斜平面约束：

```text
φ2(p) = n · p + d
d = -n · point
```

两个曲面的梯度分别为 `J1`、`J2`。交线切向量由叉积得到：

```text
v_t = J1 × J2
v_n = -k1 φ1 J1 - k2 φ2 J2
v_g = normalize(v_t + v_n)
```

`inclinecircle_track.py` 以 `normal_vector=[1,0,10]`、平面过点 `[0,0,150]`、圆柱半径 100 m 构造默认轨迹。

## Lissajous 参数曲线

三维 Lissajous 轨迹通过辅助路径参数 `w` 表示：

```text
p_i(w) = amplitude_i · cos(phase_i w + offset_i) + add_i
φ_i(p,w) = p_i - p_i(w)
```

算法在扩展空间 `[x,y,z,w]` 中构造误差雅可比。`GetGuidVec()` 使用：

```text
converge = -φᵀ K Dφ
transport = -[Dφ 的 w 列, -1]
guide = converge + transport
```

空间分量按模长归一化，最后一个分量决定路径参数 `w` 的推进速度。`lissajous_track.py` 中的更新方式为：

```text
w += cruise_speed · guide_w · dt
velocity_sp = cruise_speed · guide_xyz
```

这种扩展状态方法能处理同一空间位置可能对应多个路径参数的曲线。

## 多项式参数轨迹 GVF

多项式轨迹同样把路径参数 `t` 加入状态。目标流形由：

```text
φ_i(p,t) = p_i - f_i(t)
```

定义。`gvf_poly.GVF` 分别计算：

1. `GetTransVec()`：对误差雅可比做广义叉积（楔积），得到沿轨迹方向的传输向量；
2. `GetConvergeVec()`：用误差能量梯度和可选 Hessian 修正产生收敛向量；
3. 将收敛向量在传输方向上的投影去除；
4. 按 `ori` 选择正/反方向，组合并归一化；
5. 返回 `[vx,vy,vz,dt]` 方向。

核心组合为：

```text
converge_perp = converge - projection(converge, transport)
vec = (-1)^ori transport - converge_perp
```

当 `mc_flag=1` 时，源码根据 Hessian 最小特征值增加对角修正，使矩阵保持最小正定裕量，再用于收敛方向计算。

## 螺旋上升

`spiraling_up.py` 复用二维圆 GVF，水平速度沿圆向量场，垂向速度固定为 2 m/s。它不是单独的三维隐式曲线算法，而是“二维闭环 + 恒定爬升率”的组合示例。

## 数值条件

- 任何归一化前都需要检查向量模长；部分实现已保护，部分实现没有。
- 曲面交线处若两个梯度平行，叉积为零，导航方向无法确定。
- Lissajous 与多项式 GVF 的路径参数推进速度可能改变符号，应记录 `w/t` 随时间的变化。
- 增大 `k` 前，应确认机型允许的最大滚转角和横向加速度。
- 修改轨迹尺度后应重新调节 `k`；同一数值不保证在 10 m 和 1000 m 路径上具有相同效果。

完整函数参考：[`gvf_circle.py`](../reference/gvf-circle.md)、[`gvf_inclined_circle.py`](../reference/gvf-inclined-circle.md)、[`gvf_lissajous.py`](../reference/gvf-lissajous.md)、[`gvf_poly.py`](../reference/gvf-poly.md)。

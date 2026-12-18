# PHASE 03 · 空间美术与证据回放评审稿

## 场景提案

先在现有 V0.3 的一处家庭空间做完整寻物流程。入口承接原来的操作方式：用户输入「找杯子」，机器人从餐桌的旧记录开始，绕到客厅从第二个角度看向书架。暖色木材和浅色磨砂墙面区分住宅与界面，釉面杯与相似容器在侧光下保持轮廓可辨。餐桌边缘、门框和书架层板负责提供空间参照。失败时画面停留在刚看过的位置，解释「书架有类似容器，换个角度仍不足以确认」或「当前位置被挡住，需要补充线索」。

## 现有工程的接入建议

| 视角 | 需要保留和核对的内容 |
|---|---|
| 产品入口 | 保留已有入口。在提交寻物目标后展示上次观察、目前进度和撤销入口。 |
| 住宅俯视 | 清楚展示房间、沿途路线、观测点和不可达区。适合复盘位置变化。 |
| T1 第一视角 | 保留现有 T1 关节和相机。用遮挡前后画面对比证据，画面显示来源和时间。 |
| 证据回放 | 逐步显示路径与每次观测，先显示原始证据，再显示推断与需确认原因。 |

四种视角和视觉方案需结合现有 V0.3 实际界面与 ElianGoh 确认。已核对仓库的 `master`（`db4aced`）与可见分支。基线仅包含开源调研和验证脚本，V0.3、T1 场景应用和既有 Evidence Engine 的源代码仍待定位。

## 本次实现和证据

新增独立实验回放页 [experiments/replay.html](experiments/replay.html)，从固定种子的原始数据导出样例。俯视栅格、步进操作、策略结果和失败解释均使用实际模拟事件。配色用于辅助阅读，不代表最终室内美术定稿。栅格、标识和界面均由本仓库自行绘制，无外部素材。未分发 T1 模型文件，权利记录见 [OPEN_SOURCE_RESEARCH.md](OPEN_SOURCE_RESEARCH.md)。

- Windows Edge 断网下验证 99 个栅格、前进与回退、切换样例时复位、误报和缺失结果，浏览器无页面脚本错误。
- 390 px 窄屏宽度检查通过，无横向溢出。
- [Edge 实际渲染截图](experiments/replay-edge.png) 为主动二次确认找到杯子的场景。当前截图覆盖的是实验回放，V0.3 三维住宅和 T1 表现待接入后拍摄。

---

## 写实英短银渐层猫（NS11）资产与家庭场景验证（Phase 1）

针对 Issue #1 评审要求，新增写实英短银渐层猫（NS11）独立 GLB 资产与家庭三维验证场景，保持与既有 `experiments/replay.html` 完全解耦（仅在回放页顶部增加跳转链接，不改动原有回放逻辑）。

### 1. 美术与骨骼规格

- **资产路径**：[`assets/cat/ns11_silver_cat.glb`](assets/cat/ns11_silver_cat.glb)（构建脚本：[`assets/cat/build_ns11_cat.py`](assets/cat/build_ns11_cat.py)）
- **写实外观特征**：参照三视图与真实英短 NS11 比例，采用真实米制尺度（站立总高 `0.34 m`，四爪底面严格落于 `Y = 0`）。基础贴图为程序化生成的 2K Albedo + 1K 毛流法线 + 1K ORM + 512px 深橄榄翡翠绿虹膜（大瞳孔居中、上眼睑柔和投影、自然窗光高光点与紧贴眼眶的极细深炭黑内眼线）；在 WebGL 端进一步为蒙皮猫体叠加 **16 层实时 3D 锥形壳层毛绒（Skinned Shell Fur）**，底层纯白短绒、外层背脊/尾尖呈现真实 NS11 烟灰毛尖渐变与绒毛逆光散射，并按左右眼球精确 3D 坐标避让眼眶与粉鼻头，彻底消除「贴纸感」。
- **卧室场景环境**：[`experiments/home-cat.html`](experiments/home-cat.html) 搭建写实暖光卧室（橡木平台床、亚麻被褥/枕头/搭毯、床头柜与暖光台灯/陶瓷杯/书本、带透光白纱帘的日照窗、斗柜绿植、圆形猫窝与床边地毯），所有材质与织物纹理均离线生成。
- **四足猫科趾行骨骼（40 根，Rigify Cat Meta-Rig 风格）**：
  - 核心脊柱与颈部（8 根）：`Root → Pelvis → Spine1（腰椎）→ Spine2（中背）→ Chest → Neck1 → Neck2 → Head`
  - 头部与五官（9 根）：`Jaw`、双段耳 `EarBase/EarTip L/R`、与眼球球心精确对齐的 `EyeL/R` & `EyelidL/R`
  - 前肢趾行链（10 根）：`ScapulaL/R → UpperArmL/R → ForearmL/R → WristL/R → PawL/R`
  - 后肢趾行 Z 形链（8 根）：`ThighL/R → ShinL/R → HockL/R（跗关节）→ HindPawL/R`
  - 柔性尾巴（5 根）：`Tail1 → Tail2 → Tail3 → Tail4 → Tail5`
  - 蒙皮权重采用解剖区域隔离 + 2 轮拓扑拉普拉斯平滑（每顶点 ≤ 4 影响骨骼，符合 WebGL/glTF 规范），消除关节折痕；[`experiments/home-cat.html`](experiments/home-cat.html) 内置「骨架透视」与「3D 毛绒」实时切换开关。
- **烘焙动画（6 段，24 fps）**：
  1. `Idle_Breathe`（站立呼吸 + 自然眨眼，4.0 s 循环）
  2. `Blink`（独立眨眼，0.67 s）
  3. `LookAround`（转头与眼球联动观察，3.67 s 循环）
  4. `TailWag`（尾巴多段延迟轻摆，2.83 s 循环）
  5. `Walk`（四拍猫科侧序步态 `HindL → FrontL → HindR → FrontR`，1.25 s 循环）
  6. `Sit`（平滑坐下、后腿收拢、尾巴自然卷曲且前爪贴地，1.67 s 单次保持）

### 2. 资产来源与协议

| 组件 | 来源 | 许可证 | 说明 |
|---|---|---|---|
| 基础站立网格 | Mint British Shorthair Cat（`british-shorthair-source.glb`，SHA-256: `0ed575b4dd1f3396cc04a83d82b4a1ab3e73f7c912f4653dd91a8a396c5a5db2`） | CC0 1.0 Public Domain | 焊接 UV 接缝并缩放修正为真实米制英短比例 |
| 2K NS11 PBR 贴图、翡翠眼/眼睑/胡须、29 骨骼绑定、6 段烘焙动画 | [`assets/cat/build_ns11_cat.py`](assets/cat/build_ns11_cat.py) 在 Blender 5.3 内程序化生成 | 仓库自有（无第三方限制） | 可完全离线复现构建 |
| 家庭验证场景 | [`experiments/home-cat.html`](experiments/home-cat.html)（基于 `research/package.json` 中的 `three@0.187.0`） | 仓库自有 / Three.js MIT | 地板木纹与接触阴影为 Canvas 离线生成，无外部 CDN |

### 3. 开源工具与参考评估

结合 Issue #1 提供的 4 项参考资源，Phase 1 选型结论如下：

1. **Vuena CC0 写实动物资产**：可作为后续替换/对照网格源；本阶段选用既有 CC0 英短底模并在 Blender 中重塑圆脸比例与 2K NS11 无虎斑贴图，确保离线可复现且外观贴合三视图。
2. **Blender Rigify Cat Meta-Rig**：适合人工关键帧与复杂 IK 约束；因本阶段需在自动化脚本中快速产出轻量化 WebGL 骨骼（< 32 根以兼顾蒙皮性能），采用自定义 29 根四足骨骼（含肩胛、四肢、耳、眼、眼睑、三段尾），后续 Phase 2 可直接升级接入 Rigify IK 控制器并烘焙回同类简化导出骨骼。
3. **Mesh2Motion**：其四足自动绑骨与步态库可作为后续动作扩充参考；本阶段通过 Blender 脚本直接编写四拍侧序步态与坐姿，避免了外部格式重定向造成的脚掌穿地问题。
4. **CatForelimbNeuromechanics**：为前肢肩胛—上臂—前臂—掌部的相位与抬爪节奏提供了解剖学参照，已体现在 `Walk` 动画的四拍相位差与前臂折叠曲线中。

### 4. 真实浏览器实测结果与截图

测试环境：Chrome（Playwright 驱动，ANGLE Direct3D11，`Intel(R) Iris(R) Xe Graphics` 核显），视口 `1280×720`，本地 HTTP 静态服务加载 [`experiments/home-cat.html`](experiments/home-cat.html)（原始 JSON 报告见 [`experiments/cat-qa/qa-metrics.json`](experiments/cat-qa/qa-metrics.json)）。

| 指标 | 实测值 |
|---|---|
| 实时帧率（FPS） | **84 FPS**（写实卧室 + 40 骨骼 + 16 层 3D 壳层毛绒，1280×720 核显实测） |
| 平均帧耗时 / P95 | **11.9 ms / 26.6 ms** |
| 场景猫咪基础三角面 | **24,148 tris**（另叠加 16 层同骨架 Shell Fur 渲染） |
| 骨骼数量 | **40**（猫科趾行四足完整骨架） |
| GLB 体积 | **3.50 MB**（3,670,524 bytes） |
| 页面脚本错误 | **0**（`home-cat.html` 控制台与页面零报错；`replay.html` 回归 99 格正常） |

实机截图证据：
- [家庭全景与实时 HUD（站立呼吸）](experiments/cat-qa/home-standing.jpg)
- [面部与翡翠绿眼特写](experiments/cat-qa/home-closeup.jpg)
- [侧面四足行走步态（Walk）](experiments/cat-qa/home-walk.jpg)
- [坐姿与前爪接地（Sit）](experiments/cat-qa/home-sit.jpg)
- [背部与尾尖 NS11 烟灰毛尖渐变](experiments/cat-qa/home-back.jpg)
- [低角度四爪贴地验证](experiments/cat-qa/home-paws.jpg)
- [40 根猫科趾行骨架透视（Walk 步态联动）](experiments/cat-qa/home-skeleton.jpg)

### 5. 当前局限与后续建议

- **动作细腻度**：当前 6 段动画为程序化烘焙，尚未接入 Rigify 全身 IK 脚掌锁定或真实动捕重定向；`Walk` 为原地循环，尚未绑定客厅导航网格（NavMesh）与自主避障巡游。
- **毛发表现**：已通过 18 层解析锥形壳层毛绒（Skinned Shell Fur）在 WebGL 核显下实现真实短绒立体质感与柔和剪影；若后续需要超特写长毛物理摆动，可在高配端进一步接入风场/惯性动态毛尖偏移。
- **工程接入**：`experiments/home-cat.html` 为独立验证页；待 V0.3 完整三维住宅与 T1 机器人主场景合入本仓库后，可直接复用 `assets/cat/ns11_silver_cat.glb` 与动画状态机挂接到主场景。

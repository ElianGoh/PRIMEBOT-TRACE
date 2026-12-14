# PRIMEBOT 开源调研与可行性验证

2026-12-14 · Phase 01 · Windows 本地实验

**建议保留 TRACE 作为对照实验。** 两款模型都可以直接进 Three.js。更值得先验证的是机器人移动后能否得到新证据，尤其是物体被遮挡或被人挪走时。当前仅证明了几何、关节和栅格寻路链路。选题和交互机制待共同决定。

## 官方资源与版本

[启元下载中心](https://dev.primebot.com/download) 列出 Q1 SDK 1.1.8.0、T1 SDK 1.1.10.0 和两套 1.0.0 描述包。对照 AtomGit 的 [Q1](https://gitcode.com/QyroTech/q1-sdk/tree/main) 与 [T1](https://gitcode.com/QyroTech/t1-sdk/tree/main) README。下表为实测使用的 GitHub 快照，未验证镜像逐字节一致。

|仓库与提交前缀|阅读与使用建议|许可证据|
|---|---|---|
|[Q1 URDF](https://github.com/PrimebotTech/primebot-q1-urdf/tree/88853553312577e071c3905a8a65ae22b2c3e8ee) 88853553|urdf/q1_v3.urdf 通过相对路径引用 meshes，另有无碰撞和带点版本。默认 xml/q1_v3.xml 可做姿态预览|package.xml 标 BSD|
|[T1 URDF](https://github.com/PrimebotTech/primebot-t1-urdf/tree/fcf05c563dc6fad857f4c6f15acc1864de0214fc) fcf05c56|xml/scene_plane.xml 包含 T1-V2.xml。下载页称 V3.0，仓库文件名 V2，不能据此确定硬件代际。保留原关节大小写|package.xml 标 BSD|
|[Q1 SDK](https://github.com/PrimebotTech/primebot-q1-sdk/tree/bd4899a5851ec0614db4daca36850bc8d792313e) bd4899a5|aimdk_msgs 定义 ROS2 消息。examples/cpp/src/get_video_stream.cpp 用 RTSP 端口 2554 和相机编号，需先开启视频服务。建议适配层负责解码和时间戳|消息与 C++ 示例包声明 Apache-2.0|
|[T1 SDK](https://github.com/PrimebotTech/primebot-t1-sdk/tree/1e5f857369ba06f3bb13def83c9b7b9a67e58d9c) 1e5f8573|examples/cpp/src/record_audio.cpp 涉及 parec 和远程连接配置。录音、识别、语音交互应分层验证|消息与 C++ 示例包声明 Apache-2.0|

四仓根目录均未见独立 LICENSE。BSD 条款版本、网格授权范围及署名文本需在分发前确认。SDK 内 ruckig_for_qyro 包另标 MIT。只在忽略目录保留研究副本，避免把整个依赖树打入参赛包。SDK 仅静态审阅，未启动 ROS2 或连接设备。

## 实测

|入口|MuJoCo 关节数 / 执行器数 / 相机数|Three.js 默认视觉网格|
|---|---|---|
|Q1 URDF|22 / 0 / 0|26 连杆，24 STL，509,188 三角形|
|Q1 默认 XML|23 / 0 / 0|未走 Web 加载|
|T1 URDF|14 / 0 / 0|17 连杆，17 STL，891,657 三角形|
|T1 平地 XML|15 / 14 / 0|未走 Web 加载|

四个入口各改变首个铰链 0.05 rad，确认姿态矩阵变化，再积分 10 步至 0.02 秒，位置有限且无 MuJoCo 警告。已查看 [Q1 离屏图](research/cache/q1.png) 和 [T1 离屏图](research/cache/t1.png)。T1 为四足零位。短步通过无法证明站立、步态或变形稳定。模拟第一视角需自行挂载虚拟相机，并标注假设视场，接机时再校准内外参。

[Three.js 社区讨论](https://discourse.threejs.org/t/urdf-xacro-loader-libraries-for-parsing-and-rendering-robot-kinematic-model-formats/89590) → [urdf-loader](https://github.com/gkjohnson/urdf-loaders) 0.13.1 Apache-2.0。按 README 和 src/URDFLoader.js 的四参数 loadMeshCb 接入 [Three.js](https://github.com/mrdoob/three.js) 0.187.0 MIT 的 STLLoader。用 jsdom 29.1.1 MIT 解析 XML，检查包围盒和关节世界矩阵变化。Node 测试通过，浏览器 GPU 和帧率未测。建议保留原始关节树，按连杆制作低模并比较轮廓误差。

[PathFinding.js](https://github.com/qiao/PathFinding.js) 0.4.18 MIT。src/finders/AStarFinder.js 会写入节点 closed 状态，每次克隆网格。7×5 四邻接地图从 (0,2) 到 (6,2) 含端点 7 格，封住 (3,2) 后绕行 9 格，封整列返回空路径。实机还需验证足迹膨胀、定位误差与可通行性。

## 搜索与空间记忆

- [VLFM](https://github.com/bdaiinstitute/vlfm/tree/584ed56008754fde7997d904983607def8328322) 584ed560，LICENSE 为 MIT。读过 README 和 vlfm/policy/itm_policy.py。深度图提供探索边界，RGB 语义价值帮助排序，策略保留上次边界并处理空候选。建议先用可见面积、距离与重复观察次数做可解释基线。未运行 Habitat、权重或数据集，不能假设启元已有对齐深度流。
- [HomeRobot](https://github.com/facebookresearch/home-robot) 的 [ObjectNav Agent](https://github.com/facebookresearch/home-robot/blob/main/src/home_robot/home_robot/agent/objectnav_agent/objectnav_agent.py) 可对照语义地图与目标选择。仅初筛，许可证和模型依赖待逐项核验，暂不引入代码。
- [AtomGit 无真机实验台](https://gitcode.com/2301_76341691/primebot-sdk-lab) 提供 mock_hal.py 和渲染示例。仅参考回环测试思路，许可未确认。计划让仿真与 ROS2 适配器分别产生带来源、时刻、位姿的观察事件，避免模拟数据混入设备记录。

**待共同评估的实验**　把杯子从桌面移到书架后，比较固定视角、最近可达视角和主动选点。记录首次确认距离、重复观察次数、旧位置误报和无路退出。遮挡时保留“上次见到”，只有重新看清原位置才下调旧记录可信度。用户可回放是哪次观察改变了判断。此实验尚未执行。

## 美术与声音候选

|来源|用途与约束|
|---|---|
|[Poly Haven](https://polyhaven.com/en/license)|CC0 资产。优先室内 HDRI、木纹和织物，统一真实尺度。网站内容另计|
|[Kenney Furniture Kit](https://kenney.nl/assets/furniture-kit)|室内遮挡测试候选，页面抓取失败，下载时复核许可。最终场景自行构图|
|[Kenney Interface Sounds](https://kenney.nl/assets/interface-sounds)|页面标 CC0。试听后选择确认与失去目标两类短声|
|[Three.js](https://github.com/mrdoob/three.js/tree/dev/examples/jsm)|MIT。候选 AnimationMixer 驱动原创观察动作，ShaderMaterial 按深度裁剪感知范围，OutlinePass 只强调当前证据。示例模型和贴图单独查权利|

此组仅选型，未导入场景、音效或特效。后续三种风格使用同一机位和遮挡任务做对照。

## 复现

在项目根目录用 PowerShell 运行。当前 cache 已备好。新环境先从表中克隆四个官方仓库到 research/cache 下的 q1-sdk、t1-sdk、q1-urdf、t1-urdf 并检出对应提交。VLFM 只用于阅读。

```powershell
rtk proxy uv venv research/cache/env --python 3.12
rtk proxy uv pip install --python research/cache/env/Scripts/python.exe mujoco==4.1.0 pillow==13.0.0 numpy==2.5.5
rtk npm ci --prefix research --ignore-scripts
rtk proxy research/cache/env/Scripts/python.exe research/check.py
rtk proxy node research/check.mjs
```

已安装环境只需最后两行。实测 Python 3.12.7、Node 22.14.0。脚本基于上游示例接口自写，未执行厂商真机示例。后续优先验证浏览器首帧、遮挡判定、视角切换及重规划事件回放。

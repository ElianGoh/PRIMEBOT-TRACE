# TRACE · 失物侦探 / Every object has a story.

V0.3 采用参赛者给出的温暖微缩家庭参考。主要视角保留完整木质底座与开放的前沿。把参考图的单角落扩成三个相连空间，用圆窗、深色压顶、书架、地毯和盆栽重复建立尺度。木纹通过板材色差表达。实际素材是低多边形套件，尚未达到参考图的织物、植物密度与接触阴影细节。

## 场景与镜头

- 书房用琥珀色地毯围住旧记忆，客厅用蓝灰布艺与黄抱枕区分，厨房沿薄荷色隔断展开。红色杯子是主线索。前方留出通行带，隔墙形成各房间的视线边界。
- 自由镜头用于看清全屋和旋转检查，跟随镜头以阻尼平移连接房间，第一视角约 0.78 m 高，证据视角把青色权重标签投影到候选位置。模拟机位未做硬件标定。
- 使用 Poly Haven 环境反射、暖色局部点光、方向光阴影及 ACES 映射。入口使用 Georgia 字标和系统中文，行动按钮采用烤陶红。对白位于下沿，手账在需要核对证据时出现。
- 待机小幅摆动，行走以对角腿交替，环顾与求助扩大左右扫描角，疑点倾斜，思考间隔保留原观察，找到后轻跳和升调，未找到时低音并列出检查范围。所有动作均为模拟表演。

## 参考与取舍

[Bruno Simon 的互动作品](https://github.com/brunosimon/folio-2019) 把空间移动用作交互入口，借鉴主体与相机联动。[Godot 官方示例](https://github.com/godotengine/godot-demo-projects) 用独立场景演示运动和交互，借鉴拆分观察、交互、结算的方式。[Blender 示例场景](https://www.blender.org/download/demo-files/) 和 [Sponza](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/main/Models/Sponza/README.md) 不符合三间家庭空间的比例，因此选用成套 GLB 自行布景。以上未导入代码或画面。

[Three.js 着色器与灯光示例](https://threejs.org/examples/) 和 [Kenney Interface Sounds](https://kenney.nl/assets/interface-sounds) 用作参考。当前使用标准 PBR、内置阴影及原创 Web Audio 提示音。未使用第三方动作剪辑或音频。下一轮由参赛者确认房间密度、提示时机及角色表演方向。

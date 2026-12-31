# TRACE 第三方来源

## Phase 03 实际加载

- [Kenney Furniture Kit 2.0](https://kenney.nl/assets/furniture-kit)，通过 [Arcane-WD/MajorProject 的素材子目录](https://github.com/Arcane-WD/MajorProject/tree/c0733d8ec8bf5d4e4d2f2c31a62ababa87a1cb7f/assets/furniture/kenney_furniture-kit) 获取。[包内许可](research/art/License.txt) 为 CC0 1.0。仅取该包 30 个 GLB 和许可，文件名见 [拷贝清单](research/fetch-art.py)。未采用镜像项目代码。按包许可可修改、商业使用与再分发，无强制署名。原文件未重写，运行时缩放、旋转、复用及调整材质。
- [Poly Haven Brown Photostudio 02](https://polyhaven.com/a/brown_photostudio_02) 的 [1K HDR](https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/brown_photostudio_02_1k.hdr) 保存为 research/art/studio.hdr，用作环境光与反射。[资产许可](https://polyhaven.com/license) CC0，可修改与再分发，未复用网站预览或标识。
- Three.js 的 GLTFLoader、HDRLoader、标准 PBR 及阴影沿用下方 MIT 依赖。红杯、房间、地毯、灯光布局、声响和动作在运行时生成。用户图片只用于视觉方向参考。录屏含 T1 外观，公开分发前仍需确认下述模型权利。当前只在本地交付。

## Phase 02 第三方来源

|实际使用|许可依据与范围|
|---|---|
|[Primebot T1](https://github.com/PrimebotTech/primebot-t1-urdf/tree/fcf05c563dc6fad857f4c6f15acc1864de0214fc) 原始 T1-V2.urdf、17 个 STL|package.xml 标 BSD，未明确具体版本及网格再发行细节。原件和衍生二进制均在忽略目录，仅供本地验证，公开发布前需确认范围|
|[Three.js](https://github.com/mrdoob/three.js) 0.187.0|MIT。使用 OrbitControls、STLLoader、RoundedBoxGeometry、RoomEnvironment 生成环境光和 PBR 材质|
|[urdf-loader](https://github.com/gkjohnson/urdf-loaders) 0.13.1|Apache-2.0。保留原 URDF 树，替换网格加载回调|
|[meshoptimizer](https://github.com/zeux/meshoptimizer) 1.3.0|MIT。仅本地生成简化网格|
|[Vite](https://github.com/vitejs/vite) 6.4.6、[Playwright](https://github.com/microsoft/playwright) 1.66.0|MIT、Apache-2.0。分别用于本地开发与 Edge 测试|

以上工具由 npm 安装，许可原文随包保留，发布构建时须保留适用声明。Phase 01 依赖见 [调研记录](OPEN_SOURCE_RESEARCH.md)。

## 研究候选

查阅 [Blender Demo Files](https://www.blender.org/download/demo-files/) 的完整室内样例、[Khronos Sponza](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/main/Models/Sponza/LICENSE.md) 及 [Three.js 动画示例](https://github.com/mrdoob/three.js/blob/dev/examples/webgl_animation_keyframes.html)。前两者分别偏教室和建筑中庭，现有动画也未匹配 T1 骨架。Kenney Furniture Kit 下载未取得有效包。[Poly Haven](https://polyhaven.com/en/license) 的 CC0 材质与 HDRI 仍为候选。以上外部场景和动画都未打包。

实际客厅、灯具、家具、装饰、材质组合和关节运动由本项目生成。VLFM 只作探索思路参考。

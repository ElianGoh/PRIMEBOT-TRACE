# TRACE · 失物侦探

*Every object has a story.*

**[在线体验](https://eliangoh.github.io/PRIMEBOT-TRACE/)　·　[85 秒演示视频](https://github.com/ElianGoh/PRIMEBOT-TRACE/releases/download/v0.3.0/TRACE-V03.mp4)　·　[下载完整项目](https://github.com/ElianGoh/PRIMEBOT-TRACE/releases/tag/v0.3.0)　·　[浏览源码](https://github.com/ElianGoh/PRIMEBOT-TRACE/tree/release/trace-v0.3.0)**

[![TRACE 微缩家庭全景](https://raw.githubusercontent.com/ElianGoh/PRIMEBOT-TRACE/release/trace-v0.3.0/docs/home.png)](https://eliangoh.github.io/PRIMEBOT-TRACE/)

四分钟前，红杯还在书房。现在，纸箱挡住了视线。机器人应该换个角度再看，去厨房碰碰运气，还是先问你一句？

TRACE 是基于启元 T1 模型的家庭寻物仿真原型。它记录每次观察，结合记忆、观察质量和移动距离选择下一站。用户可以给它一条线索，也可以让它独立排查。

## 两种体验方式

| 入口 | 可以做什么 |
| --- | --- |
| [在线展示页](https://eliangoh.github.io/PRIMEBOT-TRACE/#play) | 在浏览器里布置红杯和纸箱，逐步运行 V2 搜索算法，观察位置权重变化。无需安装。 |
| [完整 3D 原型](https://github.com/ElianGoh/PRIMEBOT-TRACE/tree/release/trace-v0.3.0) | 在本机探索微缩家庭，切换自由、跟随、第一人称和证据视角，回放本局的观察与决策。 |

| 第一视角 | 人机协作 | 找到目标 |
| --- | --- | --- |
| ![遮挡](https://raw.githubusercontent.com/ElianGoh/PRIMEBOT-TRACE/v0.3.0/research/tour/04.png) | ![线索](https://raw.githubusercontent.com/ElianGoh/PRIMEBOT-TRACE/v0.3.0/research/tour/05.png) | ![结案](https://raw.githubusercontent.com/ElianGoh/PRIMEBOT-TRACE/v0.3.0/research/tour/07.png) |

## 在本机启动

完整原型位于 `release/trace-v0.3.0` 分支。准备 Git、Node.js 22.14 和 npm。首次运行需要联网下载依赖和 T1 模型。

```sh
git clone --branch release/trace-v0.3.0 --single-branch https://github.com/ElianGoh/PRIMEBOT-TRACE.git
cd PRIMEBOT-TRACE/research
npm ci
git clone https://github.com/PrimebotTech/primebot-t1-urdf.git cache/t1-urdf
git -C cache/t1-urdf checkout fcf05c563dc6fad857f4c6f15acc1864de0214fc
node lite.mjs
npm start
```

打开 [V0.3 失物侦探](http://127.0.0.1:5192/trace.html)，点击「帮我找红杯」。也可以打开 [V0.2 策略对照](http://127.0.0.1:5192/) 比较固定顺序、距离优先和证据驱动。

## 500 组配对模拟

同一布局和随机噪声分别运行两种算法。V2 多做了复核，减少了错误指认，也增加了漏报和用户介入。

| 指标 | V1 适配版 | V2 |
| --- | ---: | ---: |
| 正确结案率，含正确判定缺席 | 71.4% | 82.2% |
| 错误指认 / 漏报 | 103 / 40 | 44 / 45 |
| 平均路程 | 17.75 m | 18.06 m |
| 平均观察次数 | 3.16 | 3.82 |
| 提问次数 | 0 | 433 |

在 `research` 下运行 `node compare.mjs` 复现，固定种子为 30217。模型在四个候选位置接收离散模拟观察，用户统一回答「不记得了」。数据仅反映此仿真设定，尚未验证真实视觉识别、步态控制或真机表现。

[实验设计与局限](https://github.com/ElianGoh/PRIMEBOT-TRACE/blob/v0.3.0/PHASE_03_REPORT.md) · [原始数据](https://github.com/ElianGoh/PRIMEBOT-TRACE/blob/v0.3.0/research/trials.csv) · [美术方向](https://github.com/ElianGoh/PRIMEBOT-TRACE/blob/v0.3.0/ART_DIRECTION.md) · [素材及许可证](https://github.com/ElianGoh/PRIMEBOT-TRACE/blob/v0.3.0/THIRD_PARTY_LICENSES.md) · [开源研究](https://github.com/ElianGoh/PRIMEBOT-TRACE/blob/v0.3.0/OPEN_SOURCE_RESEARCH.md)

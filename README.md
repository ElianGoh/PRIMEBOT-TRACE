# PRIMEBOT · TRACE

**失物侦探 · Every object has a story.**

![TRACE 微缩家庭](research/tour/01.png)

[85 秒演示](research/tour/TRACE-V03.mp4) · [操作截图](research/tour/) · [算法实验明细](research/trials.csv) · [开源调研](OPEN_SOURCE_RESEARCH.md)

本版为浏览器仿真，尚未接入真机或真实图像识别。下载 ZIP 后先解压，在项目根目录打开终端。首次运行需要联网、Git 和 Node.js 22.14。官方机器人模型由本机从上游获取，轻量网格在本地生成。

```sh
cd research
npm ci
git clone https://github.com/PrimebotTech/primebot-t1-urdf.git cache/t1-urdf
git -C cache/t1-urdf checkout fcf05c563dc6fad857f4c6f15acc1864de0214fc
node lite.mjs
npm start
```

以后在 research 下运行 `npm start` 即可。进入 V0.3 后点击「帮我找红杯」，或在「布置现场」更换红杯和纸箱位置。

V0.3 入口为 [失物侦探](http://127.0.0.1:5192/trace.html)。沿用下方服务器和 T1 缓存，进入 research 运行 `node compare.mjs` 复现实验。浏览器启动后可运行 `node verify.mjs`。详见 [第三阶段报告](PHASE_03_REPORT.md) 和 [美术方向](ART_DIRECTION.md)。

## V0.2
在一间微缩客厅里，观察 T1 如何根据旧记忆、遮挡和空位寻找红杯。当前为模拟实验。

已有本地环境从项目根目录进入 research，运行 `node node_modules/vite/bin/vite.js --host 127.0.0.1 --port 5192`，打开 http://127.0.0.1:5192/ 。原始网格用 /?full 。

V0.2 与 V0.3 共用上述环境。在 research 中运行以下命令复现 V0.2 算法测试。

```sh
node test.mjs
```

启动服务器后在 research 的第二个终端运行 `node browser.mjs`。需要 Windows、Edge、PowerShell 和 GPU 性能计数器。脚本会重写 shots 下的实测截图。

先选情境，再选实际放置点及策略。B 和 C 启用书桌挡板。重新选择将重置本轮。右侧对照为同一布局的独立模拟结果，点击开始播放所选策略。拖动旋转、滚轮缩放，可随时切换视角。

[实验报告](PHASE_02_REPORT.md) · [产品比较](PRODUCT_DISCOVERY.md) · [第三方来源](THIRD_PARTY_LICENSES.md)

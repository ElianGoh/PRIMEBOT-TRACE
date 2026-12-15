# PRIMEBOT TRACE

TRACE + DETECTIVE 将家庭寻物拆成可回看的观察：上次见到的位置、机器人走过的路径、各次证据和置信不足时的处理。当前文件用于评审搜索策略和回放表达。

- [开源调研与 T1 加载记录](OPEN_SOURCE_RESEARCH.md)
- [Phase 03 美术与交互评审](ART_DIRECTION.md)
- [Phase 04 模拟对照与需求验证计划](PHASE_04_REPORT.md)
- [Phase 05 参赛与演示草稿](PHASE_05_SUBMISSION.md)

本地打开 [证据回放](experiments/replay.html) 即可查看三个实验样例。用 Python 3 运行：

```text
python experiments/trace_eval.py
python experiments/export_replay.py
```

实验生成仿真网格、观测和证据记录。目前没有设备接入、真实用户数据或视觉模型推理结果。

<picture>
  <source media="(max-width: 600px)" srcset="./assets/generated/observatory-header-mobile.svg">
  <img src="./assets/generated/observatory-header.svg" width="850" alt="zhuzihao127-pixel 的开源星图，展示计算机视觉项目和参与贡献的 AI Agent 工具">
</picture>

我是计算机技术硕士研究生，研究**视觉语言模型如何解读乳腺超声图像**。当模型在报告里写下「边界不清」时，它能指出图像中支持这个判断的那段病灶边缘吗？

## 01　视觉项目

**[Cat Pose Monitor](https://github.com/zhuzihao127-pixel/cat-pose-monitor)**　`Python`　`ONNX Runtime`

我用 17 个骨架关键点追踪猫咪的姿态，记录它走动、原地活动和静止的时长。关键点置信度过低时，程序把动作标为「未知」，避免把遮挡误算成静止。

[看 6 秒演示 ↗](https://github.com/zhuzihao127-pixel/cat-pose-monitor/blob/main/examples/cat-pose-rtx3090.mp4)　·　[本地运行](https://github.com/zhuzihao127-pixel/cat-pose-monitor#运行)

<details>
  <summary>展开查看猫咪骨架识别效果</summary>
  <br>
  <img src="https://raw.githubusercontent.com/zhuzihao127-pixel/cat-pose-monitor/main/examples/preview.jpg" width="480" alt="草地上的黑猫，画面标出了检测框、关节位置和骨架连线">
</details>

## 02　已合并的开源贡献

- [**GraphRAG SDK** · #496](https://github.com/FalkorDB/GraphRAG-SDK/pull/496)　指代消解模型加载失败时，撤销对 Longformer 的临时修改，避免影响后续调用。
- [**Trinity** · #5151](https://github.com/Abilityai/trinity/pull/5151)　修复文件名含中文等字符时无法预览的问题。
- [**Gortex** · #2225](https://github.com/zzet/gortex/pull/2225)　在任务结束报告里区分主 Agent 和子 Agent 各自改了哪些文件。
- [**Academic Commercialization Agent** · #929](https://github.com/shuxiachai/academic-commercialization-agent/pull/929)　识别带中文注释的裁决，避免把「DEFER（暂缓）」误当成暂缓的理由。

[全部公开仓库 ↗](https://github.com/zhuzihao127-pixel?tab=repositories)　·　[更多贡献记录 ↗](https://github.com/search?q=author%3Azhuzihao127-pixel+is%3Apr+is%3Apublic&type=pullrequests)

## 03　贡献曲线

<picture>
  <source media="(max-width: 600px)" srcset="./assets/generated/stats-card-mobile.svg">
  <img src="./assets/generated/stats-card.svg" width="850" alt="近 12 周的 GitHub 贡献和 5 周移动平均，另列近一年贡献、累计 PR 和公开仓库数">
</picture>

<sub>每个圆点代表一周的贡献次数，蓝线是 5 周移动平均，金色星标表示近 12 周的峰值。</sub>

<sub>星图基于 <a href="https://github.com/vinimlo/galaxy-profile">galaxy-profile</a>（GPL-3.0）生成 · <a href="https://github.com/zhuzihao127-pixel/zhuzihao127-pixel">查看主页源码</a></sub>

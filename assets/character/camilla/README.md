# Camilla（卡米拉）人物美术资产

本目录收录卡米拉（Camilla）已认可的透明背景静帧与 v3 版 2D 关节连贯动画资产，供 Unity TA 教程 / 讲解演示项目使用。

> **重要说明**：本目录中的动画均为**分件 2D 关节试看动画**（cut-out 2D jointed animation，将静帧拆分为躯干、上臂、前臂、手部等图层，绕肩/肘/腕支点做连续插值旋转并叠加眨眼、口型与呼吸微动后预渲染为视频），**不是**经过 Cubism Core 验证的 Live2D 模型（不含 `.moc3` / `.model3.json`）。

## 共同规格
- 分辨率：1024 × 1024
- 透明背景（静帧为 RGBA 透明 PNG；动画透明版为 VP9 WebM，`alpha_mode=1`）
- 无道具（无教鞭、无书本）、无画面文字、无淡入淡出重影（所有姿势切换均为连续关节运动）

---

## 1. 透明背景静帧（`stills/`）

| 文件 | 姿势说明 | 分辨率 | 格式 |
|---|---|---|---|
| `stills/default_noprops_transparent.png` | 默认空手站姿 | 1024×1024 | RGBA PNG（透明背景） |
| `stills/arms_crossed_transparent.png` | 抱胸站姿 | 1024×1024 | RGBA PNG（透明背景） |
| `stills/hands_hips_longhair_transparent.png` | 长发双手叉腰站姿 | 1024×1024 | RGBA PNG（透明背景） |

---

## 2. 2D 关节连贯动画（`animations/`）

所有动画均为 **1024 × 1024、30 fps**，且均从同一默认姿势起止，支持单段无缝循环以及段与段之间首尾拼接（例如 `idle_cycle → wave → idle_cycle`）。

| 动作 | 透明叠加版（VP9 WebM，`alpha_mode=1`） | 棋盘格预览版（H.264 MP4，无透明通道） | 时长 | 帧数 | 循环点 / 动作区间 |
|---|---|---|---|---|---|
| `idle_cycle` | `animations/camilla_idle_cycle_transparent.webm` | `animations/camilla_idle_cycle_checkerboard.mp4` | 16.0 s | 480 | 第 479 帧 → 第 0 帧（默认 → 叉腰 2.4–3.8 s → 抱胸 7.0–8.5 s → 默认 11.6–13.1 s，含眨眼与说话口型） |
| `wave` | `animations/camilla_wave_transparent.webm` | `animations/camilla_wave_checkerboard.mp4` | 5.0 s | 150 | 第 149 帧 → 第 0 帧（默认起止；0.3–1.3 s 抬手、1.3–3.5 s 挥手、3.5–4.6 s 放下） |
| `think` | `animations/camilla_think_transparent.webm` | `animations/camilla_think_checkerboard.mp4` | 6.0 s | 180 | 第 179 帧 → 第 0 帧（默认起止；0.3–1.5 s 托腮扶肘、1.5–4.5 s 停顿轻点、4.5–5.7 s 复位） |
| `explain` | `animations/camilla_explain_transparent.webm` | `animations/camilla_explain_checkerboard.mp4` | 6.0 s | 180 | 第 179 帧 → 第 0 帧（默认起止；0.3–1.4 s 空手摊掌伸出、1.4–4.6 s 讲解节奏手势、4.6–5.7 s 复位） |
| `shrug` | `animations/camilla_shrug_transparent.webm` | `animations/camilla_shrug_checkerboard.mp4` | 5.0 s | 150 | 第 149 帧 → 第 0 帧（默认起止；0.3–1.3 s 傲娇摊手耸肩配半眯眼、保持至 3.5 s、4.6 s 复位） |

## 使用提示
- 叠加到网页、视频或引擎画面时请使用 `*_transparent.webm`（需支持 VP9 Alpha，如浏览器 `<video>` 或 `libvpx-vp9` 解码器）。
- `*_checkerboard.mp4` 仅供快速预览动作节奏，不含透明通道。

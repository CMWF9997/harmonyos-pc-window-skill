---
name: harmonyos-pc-window
description: "This skill should be used when developing, reviewing, or debugging HarmonyOS PC / 2in1 ArkTS applications, especially 鸿蒙PC自由窗口、WindowStage、Window、子窗口、沉浸式、窗口尺寸监听、响应式布局、resize 性能、深色模式和 HarmonyOS 7 / API 26 工程配置。"
agent_created: true
---

# HarmonyOS PC Window

## Overview

面向 HarmonyOS PC / 2in1 ArkTS 工程，完成窗口功能生成、代码审查、编译排错和真机验收。优先保留已验证的运行体验，以小步修改替代无关重写。

## Workflow

### 1. 识别任务与建立基线

- 区分新建工程、增加窗口能力、修复编译错误、排查 resize 性能、修复 UI 颜色五类任务。
- 确认工程根目录、`modelVersion`、`compatibleSdkVersion` 和目标设备；不要假定所有 API 版本行为一致。
- 修改已有工程前，先定位实际打开并运行的工程，避免把代码写入另一份同名副本。
- 对已能运行的版本先备份；不要覆盖用户已经调好的页面、签名或交互逻辑。

### 2. 执行只读预检

在本 Skill 目录运行：

```bash
python3 scripts/check_harmony_pc.py <工程根目录>
```

处理脚本报告的错误，再评估警告。脚本只读，不替代 DevEco Studio 的真实编译和真机验证。

### 3. 实施最小修改

- 新建窗口管理代码时，参考 `assets/templates/WindowManager.ets`。
- 查询窗口 API、正确写法和坑位时，读取 `references/api_reference.md`。
- 处理拖动黑屏、边框线、重复监听、实时刷新或性能回退时，读取 `references/acceptance.md`。
- 已有可用 `WindowManager` 或页面时，只补齐目标能力；不要为了接入 HAR、改架构或统一风格而替换整个运行链路。
- 修复编译错误时，优先根据 Build Output 的文件、行号和错误码做局部修改；不要顺手重写无关 UI。
- 修改后再次运行预检脚本，并明确区分“静态检查通过”与“真实编译通过”。

### 4. 真机验收

按 `references/acceptance.md` 验证：

- 自由窗口拖动、最大化、还原、分屏和沉浸式；
- 窗口内容与文字在深色、浅色环境下均清晰可见；
- 子窗口创建、复用、关闭和资源回收；
- resize 过程中是否实时绘制，是否出现黑屏或仅有边框线。

未执行真机验证时，不得声称功能已经完整跑通。

## Core Rules

1. 在 PC / 2in1 工程的 `deviceTypes` 中声明 `"2in1"`，并按需声明 `supportWindowMode`。
2. 区分 `WindowStage` 与 `window.Window`；在真正的窗口对象上执行尺寸、装饰和状态操作。
3. 在 API 26 已验证代码中使用同步 `getWindowLimits()`；从最大化、全屏或分屏恢复自由窗口时使用 `recover()`。
4. 为页面背景、卡片和文字设置可共存的颜色，避免深色模式下黑屏或浅色卡片上的白字。
5. 保持 resize 链路单一、轻量；已有流畅实现时，不额外注册重复监听或高频轮询。
6. 遵守 ArkTS 限制；需要重新抛出未知异常时写成 `throw err as Error`，并处理可能抛异常的窗口 API。

# HarmonyOS PC Window Skill

面向 AI 编程助手的 **HarmonyOS PC / 2in1 窗口开发规范、经验库与只读预检工具**。

这不是一个窗口应用、DevEco Studio 插件或 HAR 运行库。它帮助 WorkBuddy 在生成、审查和调试 ArkTS 代码时遵循真实项目验证过的规则，减少窗口配置、编译、深色模式和 resize 性能问题。

## 特性

- 检查 PC 工程是否声明 `2in1`、自由窗口模式和页面路由；
- 提供 WindowStage、Window、子窗口、沉浸式和还原操作的 API 参考；
- 识别 `arkts-limited-throw`、不合理 `restore()` 等常见问题；
- 提供深色模式可读性和 resize 性能验收清单；
- 提供在 HarmonyOS 7 / API 26 工程中验证过的 `WindowManager.ets` 模板；
- 强调备份、最小修改和真实设备验证，避免为了重构破坏稳定体验。

## 已验证范围

| 项目 | 状态 |
| --- | --- |
| HarmonyOS 7 / API 26.0.1 | 已验证 |
| ArkTS / Stage 模型 | 已验证 |
| PC / 2in1 自由窗口 | 已验证 |
| 其他 API 版本 | 未系统验证，以本机 SDK `.d.ts` 和编译结果为准 |
| OpenHarmony 系统级开发 | 不在本 Skill 范围内 |

## 安装

### 作为用户级 WorkBuddy Skill

将仓库克隆到以下目录，确保目录下直接存在 `SKILL.md`：

```bash
git clone https://github.com/<your-account>/harmonyos-pc-window-skill.git ~/.workbuddy/skills/harmonyos-pc-window
```

### 作为项目级 Skill

将仓库放到工程的 `.workbuddy/skills/harmonyos-pc-window` 目录，以便随项目共享同一套规则。

安装后可显式提出：

```text
使用 harmonyos-pc-window，检查这个鸿蒙 PC 工程的窗口实现。
```

```text
使用 harmonyos-pc-window，给现有工程增加自由窗口沉浸式，不能影响 resize 流畅度。
```

## 只读预检

在仓库目录运行：

```bash
python3 scripts/check_harmony_pc.py <HarmonyOS工程根目录>
```

示例输出：

```text
[INFO] Checked 5 ArkTS files; 0 error(s), 0 warning(s).
[OK] Static preflight passed. DevEco compilation and device testing are still required.
```

脚本不会修改工程。预检通过只代表静态规则通过，**不等于 DevEco 编译或真机体验通过**。

## 仓库结构

```text
harmonyos-pc-window-skill/
├── SKILL.md
├── scripts/
│   └── check_harmony_pc.py
├── references/
│   ├── api_reference.md
│   └── acceptance.md
├── assets/
│   └── templates/
│       └── WindowManager.ets
├── tests/
│   └── test_check_harmony_pc.py
├── .github/
│   └── workflows/
│       └── test.yml
├── CHANGELOG.md
└── LICENSE
```

## 开发与测试

只需要 Python 3.9+，没有第三方依赖：

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

提交问题或改进建议时，请附上：

- DevEco Studio 与 SDK/API 版本；
- 完整 Build Output 中的文件、行号和错误码；
- 最小复现工程或相关代码；
- 预期行为与实际行为；
- resize 问题需说明是拖动中出现，还是松手后仍存在。

## 设计原则

1. 先确认实际打开的工程路径，再修改文件。
2. 先备份稳定版本，不覆盖已验证的页面、签名和交互。
3. 先局部修复错误，不做无关重写。
4. 不为架构升级牺牲 resize 流畅度。
5. 分开报告静态检查、真实编译和真机验收结果。

## License

[Apache License 2.0](LICENSE)

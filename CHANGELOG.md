# Changelog

本项目遵循语义化版本规范。

## [0.1.0] - 2026-12-26

### Added

- 新增 HarmonyOS PC / 2in1 窗口开发工作流。
- 新增 API 26 窗口配置、窗口状态、还原、沉浸式和子窗口参考。
- 新增深色模式与 resize 性能验收指南。
- 新增只读预检脚本 `check_harmony_pc.py`。
- 新增经过真实工程验证的 `WindowManager.ets` 模板。
- 新增标准库单元测试和 GitHub Actions 持续集成。

### Verified

- 在 HarmonyOS 7 / API 26.0.1 工程中验证窗口开发规则。
- 预检脚本通过有效工程、缺失配置、错误异常和注释误报等自动化测试。

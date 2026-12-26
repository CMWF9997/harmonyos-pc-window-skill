# HarmonyOS PC 窗口 API 与坑位参考

以下写法已在 HarmonyOS 7 / API 26.0.1 真机工程中验证。处理其他 SDK 版本时，以本机 SDK `.d.ts` 和实际编译结果为准。

## 工程配置

PC / 2in1 应用的 `entry/src/main/module.json5` 至少检查：

```json5
"deviceTypes": ["phone", "tablet", "2in1"]
```

按需声明窗口形态：

```json5
"supportWindowMode": ["fullscreen", "split", "floating"]
```

`floating` 在 PC 上对应自由多窗。新增页面后，把页面路径注册到 `resources/base/profile/main_pages.json`，否则加载或跳转可能闪退。

## WindowStage 与 Window

- `WindowStage` 是窗口管理者，负责 `loadContent`、获取主窗口、创建子窗口。
- `window.Window` 才承载 `resize`、装饰、状态查询等操作。
- 主窗口通过 `windowStage.getMainWindowSync()` 获取。
- 在 `onWindowStageCreate` 中初始化一次，避免页面各自重复初始化窗口管理器。

## 常用 API 对照

| 需求 | 已验证写法 | 注意事项 |
|---|---|---|
| 查询尺寸限制 | `win.getWindowLimits()` | API 26 同步返回；部分窗口形态会抛异常，使用 try/catch |
| 查询窗口状态 | `win.getWindowStatus()` | 可能抛异常，建议保护 |
| 查询当前尺寸 | `win.getWindowProperties().windowRect` | 返回 px |
| 自由窗口调尺寸 | `await win.resize(width, height)` | 仅自由窗口状态生效，错误码 1300002 |
| 最大化 | `await win.maximize()` | 处理 Promise 异常 |
| 还原为自由窗口 | `await win.recover()` | 用于最大化、全屏、分屏还原；已是自由窗口时可能返回 1300001，可按无操作处理 |
| 恢复最小化窗口 | `restore()` | 不要把它当作最大化/分屏的还原接口 |
| 自由窗口沉浸式 | `setWindowDecorVisible(false)` | 控制系统标题栏 |
| 非自由窗口沉浸式 | `setWindowLayoutFullScreen(true)` | 不与自由窗口装饰 API 混用 |

## ArkTS 编译限制

不要直接抛出类型不确定的异常：

```typescript
// 错误：arkts-limited-throw
throw loadErr;
```

需要重新抛出时显式断言：

```typescript
throw loadErr as Error;
```

窗口 API 标注可能抛异常时，使用 `try/catch`；返回 Promise 的接口同时处理 rejected 状态。

## 子窗口生命周期

创建、加载、显示按顺序执行。加载或显示失败时，销毁已经创建的子窗口：

```typescript
const child = await stage.createSubWindowWithOptions(name, options);
try {
  await child.loadContent(route, new LocalStorage());
  await child.showWindow();
} catch (err) {
  await child.destroyWindow();
  throw err as Error;
}
```

- 子窗口与主窗口是并列的 `Window` 对象，不走新的 UIAbility 生命周期。
- 子窗口不使用时调用 `destroyWindow()`；仅 `hideWindow()` 会继续占用渲染资源。
- 重复创建命名子窗口前先检查现有实例，避免重复窗口和句柄泄漏。

## 深色模式与可读性

不要只给卡片写死 `#F1F3F5` 等浅色，而让页面背景和文字跟随系统主题。至少为以下内容明确配色：

- 根容器背景；
- 标题与正文；
- 信息值文字；
- 卡片背景与辅助文字。

深色模式下，默认文字可能变白；若卡片仍固定浅色，文字就会失去对比度。

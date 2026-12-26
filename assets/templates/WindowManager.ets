/**
 * WindowManager.ets —— 鸿蒙 PC 窗口管理核心
 *
 * 这是整个示例的灵魂。它把 PC 端窗口操作从页面里抽离出来，
 * 沉淀成一套可复用的工具方法，正是你未来开源项目「库」的雏形。
 *
 * 关键认知（新手必读）：
 * 1. WindowStage 是「窗口管理者」，不是窗口本身。它负责装载页面、创建主/子窗口。
 * 2. 主窗口用 getMainWindowSync() 拿，类型是 window.Window。
 * 3. 子窗口也从 WindowStage 创建，与主窗口是并列的 Window 对象，不走 Ability 生命周期。
 * 4. 自由窗口的沉浸式用 setWindowDecorVisible(false)；
 *    非自由窗口的沉浸式用 setWindowLayoutFullScreen(true) —— 两者别混用。
 */
import { window } from '@kit.ArkUI';
import { BusinessError } from '@kit.BasicServicesKit';

export class WindowManager {
  private static stage: window.WindowStage | null = null;
  private static mainWindow: window.Window | null = null;

  /**
   * 在 onWindowStageCreate 里调用一次，保存全局 WindowStage。
   * 同时把主窗口塞进 AppStorage，页面里可以直接取到，避免到处异步获取。
   */
  static init(stage: window.WindowStage): void {
    WindowManager.stage = stage;
    // 存进 AppStorage，页面通过 AppStorage.get<window.WindowStage>('windowStage') 获取
    AppStorage.setOrCreate<window.WindowStage>('windowStage', stage);

    // 同步获取主窗口
    try {
      const win = stage.getMainWindowSync();
      WindowManager.mainWindow = win;
      AppStorage.setOrCreate<window.Window>('mainWindow', win);
    } catch (err) {
      const e = err as BusinessError;
      console.error(`获取主窗口失败: ${e.code}, ${e.message}`);
    }
  }

  /** 获取主窗口 */
  static getMainWindow(): window.Window | null {
    return WindowManager.mainWindow;
  }

  /**
   * 切换自由窗口沉浸式（隐藏系统标题栏，自己画标题栏的场景）。
   * 注意：只在自由窗口(FLOATING)模式下有意义。
   */
  static setImmersive(enabled: boolean): void {
    const win = WindowManager.mainWindow;
    if (!win) {
      console.error('主窗口未初始化');
      return;
    }
    try {
      win.setWindowDecorVisible(!enabled);
      if (!enabled) {
        // 恢复系统标题栏时，给它一个默认高度
        win.setWindowDecorHeight(48);
      }
    } catch (err) {
      const e = err as BusinessError;
      console.error(`设置窗口装饰失败: ${e.code}, ${e.message}`);
    }
    console.info(`窗口装饰已${enabled ? '隐藏' : '显示'}`);
  }

  /** 查询当前窗口尺寸限制（px） */
  static getWindowLimits(): window.WindowLimits | null {
    const win = WindowManager.mainWindow;
    if (!win) {
      return null;
    }
    try {
      // getWindowLimits 在部分窗口形态下会抛异常，务必 try/catch
      return win.getWindowLimits();
    } catch (err) {
      const e = err as BusinessError;
      console.warn(`获取尺寸限制失败: ${e.code}, ${e.message}`);
      return null;
    }
  }

  /** 主动调整窗口大小（自由窗口模式下生效） */
  static resize(width: number, height: number): void {
    const win = WindowManager.mainWindow;
    if (!win) {
      return;
    }
    // resize 在自由窗口(FLOATING)状态才生效，否则抛 1300002
    win.resize(width, height).catch((err: BusinessError) => {
      console.error(`调整窗口失败: ${err.code}, ${err.message}`);
    });
  }

  /**
   * 创建子窗口（独立面板，如素材详情、日志窗口、浮动工具栏）。
   * 注意：创建后 loadContent/showWindow 失败时，要销毁已创建的子窗口，避免泄漏。
   */
  static async openSubWindow(
    name: string,
    route: string,
    title: string,
    isModal: boolean = false
  ): Promise<window.Window | null> {
    const stage = WindowManager.stage;
    if (!stage) {
      console.error('WindowStage 未初始化');
      return null;
    }
    try {
      const child = await stage.createSubWindowWithOptions(name, {
        title: title,
        decorEnabled: true,
        isModal: isModal,
        maximizeSupported: true
      });
      try {
        await child.loadContent(route, new LocalStorage());
        await child.resize(640, 420);
        await child.showWindow();
        return child;
      } catch (loadErr) {
        // 加载/显示失败，回收句柄
        await child.destroyWindow();
        throw loadErr as Error;
      }
    } catch (err) {
      const e = err as BusinessError;
      console.error(`创建子窗口失败: ${e.code}, ${e.message}`);
      return null;
    }
  }

  /**
   * 最大化主窗口（进入全屏/最大化模式）。
   * maximize 可传 window.MaximizePresentation.ENTER_IMMERSIVE 进入沉浸式最大化。
   */
  static maximize(): void {
    const win = WindowManager.mainWindow;
    if (!win) {
      return;
    }
    win.maximize().catch((err: BusinessError) => {
      console.error(`最大化失败: ${err.code}, ${err.message}`);
    });
  }

  /**
   * 还原窗口为自由悬浮窗口。
   * 注意：还原最大化/全屏/分屏窗口要用 recover()，不是 restore()。
   * restore() 只负责把最小化的窗口恢复到前台，窗口处于最大化时调用它不会有任何反应。
   */
  static restore(): void {
    const win = WindowManager.mainWindow;
    if (!win) {
      return;
    }
    win.recover().catch((err: BusinessError) => {
      if (err.code === 1300001) {
        // 已经处于自由悬浮窗口模式，无需还原
        console.info('窗口已是自由悬浮模式，无需还原');
        return;
      }
      console.error(`还原失败: ${err.code}, ${err.message}`);
    });
  }
}

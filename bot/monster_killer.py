import threading
import time
import logging
from core.dm_control import DmController
from config.config import settings
from bot.strategies import ATTACK_STRATEGIES


class MonsterKillerBot:
    """
    自动打怪机器人
    - 包含具体的业务逻辑，例如循环按键。
    - 独立于UI，可以在后台线程中运行。
    """
    def __init__(self, dm_controller: DmController):
        self.dm = dm_controller
        self.is_running = False
        self.is_paused = False
        self._thread = None
        self._stop_event = threading.Event()
        self._pause_event = threading.Event()
        self._pause_event.set()  # 默认设置为非暂停状态

        # 步骤1: 从配置文件 (config.ini) 加载用户选择的打怪模式ID。
        # 这个值是由 UI 界面 (main_window.py) 在用户选择后保存的。
        # settings.get_int 会读取 'Bot' 部分下的 'attack_mode' 键的值。
        self.attack_mode = settings.get_int('Bot', 'attack_mode', fallback=1)
        
        # 步骤2: 根据加载的 attack_mode ID，从 ATTACK_STRATEGIES 字典中获取对应的策略类。
        # ATTACK_STRATEGIES 字典在 strategies.py 文件中定义，它将模式ID映射到具体的策略类。
        # 例如，如果 attack_mode 是 1，self.strategy_class 将会是 KillAndSwitchStrategy。
        self.strategy_class = ATTACK_STRATEGIES.get(self.attack_mode)

    def start(self):
        """启动自动打怪线程。"""
        if self.is_running:
            logging.warning("机器人已在运行中。")
            return

        logging.info("启动自动打怪机器人...")
        self.is_running = True
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run_loop, name="MonsterKillerThread"
        )
        self._thread.daemon = True
        self._thread.start()

    def stop(self):
        """停止自动打怪线程。"""
        if not self.is_running:
            logging.warning("机器人未在运行中。")
            return

        logging.info("正在停止自动打怪机器人...")
        self.is_running = False
        self._stop_event.set()
        # 确保在停止时解除暂停阻塞，以便线程可以响应停止事件并正常退出
        self.is_paused = False
        self._pause_event.set()
        if self._thread:
            self._thread.join(timeout=2)  # 等待线程结束
        logging.info("自动打怪机器人已停止。")

    def pause(self):
        """暂停机器人。"""
        if self.is_running and not self.is_paused:
            logging.info("暂停机器人...")
            self.is_paused = True
            self._pause_event.clear()  # 清除事件，使其wait()阻塞

    def resume(self):
        """恢复机器人。"""
        if self.is_running and self.is_paused:
            logging.info("恢复机器人...")
            self.is_paused = False
            self._pause_event.set()  # 设置事件，使其wait()通过

    def _run_loop(self):
        """循环执行打怪逻辑。"""
        # 步骤3: 检查是否成功获取到了策略类，如果未找到则记录错误并退出。
        if not self.strategy_class:
            logging.error(f"未找到模式 {self.attack_mode} 对应的攻击策略。")
            return

        # 步骤4: 实例化策略类。
        # 创建一个具体的策略对象，例如 KillAndSwitchStrategy 的实例。
        # 将大漠插件控制器和线程控制事件传递给策略实例。
        strategy_instance = self.strategy_class(
            self.dm, self._stop_event, self._pause_event
        )

        # 机器人主循环
        while not self._stop_event.is_set():
            self._pause_event.wait()  # 如果暂停事件被设置，则在此处阻塞，实现暂停功能。
            
            if self.dm.hwnd != 0:
                # 步骤5: 调用策略实例的 run 方法，执行具体的打怪逻辑。
                # 这是多态的应用：无论选择哪种策略，我们都调用 run() 方法，
                # Python 会自动执行对应子类中实现的具体逻辑。
                strategy_instance.run()
            else:
                logging.warning("未绑定窗口，打怪逻辑暂停。")
                time.sleep(1)

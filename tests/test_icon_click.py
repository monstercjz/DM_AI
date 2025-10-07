from core.dm_control import DmController
from bot.strategies import BaseStrategy
import logging
import time

# 配置日志记录
log_format = '%(asctime)s - %(levelname)s - %(message)s'
logging.basicConfig(level=logging.DEBUG, format=log_format)


class MonsterHealthTest:
    def __init__(self, dm_controller: DmController):
        self.dm = dm_controller
        if not self.dm.is_valid():
            print("大漠插件未初始化或初始化失败，请检查主程序配置。")
            return
        
        # 对于测试，我们可以传递 None 作为事件对象
        self.strategy = BaseStrategy(self.dm, None, None)
        
        # 测试脚本不再需要手动配置策略参数，
        # 因为 BaseStrategy 会自动从 config.ini 加载所有必需的设置。
        pass

    def run_test(self):
        """
        测试 BaseStrategy 中的 is_player_moving 方法。
        该方法会从 config.ini 加载配置，并在一定时间间隔内比较两次坐标。
        """
        if not self.dm.is_valid():
            return False

        print("\n--- 开始测试 is_player_moving 方法 ---")
        print("请在几秒内移动你的角色位置以测试移动状态...")
        
        # 等待用户移动角色
        time.sleep(3)

        is_moving = self.strategy.is_player_moving()

        # 打印结果
        if is_moving:
            print("测试成功: 检测到角色正在移动。")
            logging.info("测试成功: 检测到角色正在移动。")
            success = True
        else:
            print("测试结果: 未检测到角色移动（或坐标识别失败）。")
            logging.info("测试结果: 未检测到角色移动（或坐标识别失败）。")
            success = False

        print("--- 测试结束 ---\n")
        return success


if __name__ == "__main__":
    # --- 运行独立测试 ---
    # 注意: 请确保在运行此脚本前，游戏窗口是打开的，并且屏幕上有符合条件的怪物血条。
    
    # 实例化大漠控制器 (请填入您的真实注册码和版本信息)
    # 如果您已经有了一个全局的大漠对象，可以直接使用它
    dm_controller_standalone = DmController(
        reg_code="您的注册码",
        ver_info="您的版本信息",
        dict_file="tlsgcs.txt"
    )

    if dm_controller_standalone.is_valid():
        # 创建并运行测试
        test = MonsterHealthTest(dm_controller_standalone)
        test.run_test()
    else:
        print("无法运行测试，因为大漠插件初始化失败。")
        print("请检查 DmController 的注册码和版本信息是否正确，以及相关dll文件是否存在。")
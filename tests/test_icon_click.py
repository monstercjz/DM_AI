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
        验证重构后的选怪决策功能。
        """
        if not self.dm.is_valid():
            return False

        print("\n--- 开始测试 should_perform_monster_selection 功能 ---")
        print("请确保游戏窗口可见。")
        print("测试将模拟不同场景下的选怪决策。")
        time.sleep(2)

        # 模拟在战斗地图且有红名怪的场景 (需要手动调整游戏状态)
        print("\n场景1: 在战斗地图且有红名怪 (请确保游戏处于此状态)...")
        # 假设 has_red_name_monster 返回 True
        # 假设 is_in_combat_map 返回 True
        should_select = self.strategy.should_perform_monster_selection()
        print(f">>> should_perform_monster_selection 返回值: {should_select}")
        logging.info(f"should_perform_monster_selection 返回值: {should_select}")

        # 模拟在战斗地图但无红名怪的场景 (需要手动调整游戏状态)
        print("\n场景2: 在战斗地图但无红名怪 (请确保游戏处于此状态)...")
        print(f"预期有 {self.strategy.random_select_monster_chance}% 概率返回 True。")
        should_select_random = self.strategy.should_perform_monster_selection()
        print(
            f">>> should_perform_monster_selection 返回值: "
            f"{should_select_random}"
        )
        logging.info(
            f"should_perform_monster_selection 返回值: "
            f"{should_select_random}"
        )

        # 模拟不在战斗地图的场景 (需要手动调整游戏状态)
        print("\n场景3: 不在战斗地图 (请确保游戏处于此状态)...")
        # 假设 is_in_combat_map 返回 False
        should_select_safe = self.strategy.should_perform_monster_selection()
        print(
            f">>> should_perform_monster_selection 返回值: {should_select_safe}")
        logging.info(
            f"should_perform_monster_selection 返回值: {should_select_safe}")

        print("\n--- 所有测试结束 ---\n")
        return True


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
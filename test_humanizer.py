import random
import time
from bot.humanizer import HumanizedRandomizer


def run_simulation(
    name: str, urgency: float, success_rate: float, actions: int
):
    """
    运行一次模拟来观察 Humanizer 的行为。

    :param name: 模拟场景的名称 (例如, "高手玩家")
    :param urgency: 紧迫感 (0.1-1.0)
    :param success_rate: 每次操作的成功率 (0.0-1.0)
    :param actions: 总共执行的操作次数
    """
    print("\n" + "="*50)
    print(f"开始模拟: {name}")
    print(f"参数: urgency={urgency}, success_rate={success_rate}, "
          f"actions={actions}")
    print("="*50)

    # 每次模拟都创建一个全新的实例，代表一个全新的“人格”
    humanizer = HumanizedRandomizer(urgency=urgency)
    
    # 替换 time.sleep 以便我们能看到它打算睡多久，而不是真的等待
    original_sleep = time.sleep
    time.sleep = lambda t: print(f"--- 系统决定等待 {t:.2f} 秒 ---")

    for i in range(actions):
        # 模拟一次操作成功或失败
        is_success = random.random() < success_rate
        
        action_result = "成功" if is_success else "失败"
        print(f"\n第 {i+1} 次操作: {action_result}")

        # 将结果告知 Humanizer
        humanizer.wait(success=is_success)

    # 恢复原始的 time.sleep 函数
    time.sleep = original_sleep
    print("\n" + "="*50)
    print(f"模拟结束: {name}")
    print("="*50)


if __name__ == "__main__":
    # --- 模拟场景 ---

    # 场景1: 普通玩家，有成功有失败
    # run_simulation(name="普通玩家 (Urgency: 0.6, Success: 80%)",
    #                urgency=0.6,
    #                success_rate=0.8,
    #                actions=20)

    # 场景2: 高手玩家，几乎总是成功
    # run_simulation(name="高手玩家 (Urgency: 0.9, Success: 98%)",
    #                urgency=0.9,
    #                success_rate=0.98,
    #                actions=20)

    # 场景3: 新手玩家，连续失败
    run_simulation(name="新手玩家 (Urgency: 0.4, Success: 15%)",
                   urgency=0.4,
                   success_rate=0.15,
                   actions=20)

    # 您可以取消注释并运行不同的场景来观察对比
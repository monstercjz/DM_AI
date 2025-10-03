import random
import time


class HumanizedRandomizer:
    """
    一个模拟人类混沌随机行为的复杂随机系统。
    该系统基于一个“虚拟人格”模型，包含生理和心理状态，
    并根据这些动态状态生成行为决策。
    """

    def __init__(self, urgency=0.5):
        """
        初始化虚拟人格。
        :param urgency: 目标感/紧迫感 (0.0-1.0)，0.0代表悠闲，1.0代表非常赶时间。
        """
        self.urgency = max(0.1, min(1.0, urgency))  # 避免0值

        # --- 生理状态 ---
        self.energy = random.uniform(0.8, 1.0)  # 精力 (1.0为满)
        self.fatigue = random.uniform(0.0, 0.2)  # 疲劳度 (0.0为不疲劳)

        # --- 心理状态 ---
        self.focus = random.uniform(0.7, 1.0)    # 专注度 (1.0为完全专注)
        self.patience = random.uniform(0.8, 1.0)  # 耐心值 (1.0为非常有耐心)

        # --- 行为计数器 ---
        self.action_count = 0
        self.consecutive_successes = 0
        self.consecutive_failures = 0

    def _update_physiology(self):
        """根据行为更新生理状态"""
        # 精力会随操作缓慢下降
        self.energy -= random.uniform(0.001, 0.003) * (1 + self.fatigue)
        # 疲劳度会随操作缓慢上升
        self.fatigue += random.uniform(0.002, 0.005) * (1.2 - self.energy)
        
        self.energy = max(0.1, self.energy)
        self.fatigue = min(1.0, self.fatigue)

    def _update_psychology(self, success: bool):
        """根据行为结果更新心理状态"""
        if success:
            self.consecutive_successes += 1
            self.consecutive_failures = 0
            # 连续成功会提升专注度和耐心
            self.focus += random.uniform(0.01, 0.03)
            self.patience += random.uniform(0.01, 0.02)
        else:
            self.consecutive_failures += 1
            self.consecutive_successes = 0
            # 连续失败会大幅降低专注度和耐心
            self.focus -= random.uniform(0.03, 0.06)
            self.patience -= random.uniform(0.05, 0.1)

        self.focus = max(0.1, min(1.0, self.focus))
        self.patience = max(0.0, min(1.0, self.patience))

    def _get_micro_delay(self) -> float:
        """生成微观延迟（单次操作的间隔）"""
        # 基础延迟受“紧迫感”影响
        base_delay = 1.5 / self.urgency

        # 状态影响因子
        energy_factor = 1 / self.energy  # 精力越低，越慢
        focus_factor = 1.5 - self.focus  # 越不专注，越慢
        
        # 耐心/烦躁因子 (非线性)
        # 耐心值越低，行为越不稳定，可能极快也可能极慢
        if self.patience < 0.3:
            patience_factor = random.choice([
                random.uniform(0.2, 0.5),  # 烦躁乱点
                random.uniform(1.5, 2.5)  # 烦躁停顿
            ])
        else:
            patience_factor = 1 / (self.patience + 0.1)

        # 综合计算
        delay = base_delay * energy_factor * focus_factor * patience_factor
        
        # 加入最终的随机扰动
        final_delay = random.normalvariate(delay, delay * 0.2)  # 20%的标准差
        
        return max(0.2, final_delay)  # 保证一个最小延迟

    def _consider_macro_behavior(self):
        """考虑是否触发宏观行为（长暂停）"""
        # 疲劳或分心到一定程度，有概率触发长暂停
        break_probability = 0.0
        if self.fatigue > 0.8 or self.focus < 0.2:
            break_probability = (self.fatigue - 0.7) + (0.3 - self.focus)

        if random.random() < break_probability:
            # 触发一次长暂停，模拟“走神”或“休息”
            break_duration = random.uniform(5, 30) * (1 + self.fatigue)
            print(f"[Humanizer] 触发宏观行为：长暂停 {break_duration:.2f} 秒...")
            time.sleep(break_duration)
            
            # 休息后状态得到恢复
            self.energy = min(1.0, self.energy + 0.5)
            self.fatigue = max(0.0, self.fatigue - 0.4)
            self.focus = min(1.0, self.focus + 0.3)
            self.patience = min(1.0, self.patience + 0.5)

    def _consider_mutation(self):
        """考虑是否触发行为突变"""
        if random.random() < 0.005:  # 0.5%的概率
            mutation_type = random.choice(['short_glitch', 'long_pause'])
            if mutation_type == 'short_glitch':
                delay = random.uniform(0.1, 0.2)
                print(f"[Humanizer] 触发行为突变：短时故障，延迟 {delay:.2f} 秒。")
                time.sleep(delay)
            else:
                delay = random.uniform(3, 7)
                print(f"[Humanizer] 触发行为突变：意外长暂停，延迟 {delay:.2f} 秒。")
                time.sleep(delay)

    def wait(self, success: bool):
        """
        核心方法：根据上一次操作的结果，执行一次人性化的等待。
        :param success: 上一次操作是否成功。
        """
        # 1. 更新心理状态
        self._update_psychology(success)
        
        # 2. 更新生理状态
        self._update_physiology()
        
        # 3. 决策宏观行为
        self._consider_macro_behavior()
        
        # 4. 决策微观行为
        delay = self._get_micro_delay()
        time.sleep(delay)
        
        # 5. 决策行为突变
        self._consider_mutation()

        self.action_count += 1
        print(f"[Humanizer] Action {self.action_count}: "
              f"Energy={self.energy:.2f}, Fatigue={self.fatigue:.2f}, "
              f"Focus={self.focus:.2f}, Patience={self.patience:.2f}, "
              f"Delay={delay:.2f}s")

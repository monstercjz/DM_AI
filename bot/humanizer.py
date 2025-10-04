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
        初始化虚拟人格 (v2.0: 引入人格特质和模型演化)。
        :param urgency: 目标感/紧迫感 (0.0-1.0)，0.0代表悠闲，1.0代表非常赶时间。
        """
        # --- v2.0: 人格特质 (Personality Traits) ---
        # 这些参数在每次实例化时都不同，决定了模型的核心行为模式。
        self.learning_rate = random.uniform(0.8, 1.2)  # 学习/情绪波动率
        self.fatigue_factor = random.uniform(0.8, 1.2)   # 易疲劳系数
        self.patience_recovery = random.uniform(0.005, 0.015)  # 耐心每步自然恢复率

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
        # 精力会随操作缓慢下降 (受易疲劳系数影响)
        energy_decay_base = random.uniform(0.001, 0.003)
        energy_decay = (energy_decay_base *
                        (1 + self.fatigue) *
                        self.fatigue_factor)
        self.energy -= energy_decay

        # 疲劳度会随操作缓慢上升 (受易疲劳系数影响)
        fatigue_increase_base = random.uniform(0.002, 0.005)
        fatigue_increase = (fatigue_increase_base *
                            (1.2 - self.energy) *
                            self.fatigue_factor)
        self.fatigue += fatigue_increase

        self.energy = max(0.1, self.energy)
        self.fatigue = min(1.0, self.fatigue)

    def _update_psychology(self, success: bool):
        """根据行为结果更新心理状态"""
        # 每一步，耐心都会极其缓慢地自然恢复
        self.patience += self.patience_recovery

        if success:
            self.consecutive_successes += 1
            self.consecutive_failures = 0
            # 连续成功会提升专注度和耐心 (受学习率影响)
            self.focus += random.uniform(0.01, 0.03) * self.learning_rate
            self.patience += random.uniform(0.01, 0.02) * self.learning_rate
        else:
            self.consecutive_failures += 1
            self.consecutive_successes = 0
            # 连续失败会大幅降低专注度和耐心 (受学习率影响)
            self.focus -= random.uniform(0.03, 0.06) * self.learning_rate
            self.patience -= random.uniform(0.05, 0.1) * self.learning_rate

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
              f"E={self.energy:.2f}, F={self.fatigue:.2f}, "
              f"Fcs={self.focus:.2f}, P={self.patience:.2f}, "
              f"Delay={delay:.2f}s")

        # --- v3.0: 引入“行为指令”返回，模拟失误 ---
        # 在完成等待后，有极小概率返回一个“失误”指令
        if random.random() < self._get_mistake_probability():
            return self._generate_mistake_command()

        # --- v2.0: 模型演化 (Model Evolution) ---
        # 每隔一段随机的长周期，微调自身的人格特质
        if self.action_count % random.randint(900, 1100) == 0:
            self._evolve_personality()

        return None  # 正常情况下返回 None

    def _evolve_personality(self):
        """
        缓慢、随机地改变自身的人格特质，模拟长期习惯的改变。
        """
        print("[Humanizer] 模型演化：人格特质发生漂移...")
        drift = random.uniform(-0.05, 0.05)
        self.learning_rate = max(0.5, min(1.5, self.learning_rate + drift))

        drift = random.uniform(-0.05, 0.05)
        self.fatigue_factor = max(0.5, min(1.5, self.fatigue_factor + drift))

        drift = random.uniform(-0.002, 0.002)
        new_recovery = self.patience_recovery + drift
        self.patience_recovery = max(0.001, min(0.02, new_recovery))

    def _get_mistake_probability(self) -> float:
        """
        计算当前状态下犯错的概率。
        专注度越低、越疲劳，犯错概率越高。
        """
        # 基础犯错率
        base_prob = 0.001  # 0.1%
        # 专注度低导致犯错率上升
        focus_factor = (1.0 - self.focus) * 0.01  # 最高增加 1%
        # 疲劳导致犯错率上升
        fatigue_factor = self.fatigue * 0.005      # 最高增加 0.5%
        return base_prob + focus_factor + fatigue_factor

    def _generate_mistake_command(self) -> dict:
        """
        生成一个具体的“失误”指令。
        """
        print("[Humanizer] 触发“失误”行为...")
        mistake_options = ['hesitate', 'wrong_click', 'double_action']
        mistake_type = random.choice(mistake_options)

        if mistake_type == 'hesitate':
            # 模拟犹豫：在原地停顿一下
            return {
                'type': 'mistake',
                'action': 'wait',
                'duration': random.uniform(0.8, 2.5)
            }
        elif mistake_type == 'wrong_click':
            # 模拟点错：让上层逻辑在附近随机点一下
            return {'type': 'mistake', 'action': 'random_click_nearby'}
        else:  # double_action
            # 模拟多动：让上层逻辑重复一次上个动作
            return {'type': 'mistake', 'action': 'repeat_last_action'}

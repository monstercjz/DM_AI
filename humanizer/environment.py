# --- 模块: environment.py ---

import math
import random
import time


class EnvironmentSimulator:
    """模拟环境干扰和生物节律的随机变化。"""
    def __init__(self, session_start_time: float):
        self.session_start_time = session_start_time
        # 75~105 分钟 (in seconds)
        self.attention_cycle_length = random.uniform(75 * 60, 105 * 60)
        self.env_update_cycle = random.randint(30, 80)

    def update(
        self, action_count: int, current_disturbance: float
    ) -> tuple[float, float]:
        """
        计算并返回当前的环境影响。
        :return: (注意力加成, 新的环境干扰度)
        """
        # 1. 生物钟 (Internal Clock)
        elapsed = time.time() - self.session_start_time
        attention_cycle = ((elapsed % self.attention_cycle_length) /
                           self.attention_cycle_length)
        phase_noise = random.uniform(-0.2, 0.2)
        attention_bonus = random.uniform(0.05, 0.15) * math.sin(
            2 * math.pi * (attention_cycle + phase_noise))

        # 2. 环境干扰
        new_disturbance = current_disturbance
        if action_count > 0 and action_count % self.env_update_cycle == 0:
            if random.random() < 0.08:
                new_disturbance = random.uniform(0.4, 0.8)
                print(
                    f"[Environment] 突发环境干扰，等级: {new_disturbance:.2f}")
            else:
                new_disturbance = max(
                    0.0, new_disturbance * random.uniform(0.7, 0.9))
        
        return attention_bonus, new_disturbance
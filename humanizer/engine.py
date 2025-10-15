# --- 模块: engine.py ---

import random
import time
from typing import Dict
from .state import HumanState
from .human_config import HumanizerConfig
from .mindset import MindsetAdvisor
from .action_strategies import FollowUpActionProvider, gaussian_delay


class BehaviorEngine:
    """
    决策大脑，负责"How"，考虑了思考和执行的分离。
    根据当前的人格状态 (HumanState) 和游戏情境，决策宏观行为（休息/走神）、
    微观延迟（思考/执行）以及是否发生失误。
    Attributes:
        config (HumanizerConfig): 虚拟人格的配置蓝图。
        exploration_rate (float): 探索率，决定是否进行探索性思考。
        delay_strategies (Dict[str, DelayStrategy]): 不同情绪状态对应的延迟策略。
    """
    def __init__(self, config: HumanizerConfig):
        self.config = config
        self.exploration_rate = 0.002
        self.mindset_advisor = MindsetAdvisor(config)
        self.action_provider = FollowUpActionProvider()

    def decide_macro_behavior(
        self, state: HumanState, task_start_time: float
    ) -> tuple[str or None, float]:
        """
        决策是否需要休息或走神。
        Args:
            state (HumanState): 当前的虚拟人格状态。
            task_start_time (float): 当前任务的开始时间戳。
        Returns:
            tuple[str or None, float]: 如果需要宏观行为，返回行为类型
                                        （"passive_break" 或 "active_rest"）
                                        和持续时间；否则返回 (None, 0.0)。
        """
        # 被动走神：当疲劳度过高或专注度过低时，有概率发生
        if state.fatigue > 0.8 or state.focus < 0.2:
            break_chance = state.fatigue - 0.7 + (0.3 - state.focus)
            if random.random() < break_chance:
                duration = random.uniform(
                    *self.config.long_delays.passive_break_duration
                ) * (1 + state.fatigue)
                return "passive_break", duration
        
        # 主动休息：根据配置的休息频率判断是否需要主动休息
        rest_interval = random.uniform(
            *self.config.focus_profile.rest_frequency_range) * 60
        if time.time() - task_start_time > rest_interval:
            duration = random.uniform(
                *self.config.long_delays.active_rest_duration)
            return "active_rest", duration
            
        return None, 0.0

    def decide_delay(
        self, state: HumanState, game_state: str,
        task_type: str, force_explore: bool = False
    ) -> tuple[float, str]:
        """
        决策总延迟。新的简化逻辑：
        1. 从MindsetAdvisor获取延迟的核心参数(mu, sigma)。
        2. 使用gaussian_delay生成延迟。
        3. 应用指数平滑来模拟行为的连续性。
        """
        delay_type = "Normal"
        # 探索性长延迟
        if force_explore or random.random() < self.exploration_rate:
            mu, sigma = 10.0, 4.0  # 探索性思考，平均10秒，波动较大
            delay_type = "Exploratory"
        else:
            # 从MindsetAdvisor获取由当前状态决定的延迟参数
            mu, sigma = self.mindset_advisor.get_delay_parameters(state)

        # 生成符合当前状态的延迟
        raw_delay = gaussian_delay(mu, sigma)

        # 使用指数平滑更新last_delay，避免延迟剧烈跳变，模拟人类节奏的惯性
        state.last_delay = 0.7 * raw_delay + 0.3 * state.last_delay
        
        # 最终延迟，在平滑后的基础上再增加一次小幅度的随机抖动
        final_delay = gaussian_delay(state.last_delay, state.last_delay * 0.1)

        # 根据情绪状态附加延迟类型描述
        if (state.emotion_state == 'excited' or
                state.emotion_state == 'impatient'):
            delay_type = "Fast & Smooth" if sigma < 0.1 else "Unstable"
        elif state.emotion_state == 'frustrated':
            delay_type = "Long Pause"
        else:  # calm
            delay_type = "Stable"

        # 对最终延迟进行四舍五入，模拟人类行为的“模糊”精度，保留2-3位小数
        rounded_delay = round(final_delay, random.randint(2, 3))

        return max(0.1, rounded_delay), delay_type

    def get_mistake_probability(
        self, state: HumanState, game_state: str, task_type: str
    ) -> float:
        """
        计算犯错概率，受手速、疲劳、专注度、昼夜节律和任务熟悉度影响。
        Args:
            state (HumanState): 当前的虚拟人格状态。
            game_state (str): 当前游戏状态。
            task_type (str): 当前执行的任务类型。
        Returns:
            float: 当前的失误概率。
        """
        # 基础失误概率，受昼夜节律影响
        base_prob = (self.config.base_mistake_prob *
                     state.circadian_rhythm_debuff)
        fatigue_factor = state.fatigue * 0.01  # 疲劳导致的失误增加
        focus_factor = (1.0 - state.focus) * 0.02  # 专注度低导致的失误增加
        # 运动技能惩罚：改为平方关系，高motor_skill的惩罚显著降低
        motor_skill_penalty = (1.0 - state.motor_skill)**2 * 0.1
        
        mistake_prob = (base_prob + fatigue_factor +
                        focus_factor + motor_skill_penalty)
        
        # 根据任务熟悉度调整失误率：每熟悉一次减少2%失误率，最多减少70%
        familiarity = state.config.cognition.task_familiarity.get(task_type, 0)
        familiarity_reduction = min(0.7, familiarity * 0.02)
        mistake_prob *= (1.0 - familiarity_reduction)

        # 危机状态下失误率增加
        if game_state == "crisis":
            mistake_prob *= 1.5
            
        return max(0.0, mistake_prob)  # 确保失误概率不为负

    def decide_follow_up_action(
        self, state: HumanState, task_type: str, game_context: Dict
    ) -> dict or None:
        """
        调用 Action Provider 来决定后续动作。
        Args:
            state (HumanState): 当前的虚拟人格状态。
            task_type (str): 当前执行的任务类型。
            game_context (Dict): 包含额外游戏上下文信息的字典。
        Returns:
            dict or None: 如果触发了后续动作，返回动作指令字典，否则返回 None。
        """
        return self.action_provider.get_action(state, task_type)

    def decide_key_hold_duration(
        self, state: HumanState, task_type: str
    ) -> float:
        """
        模拟按键持续时间的微小抖动。
        Args:
            state (HumanState): 当前的虚拟人格状态。
            task_type (str): 当前执行的任务类型。
        Returns:
            float: 按键的持续时间（秒）。
        """
        base = 0.15  # 基础按住时间
        jitter = random.uniform(-0.05, 0.1) * (1 - state.focus)  # 分心时抖动更大
        return max(0.05, base + jitter)
# --- 模块: strategies.py ---

import random
from abc import ABC, abstractmethod
from typing import Dict
from .state import HumanState


class DelayStrategy(ABC):
    """
    延迟决策策略的抽象基类。
    定义了不同情绪或情境下计算思考延迟的接口。
    """
    @abstractmethod
    def calculate_thinking_delay(
        self, state: HumanState, context: Dict, task_type: str
    ) -> tuple[float, str]:
        """
        根据当前状态和上下文计算思考延迟。
        Args:
            state (HumanState): 当前的 HumanState 对象。
            context (Dict): 包含额外计算信息的字典 (如 base_thinking_delay)。
            task_type (str): 当前任务类型。
        Returns:
            tuple[float, str]: (思考延迟时间, 延迟类型描述)。
        """
        pass


class CalmDelayStrategy(DelayStrategy):
    """
    平静状态下的延迟策略。
    特点：主要基于基础延迟，但可能因连续失败而进行“谨慎重查”，
          或因随机性出现“快速爆发”或“长时间暂停”。
    """
    def calculate_thinking_delay(
        self, state: HumanState, context: Dict, task_type: str
    ) -> tuple[float, str]:
        # 连续失败时，有概率进行谨慎重查，增加延迟
        if state.consecutive_failures >= 2 and random.random() < 0.25:
            duration = random.uniform(
                *state.config.long_delays.cautious_recheck_duration)
            return duration, "Cautious Recheck"
        
        base_delay = context['base_thinking_delay']
        r = random.random()
        if r < 0.7:
            # 稳定延迟：受能量影响，能量越低延迟越高
            delay = (base_delay * (1.2 / max(0.5, state.energy)) *
                     random.uniform(0.7, 1.6))
            return delay, "Stable"
        elif r < 0.9:
            # 快速爆发：小概率出现极短延迟
            return random.uniform(0.1, 0.4), "Quick Burst"
        else:
            # 长时间暂停：小概率出现较长延迟，上限根据任务类型调整
            base_pause = state.config.long_delays.long_pause_base_duration
            delay = base_pause + random.expovariate(1.0 / 2.0)
            # 战斗或补刀任务的暂停上限较短，其他任务较长
            max_pause = 5.0 if task_type in ["combat", "last_hit"] else 15.0
            return min(delay, max_pause), "Long Pause"


class ExcitedDelayStrategy(DelayStrategy):
    """
    兴奋状态下的延迟策略。
    特点：延迟普遍较短，操作流畅。
    """
    def calculate_thinking_delay(
        self, state: HumanState, context: Dict, task_type: str
    ) -> tuple[float, str]:
        # 兴奋时，基础延迟乘以较小的随机因子
        delay = context['base_thinking_delay'] * random.uniform(0.4, 0.8)
        return delay, "Fast & Smooth"


class FrustratedDelayStrategy(DelayStrategy):
    """
    沮丧状态下的延迟策略。
    特点：延迟波动大，可能极短（冲动）或极长（卡壳）。
    """
    def calculate_thinking_delay(
        self, state: HumanState, context: Dict, task_type: str
    ) -> tuple[float, str]:
        # 沮丧时，延迟在极短和极长之间随机选择
        delay = random.choice([
            random.uniform(0.05, 0.2),  # 冲动操作
            context['base_thinking_delay'] * random.uniform(
                *state.config.long_delays.stuck_chaos_multiplier)  # 卡壳
        ])
        return delay, "Chaotic"


class ImpatientDelayStrategy(DelayStrategy):
    """
    不耐烦状态下的延迟策略。
    特点：延迟不稳定，可能比平时快也可能慢。
    """
    def calculate_thinking_delay(
        self, state: HumanState, context: Dict, task_type: str
    ) -> tuple[float, str]:
        # 不耐烦时，基础延迟乘以中等范围的随机因子
        delay = context['base_thinking_delay'] * random.uniform(0.5, 2.0)
        return delay, "Unstable"


class CrisisDelayStrategy(DelayStrategy):
    """
    危机状态下的延迟策略。
    特点：大部分时间快速反应，但偶尔也会有思考延迟。
    """
    def calculate_thinking_delay(
        self, state: HumanState, context: Dict, task_type: str
    ) -> tuple[float, str]:
        # 危机时，大部分时间快速反应
        if random.random() < 0.8:
            return random.uniform(0.05, 0.25), "Crisis Fast"
        else:
            # 小部分时间进行思考
            return random.uniform(0.5, 1.5), "Crisis Think"
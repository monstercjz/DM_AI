# --- 模块: action_strategies.py ---

import random
from typing import Dict, Optional

from .state import HumanState


class FollowUpActionProvider:
    """
    根据任务类型 (task_type) 决定后续动作。
    game_context 只作为特定任务下的补充判断依据。
    """

    def get_action(
        self, state: HumanState, task_type: str
    ) -> Optional[Dict]:
        """
        根据唯一的决策路径获取后续动作。
        """
        # 决策路径以 task_type 为主
        if task_type == "clearing_mobs":
            return self._handle_clearing_mobs(state)
        elif task_type == "move_unit":
            return self._handle_move_unit(state)
        else:
            # 对于其他所有未定义的 task_type，执行通用失误判断
            return self._handle_generic_mistake(state)

    def _handle_clearing_mobs(self, state: HumanState) -> Optional[Dict]:
        """处理清理小怪任务的后续动作。"""
        # game_context 已被移除，只执行常规的失误判断
        trigger_chance = (1 - state.focus) * 0.5 + state.fatigue * 0.3
        if random.random() < trigger_chance:
            action_type = random.choice(["repeat", "hesitate"])
            if action_type == "repeat":
                return {'type': 'mistake', 'action': 'repeat_last_action'}
            else:
                return {
                    'type': 'mistake', 'action': 'wait',
                    'duration': random.uniform(0.3, 0.8),
                    'reason': 'target_switch_hesitation'
                }
        return None

    def _handle_move_unit(self, state: HumanState) -> Optional[Dict]:
        """处理移动单位任务的后续动作。"""
        trigger_chance = (1 - state.focus) * 0.4 + state.fatigue * 0.2
        if random.random() < trigger_chance:
            return {'type': 'mistake', 'action': 'random_click_nearby'}
        return None

    def _handle_generic_mistake(self, state: HumanState) -> Optional[Dict]:
        """处理通用后备失误。"""
        base_chance = 0.05
        focus_penalty = (1 - state.focus)**2 * 0.5
        fatigue_penalty = state.fatigue * 0.3
        emotion_penalty = 0.6 if state.emotion_state == 'frustrated' else 0
        trigger_chance = (
            base_chance + focus_penalty + fatigue_penalty + emotion_penalty
        )

        if random.random() < trigger_chance:
            # 根据新要求，通用后备动作固定为1到10秒的等待
            return {
                'type': 'mistake', 'action': 'wait',
                'duration': random.uniform(1.0, 10.0),
                'reason': 'generic_long_pause'
            }
        return None

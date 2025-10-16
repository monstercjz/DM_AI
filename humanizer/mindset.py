# --- 模块: mindset.py ---

import random
from .human_config import HumanizerConfig
from .state import HumanState
from .action_strategies import FollowUpActionProvider


class MindsetAdvisor:
    """
    根据人格的心智模型，提供行为建议和调整。
    负责决策宏观行为（如偏离任务、失败响应、认知模式）以及个人习惯的触发。
    Attributes:
        config (HumanizerConfig): 虚拟人格的配置蓝图。
    """
    def __init__(self, config: HumanizerConfig):
        self.config = config
        self.action_provider = FollowUpActionProvider()

    def should_deviate_from_task(
        self, state: HumanState, game_context: dict
    ) -> dict or None:
        """
        根据游戏上下文，调用 Action Provider 获取偏离行为指令。
        Args:
            state (HumanState): 当前的虚拟人格状态。
            game_context (dict): 额外的游戏上下文信息。
        Returns:
            dict or None: 如果触发了偏离行为，返回完整的动作指令字典；否则返回 None。
        """
        task_type = game_context.get("task_type")
        if not task_type:
            return None

        return self.action_provider.get_action(state, task_type)

    def get_failure_response(self, state: HumanState) -> dict or None:
        """
        判断失败后是否有特殊行为（认知风格驱动）。
        Args:
            state (HumanState): 当前的虚拟人格状态。
        Returns:
            dict or None: 如果有特殊响应，返回包含行为类型和参数的字典；否则返回 None。
        """
        # 完美主义者：失败后有概率重置工作流
        if (self.config.cognitive_style == "perfectionist" and
                random.random() < 0.1):
            return {"type": "workflow_reset", "steps_back": 3}
        return None

    def get_cognitive_mode(self, state: HumanState) -> str:
        """
        获取当前的认知模式（探索或利用）。
        Args:
            state (HumanState): 当前的虚拟人格状态。
        Returns:
            str: 认知模式，"explore" 或 "exploit"。
        """
        # 探索者：有概率进入探索模式
        if (self.config.cognitive_style == "explorer" and
                random.random() < 0.15):
            return "explore"
        return "exploit"

    def get_risk_adjustment(self, game_state: str) -> float:
        """
        根据道德准则调整风险行为。
        Args:
            game_state (str): 当前游戏状态。
        Returns:
            float: 风险调整因子。
        """
        # 针对利用bug机会，根据道德准则调整风险
        if game_state == "exploit_bug_opportunity":
            if self.config.moral_compass == "chaotic":
                return 2.0  # 混乱型更倾向于利用
            if self.config.moral_compass == "lawful":
                return 0.0  # 守序型不会利用
        return 1.0  # 默认风险因子

    def get_habitual_action(
        self, state: HumanState, task_type: str
    ) -> tuple[str or None, float]:
        """
        判断是否有任何个人习惯被触发。
        Args:
            state (HumanState): 当前的虚拟人格状态。
            task_type (str): 当前执行的任务类型。
        Returns:
            tuple[str or None, float]: 如果触发习惯，返回习惯动作（str）和持续时间（float）；
                                        否则返回 (None, 0.0)。
        """
        habits = self.config.personal_habits
        # 攻击前转视角习惯
        if ("rotate_before_attack" in habits and task_type == "attack" and
                random.random() < 0.1):  # 10% 概率触发
            return "rotate_view", random.uniform(0.3, 0.8)
        # 击杀后发表情习惯
        if ("spam_emote_on_kill" in habits and state.short_term_memory and
                state.short_term_memory[-1] == "kill" and
                random.random() < 0.4):  # 40% 概率触发
            duration = random.uniform(
                *self.config.long_delays.emote_after_kill_duration)
            return "spam_emote", duration
        return None, 0.0

    def get_delay_parameters(self, state: HumanState) -> tuple[float, float]:
        """
        本方法已经废弃
        根据当前状态计算下一次动作延迟的正态分布参数 (mu, sigma)。
        这是将状态转化为行为节奏的核心。
        Args:
            state (HumanState): 当前的虚拟人格状态。
        Returns:
            tuple[float, float]: (mu, sigma) for gaussian_delay.
        """
        # 1. 基础延迟由 'decision_celerity' (决策迅捷度) 和 'motor_skill' (运动技能) 决定
        base_mu = (0.4 - (state.decision_celerity * 0.1) -
                   (state.motor_skill * 0.1))
        base_sigma = 0.15 - (state.motor_skill * 0.05)

        # 2. 状态影响
        # 疲劳会显著增加延迟和不稳定性
        fatigue_effect_mu = state.fatigue * 0.5
        fatigue_effect_sigma = state.fatigue * 0.2
        # 专注度低会增加延迟和不稳定性
        focus_effect_mu = (1 - state.focus) * 0.3
        focus_effect_sigma = (1 - state.focus) * 0.15

        # 3. 情绪影响
        emotion_mu_mod = 0.0
        emotion_sigma_mod = 0.0
        if state.emotion_state == 'frustrated':
            emotion_mu_mod = 0.2  # 沮丧时动作变慢
            emotion_sigma_mod = 0.1
        elif state.emotion_state == 'excited':
            emotion_mu_mod = -0.1  # 兴奋时动作变快
            emotion_sigma_mod = 0.05
        elif state.emotion_state == 'impatient':
            emotion_mu_mod = -0.15  # 不耐烦时动作更快
            emotion_sigma_mod = 0.1  # 但也更不稳定

        # 4. 综合计算
        mu = base_mu + fatigue_effect_mu + focus_effect_mu + emotion_mu_mod
        sigma = (base_sigma + fatigue_effect_sigma +
                 focus_effect_sigma + emotion_sigma_mod)

        # 确保参数在合理范围内
        mu = max(0.15, mu)
        sigma = max(0.05, sigma)

        return mu, sigma
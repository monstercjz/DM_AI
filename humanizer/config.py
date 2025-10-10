# --- 模块: config.py ---

from dataclasses import dataclass, field
from typing import Dict, List, Tuple
import random


@dataclass
class CognitionConfig:
    """
    配置虚拟人格的知识、经验和习惯。
    Attributes:
        task_proficiencies (Dict[str, float]): 任务熟练度，键为任务类型（str），
                                                值为熟练度（float，范围 [0, 1]）。
                                                熟练度越高，执行该任务的效率和成功率越高。
        task_familiarity (Dict[str, int]): 任务执行次数，键为任务类型（str），
                                            值为执行次数（int）。
                                            用于衡量人格对特定任务的熟悉程度，
                                            影响学习和适应性。
        workflow_patterns (List[Tuple[str, ...]]): 熟悉的工作流模式列表，
                                                    每个模式是一个操作序列的元组。
                                                    例如：[("cast_spell_Q",
                                                            "cast_spell_W",
                                                            "auto_attack")]。
    """
    task_proficiencies: Dict[str, float] = field(default_factory=dict)
    task_familiarity: Dict[str, int] = field(default_factory=dict)
    workflow_patterns: List[Tuple[str, ...]] = field(default_factory=list)


@dataclass
class FocusProfile:
    """
    配置虚拟人格的专注和休息模式。
    Attributes:
        patience_recovery_rate_range (Tuple[float, float]): 耐心自然恢复率的范围（点/秒）。
                                                            例如：(0.005, 0.015)。
        focus_decay_rate_range (Tuple[float, float]): 专注自然衰减率的范围（点/秒）。
                                                      例如：(0.001, 0.003)。
        rest_frequency_range (Tuple[float, float]): 建议休息频率的范围（分钟）。
                                                    例如：(30, 60)。
    """
    patience_recovery_rate_range: Tuple[float, float] = (0.005, 0.015)
    focus_decay_rate_range: Tuple[float, float] = (0.001, 0.003)
    rest_frequency_range: Tuple[float, float] = (30, 60)


@dataclass
class LongDelayConfig:
    """
    配置所有长延时行为的持续时间（秒）。
    """
    # 1. 宏观行为 (Macro Behaviors)
    active_rest_duration: Tuple[float, float] = (15.0, 75.0)
    passive_break_duration: Tuple[float, float] = (3.0, 15.0)

    # 2. 心智模型驱动 (Mindset-Driven)
    admire_scenery_duration: Tuple[float, float] = (10.0, 30.0)
    reply_to_chat_duration: Tuple[float, float] = (5.0, 20.0)

    # 3. 思考延迟中的极端情况 (Extreme Thinking Delays)
    long_pause_base_duration: float = 2.0
    cautious_recheck_duration: Tuple[float, float] = (1.0, 3.0)
    stuck_chaos_multiplier: Tuple[float, float] = (1.5, 4.0)
    exploratory_thinking_avg_duration: float = 3.0

    # 4. 由失误或习惯引发的延时
    hesitation_duration: Tuple[float, float] = (0.8, 2.5)
    emote_after_kill_duration: Tuple[float, float] = (1.0, 2.5)

    # 5. 外部事件
    external_interruption_duration: Tuple[float, float] = (3.0, 12.0)


@dataclass
class HumanizerConfig:
    """
    虚拟人格的完整配置蓝图 (DNA)。
    Attributes:
        mental_fortitude_range (Tuple[float, float]): 心理坚韧度的范围 [0, 1]，
                                                      越高越抗压。
        physical_stamina_range (Tuple[float, float]): 身体耐力的范围 [0, 1]，
                                                      越高越持久。
        decision_celerity_range (Tuple[float, float]): 决策迅捷度的范围 [-1, 1]，
                                                       正值表示冲动，负值表示审慎。
        motor_skill_range (Tuple[float, float]): 运动技能（手速）的范围 [0, 1]，
                                                 越高越快准。
        focus_profile (FocusProfile): 专注与休息模式的配置。
        cognition (CognitionConfig): 认知与记忆的配置。
        risk_appetite (str): 风险偏好，可选值："risk_averse"（规避风险）,
                             "neutral"（中立）, "risk_seeking"（寻求风险）。
        motivation_type (str): 动机类型，可选值："achievement"（成就）,
                               "mastery"（精通）, "social"（社交）,
                               "immersion"（沉浸）。
        cognitive_style (str): 认知风格，可选值："exploiter"（利用）,
                               "explorer"（探索）, "perfectionist"（完美主义）,
                               "satisficer"（满意主义）。
        moral_compass (str): 道德准则，可选值："lawful"（守序）,
                             "neutral"（中立）, "chaotic"（混乱）。
        base_mistake_prob (float): 基础失误概率。
        excited_success_threshold (int): 触发“兴奋”情绪所需的连续成功次数阈值。
        frustrated_failure_threshold (int): 触发“沮丧”情绪所需的连续失败次数阈值。
        personal_habits (List[str]): 个人习惯列表，例如：
                                     ["rotate_before_attack",
                                      "spam_emote_on_kill"]。
    """
    
    # === 核心人格特质 (内在驱动) ===
    mental_fortitude_range: Tuple[float, float] = (0.3, 0.7)
    physical_stamina_range: Tuple[float, float] = (0.3, 0.7)
    decision_celerity_range: Tuple[float, float] = (-0.2, 0.2)
    motor_skill_range: Tuple[float, float] = (0.3, 0.7)
    
    # === 专注与休息模式 ===
    focus_profile: FocusProfile = field(default_factory=FocusProfile)

    # === 长延时行为配置 ===
    long_delays: LongDelayConfig = field(default_factory=LongDelayConfig)

    # === 经验与习惯 (外在知识) ===
    cognition: CognitionConfig = field(default_factory=CognitionConfig)

    # === 决策风格 (情境反应) ===
    risk_appetite: str = "neutral"
    # === 心智模型 (The "Why") ===
    motivation_type: str = "achievement"
    cognitive_style: str = "exploiter"
    moral_compass: str = "lawful"

    # === 行为规则与情绪阈值 (基础设定) ===
    base_mistake_prob: float = 0.001
    excited_success_threshold: int = field(
        default_factory=lambda: random.randint(3, 7))
    frustrated_failure_threshold: int = field(
        default_factory=lambda: random.randint(4, 8))
    
    # === 个人习惯 ===
    personal_habits: List[str] = field(default_factory=list)


# --- 工厂函数: 用于创建预设的 Profile ---
def create_config(player_profile: str = "default") -> HumanizerConfig:
    """根据预设档案创建完整的人格配置。"""
    if player_profile == "pro_gamer":
        return HumanizerConfig(
            mental_fortitude_range=(0.7, 0.95),
            physical_stamina_range=(0.6, 0.9),
            decision_celerity_range=(0.3, 0.7),
            motor_skill_range=(0.8, 1.0),
            focus_profile=FocusProfile(
                patience_recovery_rate_range=(0.01, 0.02),
                focus_decay_rate_range=(0.0005, 0.001),
                rest_frequency_range=(60, 120)
            ),
            cognition=CognitionConfig(
                task_proficiencies={
                    "last_hit_creep": 0.98, "cast_spell_Q": 0.95,
                    "buy_item": 0.8
                },
                workflow_patterns=[
                    ("cast_spell_Q", "cast_spell_W", "auto_attack")]
            ),
            risk_appetite="risk_seeking",
            motivation_type="achievement",
            cognitive_style="exploiter",
            moral_compass="neutral",
            base_mistake_prob=0.0002,
            excited_success_threshold=random.randint(7, 12),
            frustrated_failure_threshold=random.randint(8, 14),
        )

    elif player_profile == "cautious_rookie":
        return HumanizerConfig(
            mental_fortitude_range=(0.2, 0.5),
            physical_stamina_range=(0.3, 0.6),
            decision_celerity_range=(-0.7, -0.3),
            motor_skill_range=(0.1, 0.4),
            focus_profile=FocusProfile(
                patience_recovery_rate_range=(0.008, 0.015),
                focus_decay_rate_range=(0.004, 0.008),
                rest_frequency_range=(20, 40)
            ),
            risk_appetite="risk_averse",
            motivation_type="mastery",
            cognitive_style="satisficer",
            moral_compass="lawful",
            base_mistake_prob=0.004,
            excited_success_threshold=random.randint(2, 4),
            frustrated_failure_threshold=random.randint(3, 5),
        )
    
    else:  # default profile
        return HumanizerConfig()
# --- 模块: state.py ---

import collections
import random
import time
import math
from .human_config import HumanizerConfig


class HumanState:
    """
    封装所有虚拟人格的动态内部状态，并持有由config初始化的人格特质。
    Attributes:
        config (HumanizerConfig): 虚拟人格的配置蓝图。
        mental_fortitude (float): 心理坚韧度 [0, 1]，越高越抗压。
        physical_stamina (float): 身体耐力 [0, 1]，越高越持久。
        decision_celerity (float): 决策迅捷度 [-1, 1]，正值表示冲动，负值表示审慎。
        motor_skill (float): 运动技能（手速）[0, 1]，越高越快准。
        patience_recovery (float): 耐心自然恢复率。
        focus_decay (float): 专注自然衰减率。
        urgency (float): 紧迫感，影响基础思考延迟。
        energy (float): 能量值 [0, 1]，影响疲劳和行动力。
        fatigue (float): 疲劳值 [0, 1]，影响能量衰减和失误率。
        focus (float): 专注度 [0, 1]，影响决策质量和失误率。
        patience (float): 耐心值 [0, 1]，影响情绪变化。
        emotion_state (str): 当前情绪状态，例如 'calm', 'excited', 'frustrated'。
        emotion_inertia (int): 情绪惯性，防止情绪频繁切换。
        consecutive_successes (int): 连续成功次数。
        consecutive_failures (int): 连续失败次数。
        env_disturbance (float): 环境干扰度 [0, 1]，影响专注度。
        skill_level (float): 技能等级 [0, 1]，影响操作成功率。
        short_term_memory (collections.deque): 短期记忆，存储最近的操作或事件。
        last_delay (float): 上一次决策的延迟时间，用于平滑处理。
        time_of_day (float): 一天中的时间 [0, 1]，用于模拟昼夜节律。
        circadian_rhythm_debuff (float): 昼夜节律导致的减益因子，影响能量和失误率。
        action_count (int): 总行动次数。
        action_count_in_task (int): 当前任务中的行动次数。
        impulse_value (float): 冲动值 [0, 1]，用于触发非线性的习惯和噪音。
    """
    def __init__(self, config: HumanizerConfig, avg_rhythm_ms: int):
        self.config = config

        # --- 从Config初始化核心人格特质 ---
        # 心理坚韧度 [0, 1], 越高越抗压
        self.mental_fortitude = random.uniform(
            *config.mental_fortitude_range)
        # 身体耐力 [0, 1], 越高越持久
        self.physical_stamina = random.uniform(
            *config.physical_stamina_range)
        # 决策迅捷度 [-1, 1], 正为冲动, 负为审慎
        self.decision_celerity = random.uniform(
            *config.decision_celerity_range)
        # 运动技能 (手速) [0, 1], 越高越快准
        self.motor_skill = random.uniform(*config.motor_skill_range)
        # 耐心自然恢复率
        self.patience_recovery = random.uniform(
            *config.focus_profile.patience_recovery_rate_range)
        # 专注自然衰减率
        self.focus_decay = random.uniform(
            *config.focus_profile.focus_decay_rate_range)

        # --- 紧迫感 (Urgency) ---
        # 根据平均节奏计算基础延迟秒数
        base_delay_sec = max(200, avg_rhythm_ms) / 1000
        # 紧迫感，与基础延迟成反比
        self.urgency = 1.5 / base_delay_sec

        # --- 动态状态 ---
        self.energy = random.uniform(0.8, 1.0)  # 能量值 [0, 1]
        self.fatigue = random.uniform(0.0, 0.2)  # 疲劳值 [0, 1]
        self.focus = random.uniform(0.7, 1.0)  # 专注度 [0, 1]
        self.patience = random.uniform(0.8, 1.0)  # 耐心值 [0, 1]

        # --- 高级模块状态 ---
        self.emotion_state = 'calm'  # 当前情绪状态
        self.emotion_inertia = 0  # 情绪惯性计数器
        self.consecutive_successes = 0  # 连续成功次数
        self.consecutive_failures = 0  # 连续失败次数
        self.env_disturbance = random.uniform(0.0, 0.3)  # 环境干扰度
        self.skill_level = 0.0  # 技能等级
        self.short_term_memory = collections.deque(maxlen=5)  # 短期记忆
        self.last_delay = 0.5  # 上一次决策的延迟

        # --- 生物节律 ---
        self.time_of_day = (time.time() % 86400) / 86400  # 一天中的时间 (0.0-1.0)
        self.circadian_rhythm_debuff = 1.0  # 昼夜节律导致的减益因子

        # --- 行为计数器 ---
        self.action_count = 0  # 总行动次数
        self.action_count_in_task = 0  # 当前任务中的行动次数
        self.impulse_value = 0.0  # 冲动值

    def update_impulse(self):
        """
        使用三角函数的叠加来模拟一个缓慢、非线性的冲动/分心值波动。
        """
        # 引入一个与时间相关的缓慢波动，模拟注意力的自然起伏
        t = time.time() / 10.0  # 减慢时间尺度
        # 叠加不同频率的正弦波来创造更复杂的波动
        wave1 = 0.5 * (math.sin(t * 0.1) + 1)  # 慢波
        wave2 = 0.25 * (math.sin(t * 0.37) + 1)  # 中波
        wave3 = 0.1 * (math.sin(t * 0.81) + 1)  # 快波
        
        # 综合波动，并加入一点随机性
        self.impulse_value = (wave1 + wave2 + wave3) / 0.85
        self.impulse_value = max(
            0, min(1, self.impulse_value + random.uniform(-0.05, 0.05)))

    def update_physiology(self):
        """
        根据身体耐力更新生理状态，并考虑昼夜节律。
        更新能量 (self.energy) 和疲劳 (self.fatigue)。
        同时根据一天中的时间 (self.time_of_day) 调整能量和昼夜节律减益因子。
        """
        # 1. 更新昼夜节律影响
        # 假设 0.125 (凌晨3点) 是状态最差的时候
        peak_time = 0.125
        # 使用cos函数模拟状态波动，凌晨3点为最低点
        time_factor = (
            1 - abs(math.cos(2 * math.pi * (self.time_of_day - peak_time)))
        )
        
        # 昼夜节律影响的概率受心理坚韧度影响，坚韧度越高，抵抗负面影响的概率越高
        circadian_impact_probability = (
            0.5 + (self.mental_fortitude * 0.3))  # 0.5 - 0.8
        
        # 在凌晨时段 (0.1 to 0.4, approx 2:24am to 9:36am) 施加惩罚
        if 0.1 < self.time_of_day < 0.4:
            if random.random() < circadian_impact_probability:  # 引入随机性
                self.energy *= (1 - 0.3 * time_factor)  # 最多降低30%能量
                self.circadian_rhythm_debuff = 1.0 + 0.5 * time_factor
            else:  # 未受影响时，重置减益因子
                self.circadian_rhythm_debuff = 1.0
        else:
            self.circadian_rhythm_debuff = 1.0

        # 2. 更新能量和疲劳
        # 耐力越高(接近1.0)，物理状态变化越稳定，发生概率越低
        physical_change_probability = (
            0.7 + (self.physical_stamina * 0.2))  # 0.7 - 0.9
        
        if random.random() < physical_change_probability:  # 引入随机性
            # 耐力越高(接近1.0)，debuff因子越小，能量衰减和疲劳增加越慢
            stamina_debuff_factor = 1.2 - self.physical_stamina
            energy_decay = (random.uniform(0.0015, 0.0035) *
                            (1 + self.fatigue) * stamina_debuff_factor)
            self.energy = max(0.1, self.energy - energy_decay)

            fatigue_increase = (random.uniform(0.0025, 0.0055) *
                                (1.2 - self.energy) * stamina_debuff_factor)
            self.fatigue = min(1.0, self.fatigue + fatigue_increase)

    def update_psychology(self, success: bool, task_type: str):
        """
        根据心理坚韧度更新心理状态和情绪。
        更新耐心 (self.patience)、专注度 (self.focus)、技能等级 (self.skill_level)
        以及情绪状态 (self.emotion_state)。
        同时根据任务成功与否和任务类型 (task_type) 更新任务熟悉度。
        Args:
            success (bool): 上一个操作是否成功。
            task_type (str): 当前执行的任务类型。
        """
        # 使用 lerp (线性插值) 的概念来平滑状态变化
        lerp_factor = 0.1  # 每次更新向目标值移动10%

        target_patience = self.patience + self.patience_recovery
        target_focus = self.focus - self.focus_decay

        # 心理坚韧度越高(接近1.0)，debuff因子越小，耐心和专注度损失越少
        fortitude_debuff_factor = 1.2 - self.mental_fortitude

        if success:
            self.consecutive_successes += 1
            self.consecutive_failures = 0
            target_focus += random.uniform(0.015, 0.035)
            target_patience += random.uniform(0.01, 0.025)
            # 成功时，技能等级提升更明显，且与运动技能相关
            skill_gain = random.uniform(0.005, 0.02) * (1 + self.motor_skill)
            self.skill_level = min(0.95, self.skill_level + skill_gain)
            # 更新任务熟悉度
            self.config.cognition.task_familiarity[task_type] = \
                self.config.cognition.task_familiarity.get(task_type, 0) + 1
        else:
            self.consecutive_failures += 1
            self.consecutive_successes = 0
            
            patience_loss = (random.uniform(0.06, 0.12) *
                             fortitude_debuff_factor)
            focus_loss = (random.uniform(0.04, 0.07) *
                          fortitude_debuff_factor)
            target_patience -= patience_loss
            target_focus -= focus_loss
            
            if self.fatigue > 0.7 and random.random() < 0.3:
                skill_loss = random.uniform(0.01, 0.03)
                self.skill_level = max(0.0, self.skill_level - skill_loss)
        
        # 应用平滑更新
        self.patience = max(
            0.0, min(1.0, self.patience + lerp_factor *
                     (target_patience - self.patience)))
        self.focus = max(
            0.1, min(1.0, self.focus + lerp_factor *
                     (target_focus - self.focus)))

        self.emotion_inertia -= 1
        if self.emotion_inertia > 0:
            return

        # 情绪转变的概率受心理坚韧度影响，坚韧度越高，情绪越稳定，转变概率越低
        change_probability = 0.5 + (self.mental_fortitude * 0.3)  # 0.5 - 0.8
        
        new_emotion = self.emotion_state
        # 沮丧情绪转变
        frustration_threshold = (self.config.frustrated_failure_threshold *
                                 (1.5 - self.mental_fortitude))
        if self.consecutive_failures > frustration_threshold:
            if random.random() < change_probability:  # 引入随机性
                new_emotion = 'frustrated'
                self.emotion_inertia = random.randint(3, 5)
        # 兴奋情绪转变
        elif (self.consecutive_successes >
              self.config.excited_success_threshold):
            if random.random() < change_probability:  # 引入随机性
                new_emotion = 'excited'
                self.emotion_inertia = random.randint(2, 4)
        # 不耐烦情绪转变
        elif self.consecutive_failures > 2:
            if random.random() < change_probability:  # 引入随机性
                new_emotion = 'impatient'
                self.emotion_inertia = random.randint(1, 3)
        # 平静情绪转变
        elif self.consecutive_successes > 3:
            if random.random() < change_probability:  # 引入随机性
                new_emotion = 'calm'

        if new_emotion != self.emotion_state:
            print(
                f"[State] 情绪转变: 从 '{self.emotion_state}' 变为 '{new_emotion}' "
                f"(概率: {change_probability:.2f})")
            self.emotion_state = new_emotion

    def apply_rest_effects(self, is_active_rest: bool):
        """
        在休息后恢复状态。
        Args:
            is_active_rest (bool): 是否是主动休息（True）或被动走神（False）。
        """
        if is_active_rest:
            self.energy = min(1.0, self.energy + random.uniform(0.7, 0.9))
            self.fatigue = max(0.0, self.fatigue - random.uniform(0.6, 0.8))
            self.focus = min(1.0, self.focus + random.uniform(0.4, 0.6))
            self.patience = min(1.0, self.patience + random.uniform(0.5, 0.7))
        else:  # 被动走神
            self.energy = min(1.0, self.energy + random.uniform(0.2, 0.4))
            self.fatigue = max(0.0, self.fatigue - random.uniform(0.1, 0.3))
            self.focus = min(1.0, self.focus + random.uniform(0.1, 0.3))
            self.patience = min(1.0, self.patience + random.uniform(0.2, 0.4))

    def _apply_game_state_effects(self, game_state: str):
        """
        根据游戏场景(game_state)、人格特质和风险偏好，对内部状态施加影响。
        """
        # --- 1. 定义风险偏好的调节器 ---
        # risk_seeking 放大效果, risk_averse 抑制效果
        risk_modifier = 1.0
        if self.config.risk_appetite == "risk_seeking":
            risk_modifier = random.uniform(1.2, 1.5)  # 寻求风险者反应更剧烈
        elif self.config.risk_appetite == "risk_averse":
            risk_modifier = random.uniform(0.5, 0.8)  # 规避风险者反应更平淡

        # --- 2. 根据 game_state 应用效果 ---
        if game_state == "boss_fight":
            # 打BOSS是高风险、高回报情境，risk_appetite 在此发挥最大作用
            print(f"[State] 场景: 挑战BOSS (风险偏好: {self.config.risk_appetite}, "
                  f"调节器: {risk_modifier:.2f})")

            if self.mental_fortitude > 0.6:  # 高心理韧性玩家
                focus_gain = 0.15 * risk_modifier  # 风险寻求者会“更来劲”
                patience_gain = 0.1 * risk_modifier
                self.focus = min(1.0, self.focus + focus_gain)
                self.patience = min(1.0, self.patience + patience_gain)
                print(f"[State] 效果: 沉着应对，专注度 +{focus_gain:.2f}")

            elif self.mental_fortitude < 0.4:  # 低心理韧性玩家
                focus_loss = -0.1 * risk_modifier  # 风险规避者会“更紧张”
                patience_loss = -0.15 * risk_modifier
                energy_loss = -0.05 * risk_modifier
                self.focus = max(0.1, self.focus + focus_loss)
                self.patience = max(0.0, self.patience + patience_loss)
                self.energy = max(0.1, self.energy + energy_loss)
                print(f"[State] 效果: 感到紧张，专注度 {focus_loss:.2f}, "
                      f"耐心 {patience_loss:.2f}")

            else:  # 普通玩家
                focus_change = 0.05 * risk_modifier
                energy_change = -0.02 * risk_modifier
                self.focus = min(1.0, self.focus + focus_change)
                self.energy = max(0.1, self.energy + energy_change)
                print(f"[State] 效果: 感到兴奋，专注度 "
                      f"{'+' if focus_change > 0 else ''}{focus_change:.2f}")

        elif game_state == "clearing_mobs":
            # 清理小怪是重复安全任务
            print(f"[State] 场景: 清理小怪 (风险偏好: {self.config.risk_appetite}, "
                  f"调节器: {risk_modifier:.2f})")
            if self.config.risk_appetite == "risk_averse":
                # 风险规避者更专注、更耐心
                focus_gain = 0.05 * risk_modifier
                patience_gain = 0.03 * risk_modifier
                energy_loss = -0.01
                self.focus = min(1.0, self.focus + focus_gain)
                self.patience = min(1.0, self.patience + patience_gain)
                self.energy = max(0.1, self.energy + energy_loss)
                print(f"[State] 效果: 感到可控，专注度 +{focus_gain:.2f}, "
                      f"耐心 +{patience_gain:.2f}")
            elif self.config.risk_appetite == "risk_seeking":
                # 风险寻求者可能感到无聊，专注度增益降低
                focus_gain = 0.01 * risk_modifier
                energy_loss = -0.01 * risk_modifier
                self.focus = min(1.0, self.focus + focus_gain)
                self.energy = max(0.1, self.energy + energy_loss)
                print(f"[State] 效果: 风险寻求者在清小怪时感到无聊，专注度 +{focus_gain:.2f}")
            else:  # risk_neutral
                # 风险中性者，常规操作
                focus_gain = 0.02
                energy_loss = -0.01
                self.focus = min(1.0, self.focus + focus_gain)
                self.energy = max(0.1, self.energy + energy_loss)
                print(f"[State] 效果: 风险中性者常规操作，专注度 +{focus_gain:.2f}")

        elif game_state == "waiting_for_mobs":
            # 等待是低风险情境
            print(f"[State] 场景: 等待小怪 (风险偏好: {self.config.risk_appetite}, "
                  f"调节器: {risk_modifier:.2f})")
            if self.config.risk_appetite == "risk_seeking":
                # 风险寻求者更容易烦躁，耐心下降
                focus_loss = -0.03 * risk_modifier
                patience_loss = -0.05 * risk_modifier
                self.focus = max(0.1, self.focus + focus_loss)
                self.patience = max(0.0, self.patience + patience_loss)
                print(f"[State] 效果: 风险寻求者感到烦躁，专注度 {focus_loss:.2f}, "
                      f"耐心 {patience_loss:.2f}")
            elif self.config.risk_appetite == "risk_averse":
                # 风险规避者可能保持耐心
                focus_loss = -0.01
                patience_gain = 0.02
                self.focus = max(0.1, self.focus + focus_loss)
                self.patience = min(1.0, self.patience + patience_gain)
                print(f"[State] 效果: 风险规避者保持耐心，专注度 {focus_loss:.2f}, "
                      f"耐心 +{patience_gain:.2f}")
            else:  # risk_neutral
                # 风险中性者，略微下降专注度，略微增加耐心
                focus_loss = -0.01
                patience_gain = 0.01
                self.focus = max(0.1, self.focus + focus_loss)
                self.patience = min(1.0, self.patience + patience_gain)
                print(f"[State] 效果: 风险中性者等待中，专注度 {focus_loss:.2f}, "
                      f"耐心 +{patience_gain:.2f}")
            
        elif game_state == "loot_opportunity":
            print(f"[State] 场景: 发现宝藏 (风险偏好: {self.config.risk_appetite})")
            
            # 1. 计算兴奋度提升的基准值
            excitement_boost = 0.2 * risk_modifier
            
            # 2. 直接使用 excitement_boost 来影响行为，让其意义明确
            # 只有当兴奋度超过某个阈值，才切换状态
            if excitement_boost > 0.15:  # 风险中性或寻求者更容易触发
                self.emotion_state = 'excited'
                # 情绪惯性的增加量由兴奋度决定
                inertia_gain = int(excitement_boost * 15)  # 0.2 -> 3; 0.3 -> 4
                self.emotion_inertia += inertia_gain
                # 专注度的下降也由兴奋度决定
                focus_loss = -0.2 * excitement_boost
                self.focus = max(0.1, self.focus + focus_loss)
                
                print(f"[State] 效果: 感到兴奋 (强度 {excitement_boost:.2f})! "
                      f"情绪惯性 +{inertia_gain}, 专注度 {focus_loss:.2f}")
            else:  # 风险规避者可能只是略微高兴
                patience_gain = 0.2 * risk_modifier
                self.patience = min(1.0, self.patience + patience_gain)
                print(f"[State] 效果: 感到满意。耐心 +{patience_gain:.2f}")
            
        else:
            print(f"[State] 未知游戏场景: {game_state}，未施加特定效果。")
import collections
import math
import random
import time


class HumanizedRandomizer:
    """
    一个模拟人类混沌随机行为的复杂随机系统 (v3.6)。

    本系统的核心思想是创建一个“虚拟人格”，该人格拥有多个动态变化的内部状态
    （如精力、专注度、情绪等）。所有的行为决策（主要是操作延迟）都由这些
    内部状态共同决定，从而产生高度复杂且难以预测的人性化行为模式。

    v3.6 版本核心增强:
    - 行为心理学: 引入环境干扰、积极情绪反馈、情绪惯性、主动休息机制。
    - 认知科学: 引入学习效应（技能提升）、生物钟（注意力周期）、
      上下文感知（任务类型）和短期记忆。
    - 灵活性与扩展性: 支持场景预设（高精度/休闲）和可自定义的失误类型。
    - 数据驱动: 延迟模型使用混合分布，更贴近真实人类操作数据的统计特征。
    """

    def __init__(self, avg_rhythm_ms=800, player_profile="default",
                 custom_mistakes=None, initial_game_state="idle"):
        """
        初始化虚拟人格。
        """
        # --- 1. 场景配置 (Scene Configuration) ---
        self._setup_player_profile_config(player_profile)
        self.game_state = initial_game_state  # 新增：当前游戏状态

        # --- 2. 核心人格与状态初始化 (Core Personality & State) ---
        self._initialize_personality_and_states(avg_rhythm_ms)
        self.attention_cycle_length = random.uniform(4500, 6300)  # 75~105 分钟
        self.last_delay = 0.5  # 初始化延迟平滑因子
        self.debug = False  # 初始化 debug 属性
        self.action_count_in_task = 0  # 新增：任务内操作计数器
        self.session_rhythm_base = random.uniform(0.9, 1.1)  # 本次会话的“基准节奏”
        self.global_rhythm_factor = self.session_rhythm_base

        # --- 3. 高级功能模块初始化 (Advanced Modules) ---
        self._initialize_advanced_modules(custom_mistakes)

        # --- 4. 调度器初始化 (Schedulers) ---
        # 必须在核心状态初始化之后调用
        self._schedule_next_env_update()  # 调度第一次环境更新
        self._schedule_next_evolve_personality()  # 调度第一次人格演化

    def _update_environment(self):
        """
        模拟环境干扰和生物节律的随机变化。
        这种不可控的外部因素会让专注度的变化更不可预测。

        **影响因素:**
        - `self.focus`: 受生物钟和环境干扰影响而增减。
        - `self.env_disturbance`: 概率性更新或衰减。
        """
        # --- v3.6: 生物钟 (Internal Clock) ---
        # 用正弦函数模拟约90分钟（5400秒）的注意力周期性波动。
        elapsed = time.time() - self.start_time
        attention_cycle = ((elapsed % self.attention_cycle_length) /
                           self.attention_cycle_length)  # 归一化到 [0, 1]
        # 加入相位噪声
        phase_noise = random.uniform(-0.2, 0.2)
        # 注意力在基础值上增加一个正弦波动，模拟自然的精力起伏
        attention_bonus = (random.uniform(0.05, 0.15) *
                           math.sin(2 * math.pi *
                                    (attention_cycle + phase_noise)))
        self.focus = min(1.0, self.focus + attention_bonus *
                         random.uniform(0.005, 0.015))

        # --- v3.5: 环境干扰 ---
        if (self.action_count > 0 and
                self.action_count % self.env_update_cycle == 0):
            # 概率触发一次“突发干扰”（如噪音、消息提醒）。
            if random.random() < random.uniform(0.05, 0.15):
                self.env_disturbance = random.uniform(0.4, 0.8)
                print(f"[Humanizer] 环境干扰：突发干扰 (等级 {self.env_disturbance:.1f})")
            else:
                # 在无突发事件时，环境干扰会随时间逐渐消退（半衰期衰减）。
                self.env_disturbance = max(0.0, self.env_disturbance *
                                           random.uniform(0.6, 0.8))
        
        # 环境干扰会实时影响专注度。
        # 干扰越强，专注度越容易下降。
        focus_decay = (self.env_disturbance *
                       random.uniform(0.03, 0.07))  # 干扰对专注度的影响系数
        self.focus -= focus_decay
        self.focus = max(random.uniform(0.05, 0.15), self.focus)

    def _update_physiology(self):
        """
        根据行为更新生理状态。
        每次操作都会消耗精力和积累疲劳。

        **影响因素:**
        - `self.energy`: 减少。
        - `self.fatigue`: 增加。
        """
        # 精力会随操作缓慢下降，疲劳时下降更快。
        energy_decay_base = random.uniform(0.001, 0.003)
        energy_decay = (energy_decay_base *
                        (1 + self.fatigue) *
                        self.fatigue_factor)
        self.energy -= energy_decay

        # 疲劳度会随操作缓慢上升，精力越低时上升越快。
        fatigue_increase_base = random.uniform(0.002, 0.005)
        fatigue_increase = (fatigue_increase_base *
                            (1.2 - self.energy) *
                            self.fatigue_factor)
        self.fatigue += fatigue_increase

        # 保证状态值在合理范围内
        self.energy = max(0.1, self.energy)
        self.fatigue = min(1.0, self.fatigue)

    def _update_psychology(self, success: bool):
        """
        根据行为结果更新心理状态和情绪。
        这是外部世界影响“虚拟人格”内部状态的主要入口。

        **情绪状态机说明:**
        情绪的切换基于连续成功/失败的次数，并具有以下优先级顺序：
        1.  **兴奋 (excited)**: 当连续成功次数超过 `excited_threshold` 时触发。
        2.  **烦躁 (frustrated)**: 当连续失败次数超过 `frustrated_threshold` 时触发 (优先级最高)。
        3.  **不耐烦 (impatient)**: 当连续失败次数超过 3 次但未达到“烦躁”阈值时触发。
        4.  **冷静 (calm)**: 当连续成功次数超过 3 次但未达到“兴奋”阈值时，或从其他状态恢复时触发。
        此外，`emotion_inertia` (情绪惯性) 会使当前情绪状态保持数次行动不变，防止频繁切换。

        **影响因素:**
        - `self.patience`: 增加或减少。
        - `self.focus`: 增加或减少。
        - `self.skill_level`: 概率性增加。
        - `self.consecutive_successes`: 重置或增加。
        - `self.consecutive_failures`: 重置或增加。
        - `self.emotion_state`: 概率性改变。
        - `self.emotion_inertia`: 概率性重置。
        """
        # 无论成功失败，耐心都会随时间极其缓慢地自然恢复。
        self.patience += self.patience_recovery

        if success:
            self.consecutive_successes += 1
            self.consecutive_failures = 0
            # 连续成功会提升专注度和耐心。
            if random.random() < random.uniform(0.8, 1.0):  # 80%-100% 概率提升专注度
                self.focus += random.uniform(0.01, 0.03) * self.learning_rate
            if random.random() < random.uniform(0.8, 1.0):  # 80%-100% 概率提升耐心
                self.patience += (random.uniform(0.01, 0.02) *
                                  self.learning_rate)
            # v3.6: 成功还会缓慢提升技能等级
            self.skill_level = min(0.95, self.skill_level +
                                   random.uniform(0.0005, 0.002))
        else:
            self.consecutive_failures += 1
            self.consecutive_successes = 0
            # 失败且状态差时，技能表现暂时下降
            if ((self.fatigue > 0.7 or self.focus < 0.3) and
                    random.random() < 0.3):
                self.skill_level = max(0.0, self.skill_level -
                                       random.uniform(0.01, 0.03))
            # 连续失败会大幅降低专注度和耐心。
            if random.random() < random.uniform(0.8, 1.0):  # 80%-100% 概率降低专注度
                self.focus -= random.uniform(0.03, 0.06) * self.learning_rate
            if random.random() < random.uniform(0.8, 1.0):  # 80%-100% 概率降低耐心
                self.patience -= random.uniform(0.05, 0.1) * self.learning_rate
    
            # v3.6: 根据短期记忆调整专注度 (心流效应)
            is_flow_state = (len(self.short_term_memory) ==
                             random.randint(3, 7) and  # 原始值 5
                             len(set(self.short_term_memory)) == 1)
            if is_flow_state:
                # 如果最近5次操作都是同一类型，则进入心流，专注度微升
                self.focus = min(1.0, self.focus +
                                 random.uniform(0.005, 0.015))  # 原始值 0.01
    
            # --- 更新情绪状态机 (v3.5: 引入情绪惯性) ---
            self.emotion_inertia -= 1  # 每一步都减少惯性，为情绪切换做准备
            if self.emotion_inertia > 0:
                return  # 如果惯性仍在，则本次不更新情绪

        # 根据连续成功/失败的次数，切换到不同的情绪状态。
        excited_threshold = self.config["excited_success_threshold"]
        frustrated_threshold = self.config["frustrated_failure_threshold"]

        # 检查是否需要切换情绪
        new_emotion = self.emotion_state
        if self.consecutive_successes > excited_threshold:
            new_emotion = 'excited'
            self.emotion_inertia = random.randint(2, 4)  # 原始值 3
        elif self.consecutive_failures > frustrated_threshold:
            new_emotion = 'frustrated'
            self.emotion_inertia = random.randint(3, 5)  # 原始值 4
        elif self.consecutive_failures > random.randint(2, 4):  # 原始值 3
            new_emotion = 'impatient'
            self.emotion_inertia = random.randint(1, 3)  # 原始值 2
        elif self.consecutive_successes > random.randint(2, 4):  # 原始值 3
            new_emotion = 'calm'
            self.emotion_inertia = random.randint(0, 2)  # 原始值 1

        # 如果情绪发生变化，则记录关键转变日志
        if new_emotion != self.emotion_state:
            reason = ""
            if "success" in locals():
                reason = f"因连续 {self.consecutive_successes} 次成功"
            elif "fail" in locals():
                reason = f"因连续 {self.consecutive_failures} 次失败"
            print(f"[Humanizer] >> 关键转变: 状态从 '{self.emotion_state}' "
                  f"变为 '{new_emotion}' ({reason}) <<")
            self.emotion_state = new_emotion

        # 保证状态值在合理范围内
        self.focus = max(0.1, min(1.0, self.focus))
        self.patience = max(0.0, min(1.0, self.patience))

    def _get_micro_delay(self) -> (float, str):
        """
        生成微观延迟（即本次操作的等待时间）。
        这个方法是整个系统的核心输出，其逻辑完全由情绪状态机驱动，
        以彻底消除可预测的、随失败次数递增的延迟规律。

        **影响因素:**
        - (无直接影响，仅根据当前状态返回值)
        :return: (延迟时间, 延迟类型描述)
        """
        # 在 _get_micro_delay 开头
        if random.random() < self.exploration_rate:
            # 探索模式：完全随机延迟（覆盖情绪逻辑）
            delay = random.choice([
                random.uniform(0.02, 0.3),      # 快速试探
                random.uniform(1.0, 5.0),       # 谨慎观察
                random.expovariate(1.0 / 3.0)   # 长尾思考
            ])
            delay_type = "Exploratory"
            return delay, delay_type  # 跳过后续情绪逻辑

        # v3.6: 任务上下文影响延迟系数
        task_type = (self.short_term_memory[-1] if self.short_term_memory
                     else "default")
        task_delay_factors = {
            "default": random.uniform(0.9, 1.1),  # 原始值 1.0
            "click": random.uniform(0.8, 1.0),  # 原始值 0.9
            "input": random.uniform(1.1, 1.3)  # 原始值 1.2
        }
        task_factor = task_delay_factors.get(
            task_type, random.uniform(0.9, 1.1))

        # 高压/危机模式下，临时提升 urgency
        current_urgency = self.urgency
        if self.game_state == "crisis":
            current_urgency *= random.uniform(1.5, 2.5)  # 临时提升紧迫感

        # 判断是否处于“重复操作”模式
        is_repetitive = (
            len(self.short_term_memory) >= 3 and
            len(set(self.short_term_memory)) == 1
        )

        if is_repetitive:
            # 重复操作时，人类会加速（心流）或疲劳（后期变慢）
            if self.action_count_in_task < 20:  # 前期加速
                task_factor *= random.uniform(0.7, 0.9)
            else:  # 后期因疲劳可能变慢
                task_factor *= random.uniform(1.0, 1.4)

        # 基础延迟由外部设定的“紧迫感”决定，是所有计算的基准。
        base_delay = (random.uniform(1.2, 1.8) / self.urgency *
                      task_factor)  # 原始值 1.5
        # v3.6: 技能等级会降低基础延迟，模拟“熟能生巧”
        skill_factor = (1.0 - self.skill_level *
                        random.uniform(0.2, 0.4))  # 原始值 0.3
        effective_base_delay = base_delay * skill_factor
        # 精力是影响所有状态的基础因子。
        energy_factor = 1 / self.energy
        
        delay_type = "Unknown"
        if self.emotion_state == 'excited':
            # 【兴奋状态】: 延迟更短、波动更小，模拟“熟练操作”的流畅感。
            delay = (effective_base_delay * random.uniform(0.4, 0.8) *
                     random.uniform(0.8, 1.0))  # 原始值 0.9
            delay_type = "Fast & Smooth"

        elif self.emotion_state == 'frustrated':
            # 【烦躁状态】: 行为完全混沌，无规律可循。
            # 延迟时间在极小值（模拟烦躁乱点）和极大值（模拟放弃长考）之间随机选择。
            delay = random.choice([
                random.uniform(0.01, 0.2),  # 极快的胡乱点击 (参考真实按键数据),
                random.uniform(effective_base_delay *
                               random.uniform(1.2, 3.5),  # 原始值 1.5
                               effective_base_delay *
                               random.uniform(1.2, 3.5))  # 原始值 3.0
            ])
            delay_type = "Chaotic"

        elif self.emotion_state == 'impatient':
            # 【不耐烦状态】: 行为不稳定，节奏时快时慢。
            # 延迟时间在基础值附近的一个较大范围内随机波动。
            delay = (effective_base_delay *
                     random.uniform(0.4, 2.0))  # 原始值 0.5, 1.8
            delay_type = "Unstable"

        elif self.game_state == "crisis":
            # 【高压/危机模式】: 行为从“冷静”的混合分布变为更简单的模式
            # 禁用 Long Pause 和 expovariate 分布
            r = random.random()
            if r < random.uniform(0.7, 0.9):  # 更倾向于快速操作
                delay = random.uniform(0.01, 0.2)  # 非常短的延迟（手忙脚乱）
                delay_type = "Crisis Fast"
            else:
                delay = random.uniform(0.5, 1.5)  # 中等长度的延迟（快速思考）
                delay_type = "Crisis Think"

        elif self.game_state == "loot":
            # 【收获/惊喜模式】: 强制触发一次较长的、随机的延迟
            delay = random.uniform(2.0, 10.0)
            delay_type = "Looting/Surprise Pause"
            self.emotion_state = 'excited'  # 之后情绪强制变为 excited

        else:  # 'calm'
            # 模拟人类在连续失败后的“谨慎确认”行为
            if (self.consecutive_failures >= 2 and
                    self.emotion_state == 'calm' and
                    random.random() < 0.25):
                delay = random.uniform(1.0, 3.0)  # 强制长暂停
                delay_type = "Cautious Recheck"
            elif self.game_state in ["idle", "city"]:
                # 休闲模式下，更倾向于 Long Pause
                r = random.random()
                if r < random.uniform(0.3, 0.5):  # 降低常规操作概率
                    delay = (effective_base_delay *
                             energy_factor *
                             random.uniform(0.8, 1.5))
                    delay_type = "Idle Stable"
                elif r < random.uniform(0.6, 0.8):  # 增加快速连点概率
                    delay = random.uniform(0.05, 0.4)
                    delay_type = "Idle Quick Burst"
                else:  # 大幅增加长思考概率
                    delay = 3.0 + random.expovariate(1.0 / 3.0)  # 更长的均值和长尾
                    delay = min(delay, 30.0)  # 设更高上限
                    delay_type = "Idle Long Pause (Exp)"
            else:
                # 【冷静状态 v3.6: 混合分布延迟】
                # 模拟人类在稳定状态下，行为仍存在多种模式的混合。
                r = random.random()
                if r < random.uniform(0.6, 0.8):  # 概率执行常规操作, 原始值 0.7
                    delay = (effective_base_delay *
                             energy_factor *
                             random.uniform(0.6, 1.8))  # 原始值 0.7, 1.6
                    delay_type = "Stable"
                elif r < random.uniform(0.8, 0.95):  # 概率出现快速连点, 原始值 0.9
                    delay = random.uniform(0.05, 0.4)  # 原始值 0.1, 0.3
                    delay_type = "Quick Burst"
                else:  # 概率进入长思考
                    delay = 2.0 + random.expovariate(1.0 / 2.0)  # 均值约 4s，长尾
                    delay = min(delay, 15.0)  # 设上限防止极端值
                    delay_type = "Long Pause (Exp)"

        # 在选定的行为模式基础上，再加入一次正态分布的随机扰动，使结果更自然。
        raw_delay = delay  # 原始计算结果
        smoothed_delay = (0.7 * raw_delay +
                          0.3 * self.last_delay)  # 引入延迟平滑因子
        self.last_delay = smoothed_delay  # 更新 last_delay
        final_delay = random.normalvariate(smoothed_delay,
                                           smoothed_delay *
                                           random.uniform(0.15, 0.35))

        # 保证一个绝对的最小延迟，防止出现0或负值。
        # 引入“无意义”噪音行为（日志标记）
        if self.game_state in ["idle", "city"] and random.random() < 0.1:
            delay_type = random.choice([
                "Checking Inventory", "Looking Around", "Adjusting Settings"
            ])

        final_delay *= self.global_rhythm_factor
        return (max(random.uniform(0.01, 0.03), final_delay),
                delay_type)  # 原始值 0.02

    def _consider_macro_behavior(self):
        """
        模拟人类在长时间任务中可能出现的“走神”、“分心”或“主动休息”。

        **影响因素:**
        - `self.energy`: 概率性恢复。
        - `self.fatigue`: 概率性恢复。
        - `self.focus`: 概率性恢复。
        - `self.patience`: 概率性恢复。
        - `self.task_start_time`: 概率性重置。
        - `self.active_rest_interval`: 概率性重置。
        """
        # --- 1. 被动走神 (由状态触发) ---
        break_probability = 0.0
        if (self.fatigue > random.uniform(0.7, 0.9) or  # 原始值 0.8
                self.focus < random.uniform(0.1, 0.3)):  # 原始值 0.2
            break_probability = (self.fatigue -
                                 random.uniform(0.6, 0.8) +  # 原始值 0.7
                                 (random.uniform(0.2, 0.4) -
                                  self.focus))  # 原始值 0.3

        # 休闲模式下，走神概率大幅提高
        if self.game_state == "idle" or self.game_state == "city":
            break_probability = max(break_probability,
                                    random.uniform(0.1, 0.3))  # 基础走神概率

        if random.random() < break_probability:
            rest_duration = (random.uniform(3, 25) *
                             (1 + self.fatigue))  # 原始值 5, 20
            log_msg = (f"[Humanizer] !! 特殊行为: 被动走神 (状态不佳)，"
                       f"暂停 {rest_duration:.2f} 秒 !!")
            print(log_msg)
            time.sleep(rest_duration)
            # “走神”后的状态恢复效果一般
            self.energy = min(1.0, self.energy +
                              random.uniform(0.2, 0.4))  # 原始值 0.3
            self.fatigue = max(0.0, self.fatigue -
                               random.uniform(0.1, 0.3))  # 原始值 0.2
            self.focus = min(1.0, self.focus +
                             random.uniform(0.1, 0.3))  # 原始值 0.2
            self.patience = min(1.0, self.patience +
                                random.uniform(0.2, 0.4))  # 原始值 0.3
            return  # 执行了被动走神后，不再判断主动休息

        # --- 2. 主动休息 (由任务时长触发) ---
        elapsed_time = time.time() - self.task_start_time
        if elapsed_time > self.active_rest_interval:
            rest_duration = random.uniform(15, 75)  # 主动休息时间更长, 原始值 20, 60
            log_msg = (f"[Humanizer] !! 特殊行为: 主动休息 "
                       f"(连续操作 {elapsed_time//60:.0f} 分钟)，"
                       f"暂停 {rest_duration:.0f} 秒 !!")
            print(log_msg)
            time.sleep(rest_duration)
            # 主动休息后，状态恢复更彻底
            self.energy = min(1.0, self.energy +
                              random.uniform(0.7, 0.9))  # 原始值 0.8
            self.fatigue = max(0.0, self.fatigue -
                               random.uniform(0.6, 0.8))  # 原始值 0.7
            self.focus = min(1.0, self.focus +
                             random.uniform(0.4, 0.6))  # 原始值 0.5
            self.patience = min(1.0, self.patience +
                                random.uniform(0.5, 0.7))  # 原始值 0.6
            # 重置计时器和下次休息的间隔
            self.task_start_time = time.time()
            self.active_rest_interval = random.uniform(
                self.config["active_rest_interval_min"] * 60,
                self.config["active_rest_interval_max"] * 60
            )

    def _consider_mutation(self):
        """
        考虑是否触发行为突变。
        这是一个极小概率事件，用于模拟完全意料之外的“手滑”或“卡顿”。
        它的存在使得任何试图分析其行为规律的尝试都变得更加困难。

        **影响因素:**
        - (无直接影响，仅执行 time.sleep)
        """
        if random.random() < random.uniform(0.001, 0.01):  # 原始值 0.005
            mutation_type = random.choice(['short_glitch', 'long_pause'])
            if mutation_type == 'short_glitch':
                # 模拟一次非常短暂的卡顿。
                delay = random.uniform(0.05, 0.3)  # 原始值 0.1, 0.2
                log_msg = (f"[Humanizer] !! 特殊行为: 行为突变 (短时故障)，"
                           f"额外延迟 {delay:.2f} 秒 !!")
                print(log_msg)
                time.sleep(delay)
            else:
                # 模拟一次意料之外的较长暂停。
                delay = random.uniform(2, 10)  # 原始值 3, 7
                log_msg = (f"[Humanizer] !! 特殊行为: 行为突变 (意外长暂停)，"
                           f"额外延迟 {delay:.2f} 秒 !!")
                print(log_msg)
                time.sleep(delay)

    def wait(self, success: bool, task_type: str = "default",
             game_state: str = None):
        """
        核心对外方法：根据上一次操作的结果、当前任务类型和游戏状态，执行一次人性化的等待。

        这是整个系统的“心跳”，它按照固定的顺序执行以下步骤：
        1. 更新内部状态。
        2. 决策并执行各种行为（长暂停、微观延迟、突变）。
        3. 记录并打印当前状态以供调试。
        4. 概率性地返回“失误”指令。

        :param success: 上一次操作是否成功。
        :param task_type: 当前操作的任务类型 (e.g., "click", "input")。
        :return: 正常情况下返回 None，在触发“失误”时返回一个包含指令的字典。
        """
        # 0. 记录决策开始
        print(f"[Humanizer] -- 开始第 {self.action_count + 1} 次决策 (上次结果: "
              f"{'成功' if success else '失败'}) --")

        # 1. 将当前任务类型记入短期记忆
        # 如果任务类型发生变化，重置任务内操作计数器
        if self.short_term_memory and self.short_term_memory[-1] != task_type:
            self.action_count_in_task = 0
        self.short_term_memory.append(task_type)
        self.action_count_in_task += 1

        # 2. 模拟外部环境的随机变化 (基于调度)
        if self.action_count >= self.next_env_update_action:
            self._update_environment()
            self._schedule_next_env_update()

        # 更新当前游戏状态
        if game_state:
            self.game_state = game_state

        # 2. 根据操作结果更新心理和情绪状态
        self._update_psychology(success)
        
        # 3. 根据操作消耗更新生理状态
        self._update_physiology()
        
        # 4. 决策是否需要“走神”
        self._consider_macro_behavior()
        
        # 5. 根据当前情绪决策并执行本次操作的延迟
        delay, delay_type = self._get_micro_delay()
        time.sleep(delay)
        
        # 6. 决策是否发生“意外”
        self._consider_mutation()

        # 打印本次心跳的详细状态，用于调试和分析
        self.action_count += 1
        self._print_status_log(delay, delay_type)

        # 极低概率模拟完全外部中断（与内部状态无关）
        if random.random() < 0.0005:  # 每 2000 次操作约 1 次
            external_pause = random.uniform(8, 40)
            if self.debug:
                print(f"[Humanizer] !! 外部中断：暂停 {external_pause:.1f} 秒 !!")
            time.sleep(external_pause)
            # 中断后重置部分状态（模拟“回神”）
            self.focus = min(1.0, self.focus + random.uniform(0.1, 0.2))
            self.patience = min(1.0, self.patience + random.uniform(0.1, 0.2))

        # 概率性地返回一个“失误”指令，要求调用方执行一次错误操作
        if random.random() < self._get_mistake_probability():
            return self._generate_mistake_command()

        # 长期运行时，缓慢改变“人格”，防止行为模式固化 (基于调度)
        if self.action_count >= self.next_evolve_personality_action:
            self._evolve_personality()
            self._schedule_next_evolve_personality()

        # v3.6: 极小概率触发“探索”行为
        if random.random() < self.exploration_rate:
            print("[Humanizer] 触发“探索”行为...")
            return {"type": "exploration", "action": "try_alternative_path"}

        return None  # 正常情况

    def _evolve_personality(self):
        """
        缓慢、随机地改变自身的人格特质，模拟长期习惯的改变。
        这使得机器人在长时间挂机后，其行为模式会与刚启动时有微小的差异。

        **影响因素:**
        - `self.learning_rate`: 微小随机变化。
        - `self.fatigue_factor`: 微小随机变化。
        - `self.patience_recovery`: 微小随机变化。
        - `self.emotion_state`: 概率性重置为 'calm'。
        - `self.emotion_inertia`: 概率性重置为 0。
        """
        print("[Humanizer] !! 特殊行为: 模型演化 (人格特质漂移) !!")
        drift = random.uniform(-0.05, 0.05)
        self.learning_rate = max(random.uniform(0.4, 0.6),  # 原始值 0.5
                                 min(random.uniform(1.4, 1.6),  # 原始值 1.5
                                     self.learning_rate + drift))

        # 极其缓慢地漂移 global_rhythm_factor
        drift = random.uniform(-0.01, 0.01)
        self.global_rhythm_factor += drift
        self.global_rhythm_factor = max(
            0.8, min(1.2, self.global_rhythm_factor))

        drift = random.uniform(-0.05, 0.05)
        self.fatigue_factor = max(random.uniform(0.4, 0.6),  # 原始值 0.5
                                  min(random.uniform(1.4, 1.6),  # 原始值 1.5
                                      self.fatigue_factor + drift))

        drift = random.uniform(-0.002, 0.002)
        new_recovery = self.patience_recovery + drift
        self.patience_recovery = max(
            random.uniform(0.0005, 0.0015),  # 原始值 0.001
            min(random.uniform(0.015, 0.025),  # 原始值 0.02
                new_recovery))

        # v3.6: 行为指纹扰动，小概率重置情绪状态
        if random.random() < random.uniform(0.1, 0.35):  # 原始值 0.1
            print("[Humanizer] 行为指纹扰动：重置情绪状态。")
            self.emotion_state = 'calm'
            self.emotion_inertia = 0

    def _get_mistake_probability(self) -> float:
        """
        计算当前状态下犯错的概率。
        状态越差（越不专注、越疲劳），犯错的概率就越高。

        **影响因素:**
        - (无直接影响，仅根据当前状态返回值)
        """
        # 从场景配置中读取基础犯错率
        base_prob = self.config["base_mistake_prob"]
        # 专注度低导致犯错率上升
        focus_factor = ((1.0 - self.focus) *
                        random.uniform(0.005, 0.015))  # 原始值 0.01
        # 疲劳导致犯错率上升
        fatigue_factor = (self.fatigue *
                          random.uniform(0.003, 0.007))  # 原始值 0.005
        mistake_prob = base_prob + focus_factor + fatigue_factor
        if self.game_state == "crisis":
            mistake_prob += random.uniform(0.05, 0.15)  # 危机模式下大幅提升犯错率
        return mistake_prob

    def _generate_mistake_command(self) -> dict:
        """
        生成一个具体的“失误”指令。
        这些指令需要由上层调用者（如 BaseStrategy）来解析和执行。

        **影响因素:**
        - (无直接影响，仅根据当前状态返回值)
        """
        if self.game_state == "crisis":
            # 危机模式下，失误类型偏向于 double_action
            return {"type": "double_action",
                    "action_delay": random.uniform(0.02, 0.1)}

        # 从所有已注册的失误类型（基础+自定义）中随机选择一个。
        mistake_type = random.choice(list(self.mistake_templates.keys()))
        print(f"[Humanizer] 触发“失误”行为：{mistake_type}")
        # 调用对应的 lambda 函数生成指令。
        return self.mistake_templates[mistake_type]()

    def _schedule_next_env_update(self):
        """调度下一次环境更新的时间点。"""
        self.next_env_update_action = (self.action_count +
                                       random.randint(50, 200))

    def _schedule_next_evolve_personality(self):
        """调度下一次人格演化的时间点。"""
        self.next_evolve_personality_action = (self.action_count +
                                               random.randint(800, 1200))

    def _print_status_log(self, delay: float, delay_type: str):
        """以可视化的方式打印当前的状态日志。"""
        emotion_map = {
            'calm': '冷静 🙂', 'impatient': '不耐烦 😒',
            'frustrated': '烦躁 😠', 'excited': '兴奋 😄'
        }
        emotion_str = emotion_map.get(self.emotion_state, '未知')

        def get_bar(value, length=10):
            filled_len = int(value * length)
            return '[' + '|' * filled_len + '-' * (length - filled_len) + ']'

        energy_bar = get_bar(self.energy)
        focus_bar = get_bar(self.focus)
        patience_bar = get_bar(self.patience)
        skill_str = f"{self.skill_level*100:.0f}%"

        energy_val = f"{self.energy*100:.0f}%"
        focus_val = f"{self.focus*100:.0f}%"
        patience_val = f"{self.patience*100:.0f}%"

        log_str = (
            f"[Humanizer] Action {self.action_count: <3} | "
            f"状态: {emotion_str: <6} ({delay_type}) | "
            f"精力 {energy_val: <4} {energy_bar} | "
            f"专注 {focus_val: <4} {focus_bar} | "
            f"耐心 {patience_val: <4} {patience_bar} | "
            f"技能: {skill_str: <4} | "
            f"延迟: {delay:.2f}s"
        )
        print(log_str)

    # --- Initialization Refactoring (v3.6) ---

    def _setup_player_profile_config(self, player_profile: str):
        """根据场景名称加载配置。"""
        self.player_profile_configs = {
            "default": {  # 默认配置 (普通玩家)
                # 基础失误率
                "base_mistake_prob": 0.001,
                # 进入“兴奋”状态所需连续成功次数
                "excited_success_threshold": random.randint(3, 7),
                # 进入“烦躁”状态所需连续失败次数
                "frustrated_failure_threshold": random.randint(4, 8),
                # 主动休息最短间隔 (分钟)
                "active_rest_interval_min": random.randint(20, 40),
                # 主动休息最长间隔 (分钟)
                "active_rest_interval_max": random.randint(50, 70),
            },
            "high_precision": {  # 高精度配置 (高手)
                # 基础失误率 (更低)
                "base_mistake_prob": 0.0003,
                # 更难进入“兴奋”状态
                "excited_success_threshold": random.randint(6, 10),
                # 更难进入“烦躁”状态 (心态更好)
                "frustrated_failure_threshold": random.randint(6, 10),
                # 主动休息间隔更长 (更专注)
                "active_rest_interval_min": random.randint(35, 55),
                "active_rest_interval_max": random.randint(65, 85),
            },
            "casual": {  # 休闲配置 (菜鸟/休闲玩家)
                # 基础失误率 (更高)
                "base_mistake_prob": 0.003,
                # 非常容易“兴奋”
                "excited_success_threshold": random.randint(1, 5),
                # 非常容易“烦躁” (心态更差)
                "frustrated_failure_threshold": random.randint(2, 6),
                # 主动休息间隔更短 (更容易分心)
                "active_rest_interval_min": random.randint(10, 30),
                "active_rest_interval_max": random.randint(30, 50),
            }
        }
        self.config = self.player_profile_configs.get(
            player_profile, self.player_profile_configs["default"]
        )

    def _initialize_personality_and_states(self, avg_rhythm_ms: int):
        """初始化基础人格特质、生理和心理状态。"""
        # 人格特质 (Personality Traits)
        self.learning_rate = random.uniform(0.8, 1.2)
        self.fatigue_factor = random.uniform(0.8, 1.2)
        self.patience_recovery = random.uniform(0.005, 0.015)

        # 紧迫感 (Urgency)
        base_delay_sec = max(200, avg_rhythm_ms) / 1000
        self.urgency = 1.5 / base_delay_sec

        # 生理状态 (Physiological State)
        self.energy = random.uniform(0.8, 1.0)
        self.fatigue = random.uniform(0.0, 0.2)

        # 心理状态 (Psychological State)
        self.focus = random.uniform(0.7, 1.0)
        self.patience = random.uniform(0.8, 1.0)

    def _initialize_advanced_modules(self, custom_mistakes: dict or None):
        """初始化所有高级和可扩展模块。"""
        # 时间节律与宏观行为 (Rhythms & Macro Behavior)
        self.start_time = time.time()
        self.task_start_time = time.time()
        self.active_rest_interval = random.uniform(
            self.config["active_rest_interval_min"] * 60,
            self.config["active_rest_interval_max"] * 60
        )

        # 情绪状态机 (Emotion State Machine)
        self.emotion_state = 'calm'
        self.emotion_inertia = 0

        # 行为计数器 (Action Counters)
        self.action_count = 0
        self.consecutive_successes = 0
        self.consecutive_failures = 0

        # 环境干扰 (Environmental Disturbance)
        self.env_disturbance = random.uniform(0.0, 0.3)
        self.env_update_cycle = random.randint(50, 200)

        # 学习与技能 (Learning & Skill)
        self.skill_level = 0.0

        # 短期记忆 (Short-term Memory)
        self.short_term_memory = collections.deque(maxlen=5)

        # 探索机制 (Exploration)
        self.exploration_rate = 0.002

        # 可扩展的失误类型 (Mistake System)
        self.mistake_templates = {
            "hesitate": lambda: {'type': 'mistake', 'action': 'wait',
                                 'duration': random.uniform(0.8, 2.5)},
            "wrong_click": lambda: {'type': 'mistake',
                                    'action': 'random_click_nearby'},
            "double_action": lambda: {'type': 'mistake',
                                      'action': 'repeat_last_action'}
        }
        if custom_mistakes and isinstance(custom_mistakes, dict):
            for name, func in custom_mistakes.items():
                if callable(func):
                    self.mistake_templates[name] = func
                    print(f"[Humanizer] 注册自定义失误类型: {name}")

# --- 模块: main_humanizer.py ---

import time
import random
from .human_config import create_config, HumanizerConfig
from .state import HumanState
from .mindset import MindsetAdvisor
from .engine import BehaviorEngine
from .environment import EnvironmentSimulator


class HumanizedRandomizer:
    """
    协调者，拥有状态和心智，并组合使用所有模块。
    负责模拟一个完整的人性化操作周期，包括环境影响、心智决策、状态更新、
    延迟计算、失误判断以及微操作抖动。
    Attributes:
        config (HumanizerConfig): 虚拟人格的配置蓝图。
        state (HumanState): 虚拟人格的动态内部状态。
        engine (BehaviorEngine): 行为决策引擎。
        mindset (MindsetAdvisor): 心智顾问，提供行为建议和调整。
        env_sim (EnvironmentSimulator): 环境模拟器。
        game_state (str): 当前游戏状态。
        task_start_time (float): 当前任务的开始时间戳。
        next_env_update_action (int): 下一次环境更新的行动计数阈值。
    """

    def __init__(
        self, avg_rhythm_ms=800, player_profile="default",
        custom_config: HumanizerConfig = None, **kwargs
    ):
        if custom_config:
            self.config = custom_config
            profile_name = "custom"
        else:
            self.config = create_config(player_profile)
            profile_name = player_profile
        
        self.state = HumanState(self.config, avg_rhythm_ms)
        self.engine = BehaviorEngine(self.config)
        self.mindset = MindsetAdvisor(self.config)
        self.env_sim = EnvironmentSimulator(time.time())
        
        self.game_state = kwargs.get("initial_game_state", "waiting_for_mobs")
        self.task_start_time = time.time()
        self._schedule_next_env_update()
        
        print(f"[Humanizer] 虚拟人格已初始化 (档案: {profile_name})")

    def _schedule_next_env_update(self):
        """调度下一次环境更新的行动计数。"""
        self.next_env_update_action = (
            self.state.action_count + random.randint(40, 100))
    
    def _apply_environment_effects(
        self, attention_bonus: float, disturbance: float
    ):
        """
        应用环境对人格状态的影响。
        Args:
            attention_bonus (float): 环境提供的注意力加成。
            disturbance (float): 当前环境干扰度。
        """
        self.state.focus = min(1.0, self.state.focus + attention_bonus * 0.01)
        self.state.env_disturbance = disturbance
        focus_decay = self.state.env_disturbance * 0.05
        self.state.focus = max(0.1, self.state.focus - focus_decay)

    def _print_status_log(self, delay: float, delay_type: str):
        """
        打印当前人格状态的日志。
        Args:
            delay (float): 本次操作的总延迟时间。
            delay_type (str): 延迟的类型描述。
        """
        s = self.state

        def get_bar(val, length=10):
            filled = int(val * length)
            return '[' + '█' * filled + '─' * (length - filled) + ']'

        log_str = (
            f"[Status] Emo: {s.emotion_state:<11} | "
            f"Energy: {s.energy*100:3.0f}% {get_bar(s.energy)} | "
            f"Focus: {s.focus*100:3.0f}% {get_bar(s.focus)} | "
            f"Patience: {s.patience*100:3.0f}% {get_bar(s.patience)} | "
            f"Delay: {delay:.2f}s ({delay_type})"
        )
        print(log_str)

    def wait(
        self, success: bool, task_type: str = "default",
        game_state: str = None, game_context: dict = None
    ):
        """
        核心对外方法：执行一次完整的人性化等待周期。
        Args:
            success (bool): 上一个操作是否成功。
            task_type (str): 当前执行的任务类型。
            game_state (str, optional): 当前游戏状态。默认为 None。
            game_context (dict, optional): 额外的游戏上下文信息。默认为 None。
        Returns:
            dict or None: 如果有特殊行为（如中断、失误、习惯动作），返回一个包含
                          'action', 'duration' 等信息的字典；否则返回一个包含
                          'think_delay', 'hold_duration', 'delay_type' 的字典。
        """
        if game_state:
            self.game_state = game_state
        if game_context is None:
            game_context = {}
        self.state.action_count += 1
        print(
            f"\n--- Action #{self.state.action_count} (Task: {task_type}, "
            f"Last OK: {success}, Game: {self.game_state}) ---"
        )

        # 0. 情境中断响应：检查是否有外部中断事件
        if game_context.get("external_interruption"):
            duration = random.uniform(
                *self.config.long_delays.external_interruption_duration)
            interruption_type = game_context.get(
                "interruption_type", "unknown")
            print(f"[Mindset] 外部中断: {interruption_type}, 暂停 {duration:.1f}s")
            time.sleep(duration)
            return {"action": "interruption_pause", "duration": duration}

        # 1. 环境影响：更新环境干扰和注意力加成
        if self.state.action_count >= self.next_env_update_action:
            bonus, disturb = self.env_sim.update(
                self.state.action_count, self.state.env_disturbance)
            self._apply_environment_effects(bonus, disturb)
            self._schedule_next_env_update()

        # 2. 心智模型决策: 是否偏离任务
        deviation_action = self.mindset.should_deviate_from_task(
            self.state, game_context)
        if deviation_action:
            duration = deviation_action.get("duration", 0.0)
            reason = deviation_action.get("reason", "unknown_deviation")
            print(f"[Mindset] 动机驱动: 因'{reason}'偏离任务 {duration:.1f}s")
            if duration > 0:
                time.sleep(duration)
            self.state.focus *= 0.9
            return deviation_action

        # 3. 场景影响：应用游戏场景对内部状态的直接影响
        if self.game_state:
            self.state._apply_game_state_effects(self.game_state)

        # 4. 状态更新：更新心理和生理状态
        self.state.update_psychology(success, task_type)
        self.state.update_physiology()

        # 4. 心智模型决策: 失败后的特殊反应
        if not success:
            special_action = self.mindset.get_failure_response(self.state)
            if special_action:
                print(f"[Mindset] 认知风格驱动: {special_action}")
                return special_action

        # 5. 宏观行为决策：是否需要主动休息或被动走神
        behavior, duration = self.engine.decide_macro_behavior(
            self.state, self.task_start_time)
        if behavior:
            log_msg = "主动休息" if behavior == "active_rest" else "被动走神"
            print(f"[Engine] 宏观行为: {log_msg}，暂停 {duration:.1f}s")
            time.sleep(duration)
            self.state.apply_rest_effects(behavior == "active_rest")
            if behavior == "active_rest":
                self.task_start_time = time.time()

        # 6. 延迟决策：计算思考和执行延迟
        cognitive_mode = self.mindset.get_cognitive_mode(self.state)
        delay, delay_type = self.engine.decide_delay(
            self.state, self.game_state, task_type,
            force_explore=(cognitive_mode == "explore")
        )
        time.sleep(delay)

        # 7. 打印状态：记录当前状态日志
        self._print_status_log(delay, delay_type)

        # 8. 失误决策：判断是否发生操作失误
        risk_adj = self.mindset.get_risk_adjustment(self.game_state)
        mistake_prob = self.engine.get_mistake_probability(
            self.state, self.game_state, task_type)
        if random.random() < mistake_prob * risk_adj:
            follow_up_action = self.engine.decide_follow_up_action(
                self.state, task_type, game_context
            )
            if follow_up_action:
                print(
                    f"[Engine] 触发后续动作！(概率: {mistake_prob:.2%}, "
                    f"指令: {follow_up_action})"
                )
                return follow_up_action
    
        # 9. 个人习惯：检查并触发个性化习惯动作
        habit_action, habit_duration = self.mindset.get_habitual_action(
            self.state, task_type)
        if habit_action:
            print(
                f"[Mindset] 触发个人习惯: {habit_action}, 持续 {habit_duration:.1f}s")
            time.sleep(habit_duration)
            return {"action": habit_action, "duration": habit_duration}
    
        # 10. 微操作抖动：计算按键的持续时间
        hold_duration = self.engine.decide_key_hold_duration(
            self.state, task_type)

        # 返回包含所有延迟信息的字典
        return {
            'action': 'wait',
            'duration': delay + hold_duration,  # 添加 duration 字段
            'think_delay': delay,
            'hold_duration': hold_duration,
            'delay_type': delay_type
        }


# --- 使用示例 ---
if __name__ == '__main__':
    print("="*25 + " 演示 Pro Gamer Profile " + "="*25)
    pro_gamer = HumanizedRandomizer(
        avg_rhythm_ms=500, player_profile="pro_gamer")
    for i in range(5):
        pro_gamer.wait(
            success=random.random() < 0.95,
            task_type="last_hit_creep", game_state="combat"
        )

    print("\n" + "="*25 + " 演示 Cautious Rookie Profile " + "="*25)
    rookie = HumanizedRandomizer(
        avg_rhythm_ms=1200, player_profile="cautious_rookie")
    for i in range(5):
        # 模拟第二步时收到聊天消息
        context = {"chat_message_received": True} if i == 1 else {}
        action = rookie.wait(
            success=random.random() < 0.6, task_type="move_unit",
            game_state="idle", game_context=context
        )
        if action:
            print(f"  -> Received special action: {action}")
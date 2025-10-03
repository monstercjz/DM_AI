import logging
import random
import time
from core.dm_control import DmController
from config.config import settings
"""
本模块定义了所有具体的打怪策略。
每个策略函数都接收 DmController 的实例和相关的事件对象作为参数。
"""


class BaseStrategy:
    """
    所有打怪策略的基类 (父类)，采用数据驱动的设计。

    本类的核心是 `run()` 方法，它定义了一个通用的打怪算法骨架。
    流程中需要的具体数值 (如坐标、颜色、怪物名等) 都从 config.ini 文件中读取。
    这使得本类成为一个高度可配置的“打怪引擎”。

    子类可以继承本类，并通过重写 `select_monster`、`normal_attack` 等
    基础操作方法，来定义不同的攻击节奏和方式。
    """
    def __init__(self, dm: DmController, stop_event, pause_event):
        self.dm = dm
        self.stop_event = stop_event
        self.pause_event = pause_event
        self._load_game_settings()

    def _load_game_settings(self):
        """从 config.ini 加载所有游戏相关的设置。"""
        s = settings
        gs = 'GameSettings'
        self.target_monster_names = s.get_list(gs, 'target_monster_names')
        self.monster_name_area = s.get_tuple_int(gs, 'monster_name_area')
        self.monster_name_color = s.get(gs, 'monster_name_color')

        self.monster_health_color = s.get(gs, 'monster_health_color')

        # 新增：动态血条定位相关配置
        self.health_bar_anchor_pic = s.get(
            gs, 'health_bar_anchor_pic', fallback='小手机.bmp')
        self.health_bar_offset = s.get_tuple_int(
            gs, 'health_bar_offset', fallback=(240, -42))
        self.health_bar_size = s.get_tuple_int(
            gs, 'health_bar_size', fallback=(129, 1))

        # 为死亡判断加载新的配置项
        self.death_anchor_pic = s.get(
            gs, 'death_anchor_pic', fallback='小手机.bmp'
        )
        self.death_check_offset = s.get_tuple_int(
            gs, 'death_check_offset', fallback=(240, -42)
        )
        self.death_status_color = s.get(
            gs, 'death_status_color', fallback='101410-000000'
        )
        self.monster_alive_status_color = s.get(
            gs, 'monster_alive_status_color', fallback='ff4d39-000000'
        )

        self.combat_map_name = s.get(gs, 'combat_map_name')
        self.map_name_area = s.get_tuple_int(gs, 'map_name_area')
        self.map_name_color = s.get(gs, 'map_name_color')

        self.player_health_point = s.get_tuple_int(gs, 'player_health_point')
        self.player_health_full_color = s.get(gs, 'player_health_full_color')
        self.player_mana_point = s.get_tuple_int(gs, 'player_mana_point')
        self.player_mana_full_color = s.get(gs, 'player_mana_full_color')
        self.health_potion_key = s.get(gs, 'health_potion_key')
        self.mana_potion_key = s.get(gs, 'mana_potion_key')

        # 怪物假死状态检测
        self.monster_health_stuck_check_enabled = s.get_boolean(
            gs, 'monster_health_stuck_check_enabled', fallback=True
        )
        self.monster_health_stuck_duration = s.get_int(
            gs, 'monster_health_stuck_duration', fallback=5
        )

        # --- 加载新的策略控制开关 ---
        self.check_map_enabled = s.get_boolean(
            gs, 'check_map_enabled', fallback=True)
        self.replenish_status_enabled = s.get_boolean(
            gs, 'replenish_status_enabled', fallback=True)
        self.target_monster_check_enabled = s.get_boolean(
            gs, 'target_monster_check_enabled', fallback=True)
        self.use_skills_enabled = s.get_boolean(
            gs, 'use_skills_enabled', fallback=True)

        # --- 加载专业级战斗判断设置 ---
        self.monster_ownership_check_enabled = s.get_boolean(
            gs, 'monster_ownership_check_enabled', fallback=True)
        self.monster_ownership_color = s.get(
            gs, 'monster_ownership_color', fallback="FFFFFF-000000")
        self.monster_ownership_area = s.get_tuple_int(
            gs, 'monster_ownership_area', fallback=(81, 81, 174, 101))

        self.target_lost_check_enabled = s.get_boolean(
            gs, 'target_lost_check_enabled', fallback=True)
        self.target_lost_pic = s.get(
            gs, 'target_lost_pic', fallback="小手机.bmp")

        self.force_attack_interval = s.get_int(
            gs, 'force_attack_interval', fallback=5)
        self.monster_alive_check_enabled = s.get_boolean(
            gs, 'monster_alive_check_enabled', fallback=True)

        # --- 加载防封随机化设置 ---
        hs = 'Humanization'
        self.random_delay_enabled = s.get_boolean(
            hs, 'random_delay_enabled', fallback=True)
        self.delay_range_short = s.get_tuple_float(
            hs, 'delay_range_short', fallback=(0.4, 0.7))
        self.delay_range_medium = s.get_tuple_float(
            hs, 'delay_range_medium', fallback=(0.8, 1.3))
        self.delay_range_long = s.get_tuple_float(
            hs, 'delay_range_long', fallback=(4.5, 6.0))

    def _random_sleep(self, delay_range):
        """根据配置执行随机延迟。"""
        if self.random_delay_enabled:
            min_delay, max_delay = delay_range
            time.sleep(random.uniform(min_delay, max_delay))
        else:
            # 如果禁用随机化，则使用范围的平均值作为固定延迟
            time.sleep(sum(delay_range) / 2)

    def select_monster(self):
        """【子类必须实现】选择一个怪物作为攻击目标。"""
        raise NotImplementedError

    def normal_attack(self):
        """【子类必须实现】执行一次普通攻击。"""
        raise NotImplementedError

    def use_skills(self):
        """【子类可选实现】使用一个或多个技能。"""
        pass

    def is_target_monster(self):
        """判断当前目标是否是需要攻击的怪物 (由配置驱动)。"""
        recognized_text = self.dm.ocr_ex(
            self.monster_name_area, self.monster_name_color, 0.9)
        if recognized_text:
            logging.info(f"识别到怪物名称: {recognized_text}")
            for name in self.target_monster_names:
                if name in recognized_text:
                    logging.info(f"确认为目标怪物: {name}")
                    return True
        logging.info("当前目标不是需要攻击的怪物。")
        return False

    def is_monster_dead(self):
        """
        通过查找定位图标并检查其相对偏移点的颜色来判断怪物是否死亡。
        所有参数均由配置文件驱动，增强了健壮性和可维护性。
        """
        # 步骤1: 查找定位图标
        x, y = self.dm.find_pic(
            0, 0, 2000, 2000, self.death_anchor_pic, "000000", 0.9, 0
        )

        # 步骤2: 处理找不到图标的情况
        if x == -1 or y == -1:
            logging.warning(
                f"怪物死亡判断: 未找到定位图标 '{self.death_anchor_pic}'。"
                " 无法确定怪物状态，暂时判断为存活以继续攻击。"
            )
            return False

        # 步骤3: 计算要检查的颜色点的坐标
        check_x = x + self.death_check_offset[0]
        check_y = y + self.death_check_offset[1]

        # 步骤4: 比较颜色
        is_dead = self.dm.cmp_color(
            check_x, check_y, self.death_status_color, 0.9
        ) == 0

        # 步骤5: 记录日志并返回结果
        if is_dead:
            logging.info(
                f"怪物死亡判断: 在({x},{y})找到图标, "
                f"相对点({check_x},{check_y})颜色匹配，判断为已死亡。"
            )
            return True
        else:
            # 为了方便调试，记录下实际颜色
            actual_color = self.dm.get_color(check_x, check_y)
            logging.info(
                f"怪物死亡判断: 在({x},{y})找到图标, "
                f"但相对点({check_x},{check_y})颜色不匹配 "
                f"(期望: {self.death_status_color}, 实际: {actual_color})，"
                "判断为存活。"
            )
            return False

    def is_monster_alive(self):
        """
        通过查找定位图标并检查其相对偏移点的颜色来判断怪物是否存活。
        与 is_monster_dead 类似，但检查的是存活状态的颜色。
        """
        x, y = self.dm.find_pic(
            0, 0, 2000, 2000, self.death_anchor_pic, "000000", 0.9, 0
        )

        if x == -1 or y == -1:
            logging.warning(
                f"怪物存活判断: 未找到定位图标 '{self.death_anchor_pic}'。"
                " 无法确定怪物状态，暂时判断为存活。"
            )
            return True  # 如果找不到图标，暂时判断为存活

        check_x = x + self.death_check_offset[0]
        check_y = y + self.death_check_offset[1]

        is_alive = self.dm.cmp_color(
            check_x, check_y, self.monster_alive_status_color, 0.9
        ) == 0

        if is_alive:
            logging.info(
                f"怪物存活判断: 在({x},{y})找到图标, "
                f"相对点({check_x},{check_y})颜色匹配，判断为存活。"
            )
            return True
        else:
            actual_color = self.dm.get_color(check_x, check_y)
            logging.info(
                f"怪物存活判断: 在({x},{y})找到图标, "
                f"但相对点({check_x},{check_y})颜色不匹配 "
                f"(期望: {self.monster_alive_status_color}, 实际: {actual_color})，"
                "判断为已死亡。"
            )
            return False

    def is_in_combat_map(self):
        """判断是否在打怪地图 (由配置驱动)。"""
        recognized_text = self.dm.ocr_ex(
            self.map_name_area, self.map_name_color, 0.9)
        if self.combat_map_name in recognized_text:
            logging.info(f"当前在地图: {recognized_text}")
            return True
        logging.warning(
            f"当前不在指定地图({self.combat_map_name})。识别到的地图: {recognized_text}")
        return False

    def check_and_replenish_status(self):
        """检查并补充状态 (由配置驱动)。"""

        # 检查血量
        health_color = self.dm.get_color(
            self.player_health_point[0], self.player_health_point[1])
        if health_color.lower() != self.player_health_full_color.lower():
            self.dm.key_press_str(self.health_potion_key)
            logging.info(f"血量不足，按下 '{self.health_potion_key}' 补充。")
            time.sleep(0.5)

        # 检查蓝量
        mana_color = self.dm.get_color(
            self.player_mana_point[0], self.player_mana_point[1])
        if mana_color.lower() != self.player_mana_full_color.lower():
            self.dm.key_press_str(self.mana_potion_key)
            logging.info(f"蓝量不足，按下 '{self.mana_potion_key}' 补充。")
            time.sleep(0.5)

    def get_monster_health(self):
        """
        获取怪物血量百分比。
        通过查找基准图标动态定位血条区域，然后计算血量。
        """
        logging.debug("--- 开始计算怪物血量 (动态区域) ---")

        # 1. 查找基准图标
        x, y = self.dm.find_pic(
            0, 0, 2000, 2000, self.health_bar_anchor_pic, "000000", 0.9, 0)

        if x == -1 or y == -1:
            logging.debug(f"未找到基准图标 '{self.health_bar_anchor_pic}'，无法定位血条。")
            return 0
        
        logging.debug(f"找到基准图标 '{self.health_bar_anchor_pic}' at ({x}, {y})")

        # 2. 根据偏移和尺寸计算血条的精确搜索区域
        x1 = x + self.health_bar_offset[0]
        y1 = y + self.health_bar_offset[1]
        x2 = x1 + self.health_bar_size[0]
        y2 = y1 + self.health_bar_size[1]
        
        health_bar_area = (x1, y1, x2, y2)
        logging.debug(f"动态计算出的血条搜索区域为: {health_bar_area}")

        # 3. 在动态计算出的区域内查找血条颜色
        coords = self.dm.find_color_ex(
            x1, y1, x2, y2, self.monster_health_color, 0.9, 0)
        logging.debug(f"find_color_ex 返回坐标: {coords}")

        if not coords:
            logging.debug("在动态区域内未找到血条颜色，返回血量 0%。")
            return 0

        # 4. 解析坐标并计算血量百分比
        # --- 最终修正坐标解析逻辑 ---
        # find_color_ex 返回格式为 "x1,x2,x3...|y1,y2,y3..."
        # 我们只需要处理'|'之前的部分
        x_coords_str = coords.split('|')[0]
        
        x_coords = [
            int(x) for x in x_coords_str.split(',') if x
        ]

        if not x_coords:
            logging.debug("在坐标字符串中未能解析出有效的X坐标，返回血量 0%。")
            return 0

        first_x = min(x_coords)
        last_x = max(x_coords)
        logging.debug(f"计算出的血条最左侧X坐标: {first_x}, 最右侧X坐标: {last_x}")

        # 使用最严格的物理定义计算当前像素宽度
        current_width = last_x - first_x + 1
        logging.debug(f"计算出的当前血条像素宽度: {current_width}")

        total_width = self.health_bar_size[0]
        logging.debug(f"配置的血条总宽度 (total_width): {total_width}")

        if total_width <= 0:
            logging.warning("血条总宽度配置错误，无法计算百分比，返回 0%。")
            return 0
        # 血量百分比计算
        health_percentage = (current_width / total_width) * 100
        logging.debug(f"最终计算出的血量百分比: {health_percentage:.2f}%")
        logging.debug("--- 结束计算怪物血量 ---")
        return health_percentage

    def is_monster_owned(self):
        """【待实现】判断怪物归属，防止攻击不属于自己的怪物。"""
        # 默认返回True，表示怪物可攻击，需要后续实现具体逻辑
        return True

    def is_target_lost(self):
        """【待实现】判断目标是否丢失（如：选中了玩家）。"""
        # 默认返回False，表示目标未丢失，需要后续实现具体逻辑
        return False

    def run(self):
        """
        执行完整的智能打怪循环 (模板方法)。
        定义了所有策略通用的算法骨架。
        """
        logging.info("启动高级打怪策略...")
        while not self.stop_event.is_set():
            self.pause_event.wait()
            if self.stop_event.is_set():
                break

            # 步骤1: 判断是否在打怪地图 (如果开关开启)
            if self.check_map_enabled and not self.is_in_combat_map():
                self._random_sleep(self.delay_range_long)
                continue

            # 步骤2: 检查并补充状态 (如果开关开启)
            if self.replenish_status_enabled:
                self.check_and_replenish_status()

            # 步骤3: 选择怪物
            logging.info("开始选择怪物...")
            self.select_monster()
            self._random_sleep(self.delay_range_short)

            # 步骤4: 判断是否是目标怪物 (如果开关开启)
            if self.target_monster_check_enabled and \
               not self.is_target_monster():
                logging.info("非目标怪物，重新选择。")
                self._random_sleep(self.delay_range_medium)
                continue

            # 步骤5: 判断怪物归属 (如果开关开启)
            if self.monster_ownership_check_enabled and \
               not self.is_monster_owned():
                logging.warning("怪物不属于自己，重新选择。")
                self._random_sleep(self.delay_range_medium)
                continue

            # 步骤5.5: 备用检查，判断怪物是否存活
            # 仅当主要检查(目标、归属)被禁用，且此项检查本身被启用时执行
            should_run_backup_check = (
                self.monster_alive_check_enabled and
                not self.target_monster_check_enabled and
                not self.monster_ownership_check_enabled
            )
            if should_run_backup_check:
                if not self.is_monster_alive():
                    logging.info("备用检查: 怪物已死亡或未存活，重新选择。")
                    self._random_sleep(self.delay_range_medium)
                    continue

            logging.info("锁定目标，开始攻击...")

            # 步骤6: 攻击循环
            self.normal_attack()  # 首先发起一次攻击
            attack_start_time = time.time()
            last_force_attack_time = attack_start_time
            last_health = self.get_monster_health()

            while not self.stop_event.is_set():
                self.pause_event.wait()
                if self.stop_event.is_set():
                    break

                # --- 战斗循环内的逻辑 (已优化顺序) ---

                # 1. 使用技能
                if self.use_skills_enabled:
                    self.use_skills()

                # 2. 检查怪物是否死亡
                current_health = self.get_monster_health()
                if self.is_monster_dead():
                    logging.info("怪物已死亡。")
                    self._random_sleep(self.delay_range_medium)  # 捡物时间
                    break

                # 3. 检查目标是否丢失
                if self.target_lost_check_enabled and self.is_target_lost():
                    logging.warning("目标丢失 (可能选中玩家)，停止攻击并重新选择。")
                    break

                # 4. 监控怪物血量是否卡住 (假死)
                if self.monster_health_stuck_check_enabled:
                    time_since_attack = time.time() - attack_start_time
                    if time_since_attack > self.monster_health_stuck_duration:
                        if abs(current_health - last_health) < 1:
                            logging.warning("怪物血量长时间未变，可能卡住，重新选择目标。")
                            break
                        else:
                            attack_start_time = time.time()
                            last_health = current_health

                # 5. 强制普攻，防止脱战
                time_since_attack = time.time() - last_force_attack_time
                if time_since_attack > self.force_attack_interval:
                    logging.info(
                        f"超过 {self.force_attack_interval} 秒未攻击，执行强制普攻。")
                    self.normal_attack()
                    last_force_attack_time = time.time()

                # 6. 攻击中也要检查状态 (如果开关开启)
                if self.replenish_status_enabled:
                    self.check_and_replenish_status()

                # 7. 循环间隔
                self._random_sleep(self.delay_range_medium)


class KillAndSwitchStrategy(BaseStrategy):
    """
    策略一：打死换怪。
    本策略继承了 BaseStrategy 的通用打怪引擎和配置。
    它只需要实现最基础的“选怪”和“攻击”方式即可。
    """
    def select_monster(self):
        """选择怪物：按下数字键 2"""
        logging.info("选择怪物: 按下 2 键")
        self.dm.key_press('50')

    def normal_attack(self):
        """普通攻击：按下数字键 1"""
        logging.info("普通攻击: 按下 1 键")
        self.dm.key_press('49')


class SimplePullStrategy(BaseStrategy):
    """策略二：简单拉怪"""
    def run(self):
        logging.info("执行策略：简单拉怪 (循环按键 2 和 1)")
        while not self.stop_event.is_set():
            self.pause_event.wait()
            if self.stop_event.is_set():
                break

            # 按下 '2' 键
            logging.info("按下按键: 2")
            self.dm.key_press('50')  # '50' 是数字键 '2' 的虚拟键码
            self._random_sleep(self.delay_range_short)

            if self.stop_event.is_set():
                break
            self.pause_event.wait()
            if self.stop_event.is_set():
                break

            # 按下 '1' 键
            logging.info("按下按键: 1")
            self.dm.key_press('49')  # '49' 是数字键 '1' 的虚拟键码
            self._random_sleep(self.delay_range_short)


class AssistCaptainStrategy(BaseStrategy):
    """策略三：协助队长"""
    def run(self):
        logging.info("执行策略：协助队长")
        self.dm.key_press(0x72)  # F3
        time.sleep(1)


class EmeiHealStrategy(BaseStrategy):
    """策略四：峨眉加血"""
    def run(self):
        logging.info("执行策略：峨眉加血")
        self.dm.key_press(0x73)  # F4
        time.sleep(1)


# 关键部分：策略映射字典
# 这个字典将整数ID与具体的策略类关联起来。
# monster_killer.py 会使用这个字典来根据从配置文件中读取的 attack_mode ID，
# 动态地选择并创建正确的策略类实例。
# 这种设计使得添加新策略变得非常简单：
# 1. 创建一个新的策略类，继承自 BaseStrategy。
# 2. 在下方字典中添加一个新的ID和类的映射。
# 3. 在UI (main_window.py) 的下拉框中添加相应的选项。
ATTACK_STRATEGIES = {
    1: KillAndSwitchStrategy,    # 模式1: 打死换怪
    2: SimplePullStrategy,       # 模式2: 简单拉怪
    3: AssistCaptainStrategy,    # 模式3: 协助队长
    4: EmeiHealStrategy,         # 模式4: 峨眉加血
}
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
        """
        根据配置执行随机延迟 (使用正态分布以更好地模拟人类行为)。
        delay_range (min, max) 被用来计算分布的平均值和标准差。
        """
        min_delay, max_delay = delay_range
        mu = (min_delay + max_delay) / 2  # 平均值
        
        if self.random_delay_enabled:
            # 标准差，设为范围跨度的1/4，使约95%的值落在范围内
            sigma = (max_delay - min_delay) / 4
            # 确保sigma不是0，避免错误
            if sigma > 0:
                delay = random.normalvariate(mu, sigma)
                # 防止延迟过小或为负数
                final_delay = max(min_delay / 2, delay)
                time.sleep(final_delay)
            else:
                time.sleep(mu)  # 如果范围无效，则使用平均值
        else:
            # 如果禁用随机化，则使用范围的平均值作为固定延迟
            time.sleep(mu)

    def _get_next_random_interval(
            self, base_interval, sigma_factor=0.25, min_interval=1,
            max_interval=None):
        """
        根据基准间隔，使用正态分布计算下一个随机间隔 (终极形态)。
        :param base_interval: 间隔的平均值 (mu)
        :param sigma_factor: 标准差系数，控制随机离散程度
        :param min_interval: 随机结果的最小下限保护值
        :param max_interval: (可选) 随机结果的最大上限保护值
        :return: 计算出的随机间隔时间（秒）
        """
        mu = base_interval
        sigma = mu * sigma_factor
        # 确保sigma有效，避免random.normalvariate错误
        if sigma <= 0:
            return mu
        
        # 生成正态分布的随机数
        delay = random.normalvariate(mu, sigma)
        
        # 应用下限保护
        delay = max(min_interval, delay)
        
        # 如果提供了上限，则应用上限保护
        if max_interval is not None:
            delay = min(delay, max_interval)
            
        return delay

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

    def _get_single_bar_health(self, base_x, base_y, y_offset=0):
        """
        计算单条血条的血量百分比。
        :param base_x: 基准图标的X坐标
        :param base_y: 基准图标的Y坐标
        :param y_offset: 当前血条相对于基准偏移的Y轴额外偏移量
        :return: 单条血条的血量百分比 (0-100)
        """
        # 2. 根据偏移和尺寸计算血条的精确搜索区域
        x1 = base_x + self.health_bar_offset[0]
        y1 = base_y + self.health_bar_offset[1] + y_offset
        x2 = x1 + self.health_bar_size[0]
        y2 = y1 + self.health_bar_size[1]

        logging.debug(
            f"计算单条血条，Y偏移: {y_offset}, 搜索区域: ({x1}, {y1}, {x2}, {y2})")

        # 3. 在动态计算出的区域内查找血条颜色
        coords = self.dm.find_color_ex(
            x1, y1, x2, y2, self.monster_health_color, 0.9, 0)

        if not coords:
            logging.debug(f"在Y偏移 {y_offset} 处未找到血条颜色，返回血量 0%。")
            return 0

        # 4. 解析坐标并计算血量百分比
        x_coords_str = coords.split('|')[0]
        x_coords = [int(c) for c in x_coords_str.split(',') if c]

        if not x_coords:
            logging.debug(f"在Y偏移 {y_offset} 处未能解析出有效的X坐标，返回血量 0%。")
            return 0

        first_x = min(x_coords)
        last_x = max(x_coords)
        current_width = last_x - first_x + 1
        total_width = self.health_bar_size[0]

        if total_width <= 0:
            return 0
            
        health_percentage = (current_width / total_width) * 100
        logging.debug(f"Y偏移 {y_offset} 处计算出的血量: {health_percentage:.2f}%")
        return health_percentage

    def get_monster_health(self):
        """
        获取怪物总血量百分比。
        支持单血条和多血条（最多3条）的怪物。
        """
        logging.debug("--- 开始计算怪物总血量 ---")

        # 1. 查找基准图标
        base_x, base_y = self.dm.find_pic(
            0, 0, 2000, 2000, self.health_bar_anchor_pic, "000000", 0.9, 0)

        if base_x == -1 or base_y == -1:
            logging.debug(
                f"未找到基准图标 '{self.health_bar_anchor_pic}'，无法定位血条。")
            return 0
        
        logging.debug(
            f"找到基准图标 '{self.health_bar_anchor_pic}' at ({base_x}, {base_y})")

        # Y轴相对偏移量，根据用户反馈，消耗顺序是从下往上（偏移大的先消失）
        # 所以我们将列表反转，从偏移量最大的开始检查
        y_offsets = getattr(self, 'health_bar_y_offsets', [0, 6, 12])
        y_offsets.sort(reverse=True)  # [12, 6, 0] or [6, 0] etc.

        num_bars = len(y_offsets)
        
        # 从下往上（偏移从大到小）检查每一根血条
        for i, offset in enumerate(y_offsets):
            health = self._get_single_bar_health(base_x, base_y, offset)
            
            # 只要找到一根有血的血条，就可以计算总血量并返回
            if health > 0:
                # `remaining_bars` 代表包括当前这根在内，还有几根满血条
                # 例如，3根血条时，检查到最下面一根(i=0)，则总血量是 200 + 当前血量
                # 检查到中间一根(i=1)，则总血量是 100 + 当前血量
                remaining_bars = num_bars - 1 - i
                total_health = (remaining_bars * 100) + health
                
                logging.debug(
                    f"在偏移 {offset} 找到血量 {health:.2f}%。 "
                    f"剩余血条数: {remaining_bars}。 "
                    f"总血量: {total_health:.2f}%"
                )
                logging.debug("--- 结束计算怪物血量 ---")
                return total_health

        # 如果所有配置的血条都找不到颜色（血量为0），则返回0
        logging.debug("所有配置的血条偏移处均未找到血量，返回 0%。")
        logging.debug("--- 结束计算怪物血量 ---")
        return 0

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
        consecutive_selection_fails = 0  # 初始化连续选怪失败计数器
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

            # 步骤3: 选择怪物 (加入了动态延迟和封顶值)
            if consecutive_selection_fails > 0:
                # --- 终极人性化：模拟情绪状态的行为模式 ---
                max_fails_threshold = 10
                patience_threshold = 3
                
                # 状态判断
                if consecutive_selection_fails >= max_fails_threshold:
                    # 状态: 分心 (达到上限)
                    logging.info(
                        f"连续选怪失败达到上限 {max_fails_threshold}，进入“分心”模式...")
                    self._random_sleep(self.delay_range_long)
                elif consecutive_selection_fails > patience_threshold:
                    # 状态: 烦躁 (失去耐心)
                    # 有 15% 的几率出现“反常”的快速尝试
                    if random.random() < 0.15:
                        logging.info("“烦躁”状态下出现反常的快速尝试...")
                        self._random_sleep(self.delay_range_short)
                    else:
                        # 大部分情况下，执行二次随机延迟
                        growth_factor = random.uniform(0.4, 0.8)
                        mu = consecutive_selection_fails * growth_factor
                        final_delay = self._get_next_random_interval(
                            mu, sigma_factor=0.4, min_interval=0.8)
                        logging.info(
                            f"“烦躁”状态 (失败{consecutive_selection_fails}次)，"
                            f"动态延迟 {final_delay:.2f} 秒。")
                        time.sleep(final_delay)
                else:
                    # 状态: 耐心 (刚开始失败)
                    logging.info(
                        f"“耐心”状态 (失败{consecutive_selection_fails}次)，"
                        "执行短时随机延迟。")
                    self._random_sleep(self.delay_range_short)

            logging.info("开始选择怪物...")
            self.select_monster()
            self._random_sleep(self.delay_range_short)

            # 步骤4: 判断是否是目标怪物 (如果开关开启)
            if self.target_monster_check_enabled and \
               not self.is_target_monster():
                logging.info("非目标怪物，重新选择。")
                self._random_sleep(self.delay_range_medium)
                consecutive_selection_fails += 1
                continue

            # 步骤5: 判断怪物归属 (如果开关开启)
            if self.monster_ownership_check_enabled and \
               not self.is_monster_owned():
                logging.warning("怪物不属于自己，重新选择。")
                self._random_sleep(self.delay_range_medium)
                consecutive_selection_fails += 1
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
                    consecutive_selection_fails += 1
                    continue
            
            # 如果所有检查都通过，说明成功选中目标，清零失败计数器
            consecutive_selection_fails = 0
            logging.info("锁定目标，开始攻击...")

            # 步骤6: 攻击循环
            self.normal_attack()  # 首先发起一次攻击
            attack_start_time = time.time()
            last_force_attack_time = attack_start_time
            last_health = self.get_monster_health()

            # 初始化第一次强制攻击的随机间隔
            next_force_attack_interval = self._get_next_random_interval(
                self.force_attack_interval)
            
            # 初始化死亡检查计时器
            last_death_check_time = time.time()
            # 定义死亡检查的最小间隔（秒），可以设为一个常量或后续加入配置
            DEATH_CHECK_INTERVAL = 1.5

            logging.info("锁定目标，循环攻击开始...")
            while not self.stop_event.is_set():
                self.pause_event.wait()
                if self.stop_event.is_set():
                    break

                # --- 战斗循环内的逻辑 (已优化顺序) ---

                # 1. 使用技能
                if self.use_skills_enabled:
                    self.use_skills()

                # 2. 检查怪物是否死亡 (已加入时间节流阀)
                time_since_check = time.time() - last_death_check_time
                if time_since_check > DEATH_CHECK_INTERVAL:
                    if self.is_monster_dead():
                        logging.info("怪物已死亡。")
                        self._random_sleep(self.delay_range_medium)  # 捡物时间
                        break
                    # 仅在未死亡时更新计时器，以确保死亡后能跳出
                    last_death_check_time = time.time()

                # 3. 检查目标是否丢失
                if self.target_lost_check_enabled and self.is_target_lost():
                    logging.warning("目标丢失 (可能选中玩家)，停止攻击并重新选择。")
                    break

                # 4. 监控怪物血量是否卡住 (假死) - 优化后
                if self.monster_health_stuck_check_enabled:
                    time_since_check = time.time() - attack_start_time
                    if time_since_check > self.monster_health_stuck_duration:
                        log_msg = (f"超过 {self.monster_health_stuck_duration}s，"
                                   "开始检查血量是否卡住...")
                        logging.debug(log_msg)
                        current_health = self.get_monster_health()
                        if abs(current_health - last_health) < 1:
                            logging.warning("怪物血量长时间未变，可能卡住，重新选择目标。")
                            break
                        else:
                            # 血量有变化，重置计时器和基准血量
                            log_msg = (f"血量从 {last_health:.2f}% 变为 "
                                       f"{current_health:.2f}%，重置计时器。")
                            logging.debug(log_msg)
                            attack_start_time = time.time()
                            last_health = current_health

                # 5. 强制普攻，防止脱战 (已加入随机化)
                time_since_last_force_attack = (time.time() -
                                                last_force_attack_time)
                if time_since_last_force_attack > next_force_attack_interval:
                    logging.info(
                        f"超过 {next_force_attack_interval:.2f} 秒未攻击，执行强制普攻。")
                    self.normal_attack()
                    last_force_attack_time = time.time()
                    # 计算下一次强制攻击的随机间隔
                    next_force_attack_interval = \
                        self._get_next_random_interval(
                            self.force_attack_interval)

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
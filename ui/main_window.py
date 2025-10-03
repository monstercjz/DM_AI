import tkinter as tk
from tkinter import ttk, scrolledtext
import logging
from config.config import settings
from core.dm_control import DmController
from bot.monster_killer import MonsterKillerBot
from bot.strategies import ATTACK_STRATEGIES
from tests.test_icon_click import MonsterHealthTest  # 导入测试单元

# 自定义日志Handler，将日志记录发送到GUI队列


class QueueLogHandler(logging.Handler):
    def __init__(self, log_queue):
        super().__init__()
        self.log_queue = log_queue

    def emit(self, record):
        self.log_queue.append(self.format(record))


class MainWindow(tk.Frame):
    def __init__(self, master, dm_controller: DmController,
                 bot: MonsterKillerBot):
        super().__init__(master)
        self.master = master
        self.dm = dm_controller
        self.bot = bot
        self.windows_info = []
        self.log_queue = []

        self.master.title("大漠插件高级打怪脚本")
        self.master.geometry("600x700")
        self.pack(padx=10, pady=10, fill="both", expand=True)

        self.create_widgets()
        self.configure_logging()
        
        self.populate_windows()
        self.after(100, self._update_log)

    def create_widgets(self):
        # --- 窗口选择 ---
        selection_frame = ttk.LabelFrame(self, text="1. 选择目标窗口")
        selection_frame.pack(fill="x", pady=5)
        self.window_combobox = ttk.Combobox(
            selection_frame, width=50, state="readonly")
        self.window_combobox.pack(
            side=tk.LEFT, padx=5, pady=5, expand=True, fill="x")
        self.refresh_button = ttk.Button(
            selection_frame, text="刷新窗口", command=self.populate_windows)
        self.refresh_button.pack(side=tk.LEFT, padx=5, pady=5)

        # --- 绑定模式 ---
        mode_frame = ttk.LabelFrame(self, text="2. 绑定模式 (大漠插件参数)")
        mode_frame.pack(fill="x", pady=5)
        self.bind_options = {
            "display": {
                "normal": "normal", "gdi": "gdi", "gdi2": "gdi2", "dx2": "dx2",
                "dx3": "dx3", "dx": "dx"},
            "mouse": {
                "normal": "normal", "windows": "windows",
                "windows2": "windows2", "windows3": "windows3",
                "dx": "dx", "dx2": "dx2"},
            "keypad": {
                "normal": "normal", "windows": "windows", "dx": "dx"},
            "mode": {
                "推荐模式(0)": 0, "备用模式(2)": 2, "超级绑定模式(101)": 101,
                "超级绑定备用模式(103)": 103, "驱动模式(11)": 11, "驱动模式(13)": 13}
        }
        self.mode_combos = {}
        for i, (name, options) in enumerate(self.bind_options.items()):
            ttk.Label(mode_frame, text=f"{name.capitalize()}:").grid(
                row=i, column=0, padx=5, pady=2, sticky="w")
            combo = ttk.Combobox(
                mode_frame, values=list(options.keys()),
                width=15, state="readonly")
            combo.grid(row=i, column=1, padx=5, pady=2, sticky="ew")
            # 从配置加载并设置默认值
            default_value = settings.get('Bind', name, fallback=None)
            if default_value:
                # 如果ini里存的是值(如gdi),需要反向找到key(如gdi)
                # 如果ini里存的是key(如推荐),可以直接用
                if default_value in options:
                    combo.set(default_value)
                else:
                    # 查找值对应的键
                    for key, val in options.items():
                        if str(val) == default_value:
                            combo.set(key)
                            break
            else:  # 如果配置不存在，则使用硬编码的默认值
                if name == "display":
                    combo.set("gdi")
                elif name in ["mouse", "keypad"]:
                    combo.set("windows")
                elif name == "mode":
                    combo.set("推荐")

            self.mode_combos[name] = combo

        # --- 攻击模式 ---
        attack_frame = ttk.LabelFrame(self, text="3. 攻击模式")
        attack_frame.pack(fill="x", pady=5)
        # 步骤A: 定义UI中的攻击模式选项。
        # 这个字典将显示在下拉框中的模式名称映射到唯一的整数ID。
        # 这个ID是连接UI选择和后端策略实现的关键。
        self.attack_modes = {
            "打死换怪": 1,
            "简单拉怪": 2,
            "协助队长": 3,
            "峨眉加血": 4,
        }
        ttk.Label(attack_frame, text="选择策略:").pack(
            side=tk.LEFT, padx=5, pady=5)
        
        # 创建攻击模式选择的下拉框
        self.attack_combo = ttk.Combobox(
            attack_frame, values=list(self.attack_modes.keys()),
            state="readonly")
        self.attack_combo.pack(
            side=tk.LEFT, padx=5, pady=5, expand=True, fill="x")
        
        # 步骤B: 从配置文件加载并设置默认的攻击模式。
        # 当程序启动时，它会读取上一次保存的 'attack_mode' 值，
        # 并在下拉框中显示对应的模式名称。
        default_mode_val = settings.get_int('Bot', 'attack_mode', fallback=1)
        for name, val in self.attack_modes.items():
            if val == default_mode_val:
                self.attack_combo.set(name)
                break

        # --- 控制 ---
        control_frame = ttk.LabelFrame(self, text="4. 控制")
        control_frame.pack(fill="x", pady=5)

        self.bind_button = ttk.Button(
            control_frame, text="1. 绑定窗口", command=self._on_bind)
        self.bind_button.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

        self.start_button = ttk.Button(
            control_frame, text="2. 开始任务",
            command=self._on_start, state=tk.DISABLED)
        self.start_button.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        self.pause_button = ttk.Button(
            control_frame, text="3. 暂停任务",
            command=self._on_pause, state=tk.DISABLED)
        self.pause_button.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

        self.resume_button = ttk.Button(
            control_frame, text="恢复任务",
            command=self._on_resume, state=tk.DISABLED)
        self.resume_button.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        self.stop_button = ttk.Button(
            control_frame, text="4. 停止任务",
            command=self._on_stop, state=tk.DISABLED)
        self.stop_button.grid(row=2, column=0, padx=5, pady=5, sticky="ew")

        self.unbind_button = ttk.Button(
            control_frame, text="5. 解绑窗口",
            command=self._on_unbind, state=tk.DISABLED)
        self.unbind_button.grid(row=2, column=1, padx=5, pady=5, sticky="ew")

        control_frame.columnconfigure((0, 1), weight=1)

        # --- 测试功能 ---
        test_frame = ttk.LabelFrame(self, text="5. 测试功能")
        test_frame.pack(fill="x", pady=5)
        self.test_icon_click_button = ttk.Button(
            test_frame, text="测试图标点击", command=self._on_test_icon_click)
        self.test_icon_click_button.pack(padx=5, pady=5, fill="x")

        # --- 日志 ---
        log_frame = ttk.LabelFrame(self, text="6. 日志输出")
        log_frame.pack(fill="both", expand=True, pady=5)
        self.log_text = scrolledtext.ScrolledText(
            log_frame, wrap=tk.WORD, height=15)
        self.log_text.pack(fill="both", expand=True, padx=5, pady=5)
        self.log_text.config(state=tk.DISABLED)

    def configure_logging(self):
        """配置日志系统，将日志重定向到GUI。"""
        log_handler = QueueLogHandler(self.log_queue)
        log_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s')
        log_handler.setFormatter(log_formatter)
        
        # 获取根logger并添加我们的handler
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)
        root_logger.addHandler(log_handler)

    def _update_log(self):
        """从队列更新日志文本框。"""
        while self.log_queue:
            message = self.log_queue.pop(0)
            self.log_text.config(state=tk.NORMAL)
            self.log_text.insert(tk.END, message + '\n')
            self.log_text.see(tk.END)
            self.log_text.config(state=tk.DISABLED)
        self.after(100, self._update_log)

    def populate_windows(self):
        """刷新窗口列表。"""
        logging.info("正在刷新窗口列表...")
        self.windows_info = self.dm.get_window_list()
        window_titles = [title for _, title in self.windows_info]
        self.window_combobox['values'] = window_titles
        if window_titles:
            self.window_combobox.current(0)
        logging.info(f"找到 {len(self.windows_info)} 个窗口。")

    def _on_bind(self):
        selected_title = self.window_combobox.get()
        if not selected_title:
            logging.warning("请选择一个窗口。")
            return

        selected_hwnd = next((
            hwnd for hwnd, title in self.windows_info
            if title == selected_title), 0)
        if selected_hwnd == 0:
            logging.error("未找到匹配的窗口句柄。")
            return

        pid, name = self.dm.get_window_process_info(selected_hwnd)
        logging.info(
            f"尝试绑定窗口 '{selected_title}' (HWND: {selected_hwnd}, "
            f"PID: {pid}, 进程名: {name})")

        selected_modes = {
            name: self.bind_options[name][combo.get()]
            for name, combo in self.mode_combos.items()}
        
        # 先激活窗口
        if self.dm.set_window_state(selected_hwnd, 1):  # 1表示激活窗口
            logging.info(f"窗口 '{selected_title}' 已激活。")
        else:
            logging.warning(f"窗口 '{selected_title}' 激活失败。")

        if self.dm.bind_window(selected_hwnd, **selected_modes):
            logging.info(f"窗口 '{selected_title}' 绑定成功！")
            # 保存当前成功的绑定配置
            for name, value in selected_modes.items():
                settings.set('Bind', name, value)
            settings.save()
            logging.info("当前绑定配置已保存。")
            self.toggle_controls(is_bound=True, is_running=False)
        else:
            logging.error(f"窗口 '{selected_title}' 绑定失败。")

    def _on_start(self):
        # 步骤C: 当用户点击“开始任务”按钮时，执行此方法。
        
        # 从下拉框获取用户当前选择的模式名称，例如 "打死换怪"。
        selected_mode_name = self.attack_combo.get()
        if selected_mode_name:
            # 使用 self.attack_modes 字典，将模式名称转换为对应的ID，例如 1。
            selected_mode_val = self.attack_modes[selected_mode_name]
            
            # 步骤D: 将选择的模式ID保存到配置文件 (config.ini) 中。
            # 这样，下次程序启动时，就会加载这个模式作为默认选项。
            settings.set('Bot', 'attack_mode', selected_mode_val)
            settings.save()
            logging.info(f"攻击模式 '{selected_mode_name}' 已保存。")
            
            # 步骤E: 更新机器人实例 (MonsterKillerBot) 的内部状态。
            # 1. 更新 attack_mode 属性为新的ID。
            self.bot.attack_mode = selected_mode_val
            # 2. 根据新的ID，从 strategies.py 的 ATTACK_STRATEGIES 字典中获取对应的策略类。
            #    这是实现动态策略切换的核心。
            self.bot.strategy_class = ATTACK_STRATEGIES.get(selected_mode_val)

        # 启动机器人后台线程
        self.bot.start()
        self.toggle_controls(is_bound=True, is_running=True)

    def _on_pause(self):
        self.bot.pause()
        self.toggle_pause_controls(is_paused=True)

    def _on_resume(self):
        self.bot.resume()
        self.toggle_pause_controls(is_paused=False)

    def _on_stop(self):
        self.bot.stop()
        self.toggle_controls(is_bound=True, is_running=False)

    def _on_unbind(self):
        logging.info("尝试停止机器人并解绑窗口...")
        self._on_stop()  # 确保任务已停止
        if self.dm.unbind_window():
            logging.info("窗口解绑成功。")
            self.toggle_controls(is_bound=False, is_running=False)
        else:
            logging.warning("窗口解绑失败。")

    def toggle_controls(self, is_bound: bool, is_running: bool):
        """统一管理所有控制按钮的状态。"""
        # --- 绑定相关按钮 ---
        # 如果已绑定或任务在运行，则禁用绑定功能
        can_bind = not is_bound and not is_running
        bind_related_state = tk.NORMAL if can_bind else tk.DISABLED
        self.bind_button.config(state=bind_related_state)
        self.window_combobox.config(state=bind_related_state)
        self.refresh_button.config(state=bind_related_state)
        for combo in self.mode_combos.values():
            combo.config(state=bind_related_state)

        # --- 任务控制按钮 ---
        # 仅当已绑定且未运行时，才能开始
        start_state = tk.NORMAL if is_bound and not is_running else tk.DISABLED
        self.start_button.config(state=start_state)

        # 仅当任务正在运行时，才能停止
        stop_state = tk.NORMAL if is_running else tk.DISABLED
        self.stop_button.config(state=stop_state)

        # 仅当任务正在运行时，才能暂停
        self.pause_button.config(state=stop_state)
        # 恢复按钮在非运行状态下总是禁用
        if not is_running:
            self.resume_button.config(state=tk.DISABLED)

        # --- 解绑按钮 ---
        # 仅当已绑定且未运行时，才能解绑
        can_unbind = is_bound and not is_running
        unbind_state = tk.NORMAL if can_unbind else tk.DISABLED
        self.unbind_button.config(state=unbind_state)

        # --- 攻击模式下拉框 ---
        # 仅当已绑定且未运行时，才能更改
        can_change_attack = is_bound and not is_running
        attack_combo_state = tk.NORMAL if can_change_attack else tk.DISABLED
        self.attack_combo.config(state=attack_combo_state)

    def toggle_pause_controls(self, is_paused: bool):
        """切换暂停/恢复相关的控件状态。"""
        pause_state = tk.DISABLED if is_paused else tk.NORMAL
        resume_state = tk.NORMAL if is_paused else tk.DISABLED
        self.pause_button.config(state=pause_state)
        self.resume_button.config(state=resume_state)
        # 任务暂停时，不允许切换攻击模式
        self.attack_combo.config(state=tk.DISABLED if is_paused else tk.NORMAL)

    def on_closing(self):
        """处理窗口关闭事件。"""
        logging.info("窗口关闭，正在解绑并退出...")
        self.bot.stop()
        self.dm.unbind_window()
        self.master.destroy()

    def _on_test_icon_click(self):
        """执行图标点击测试。"""
        logging.info("执行图标点击测试...")
        # 将现有的dm_controller实例传递给IconClickTest
        test = MonsterHealthTest(self.dm)
        if test.run_test():
            logging.info("图标点击测试成功。")
        else:
            logging.warning("图标点击测试失败。")

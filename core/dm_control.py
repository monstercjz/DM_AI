import win32com.client
import os
import ctypes
import win32gui
import logging  # 导入 logging 模块
from utils.path_helper import get_project_root


class DmController:
    """
    大漠插件核心控制器
    - 封装了与大漠插件COM对象的所有直接交互。
    - 负责插件的初始化、注册、窗口绑定和基本操作。
    """
    def __init__(self, reg_code, ver_info, dict_file):
        self.dm = None
        self.hwnd = 0
        self._init_dm_plugin(reg_code, ver_info, dict_file)

    def _init_dm_plugin(self, reg_code, ver_info, dict_file):
        """初始化并注册大漠插件。"""
        try:
            # 先通过 DmReg.dll 设置插件路径，实现免注册调用
            root_dir = get_project_root()
            dm_dll_path = os.path.join(root_dir, "dm.dll")
            dmreg_dll_path = os.path.join(root_dir, "DmReg.dll")

            if not os.path.exists(dm_dll_path) or \
               not os.path.exists(dmreg_dll_path):
                print("错误: dm.dll 或 DmReg.dll 未在项目根目录找到。")
                self.dm = None
                return

            dmreg = ctypes.WinDLL(dmreg_dll_path)
            dmreg.SetDllPathA.argtypes = [ctypes.c_char_p, ctypes.c_long]
            dmreg.SetDllPathA.restype = ctypes.c_long
            
            set_path_result = dmreg.SetDllPathA(
                dm_dll_path.encode('ascii'), 0)
            if set_path_result != 1:
                print(
                    f"DmReg.dll SetDllPathA 调用失败, 返回码: {set_path_result}")
                self.dm = None
                return

            # 然后再创建COM对象
            self.dm = win32com.client.Dispatch("dm.dmsoft")
            print(f"大漠插件COM对象创建成功，版本: {self.dm.Ver()}")

            # 设置全局资源路径
            res_path = os.path.join(root_dir, "resources")
            if not os.path.exists(res_path):
                os.makedirs(res_path)
            if self.dm.SetPath(res_path) != 1:
                print(f"警告: 设置资源路径 '{res_path}' 失败。")
            else:
                print(f"设置全局资源路径: {res_path}")

            # 设置字库
            if dict_file:
                set_dict_ret = self.dm.SetDict(0, dict_file)
                if set_dict_ret != 1:
                    print(f"警告: 加载字库 '{dict_file}' 失败。")
                else:
                    print(f"加载字库 '{dict_file}' 成功。")
            else:
                print("警告: 未在配置中指定字库文件。")

            # 调用注册函数
            reg_ret = self.dm.Reg(reg_code, ver_info)
            if reg_ret == 1:
                print("大漠插件注册成功。")
            else:
                self._handle_reg_error(reg_ret)
                self.dm = None
        except Exception as e:
            print(f"初始化大漠插件时发生严重错误: {e}")
            self.dm = None

    def _handle_reg_error(self, ret_code):
        """处理大漠注册失败的返回码。"""
        error_messages = {
            -1: "无法连接网络,(可能防火墙拦截)",
            -2: "进程没有以管理员方式运行",
            0: "失败 (未知错误)",
            2: "余额不足",
            3: "绑定了本机器，但是账户余额不足50元",
            4: "注册码错误",
            5: "机器或者IP在黑名单列表中或者不在白名单列表中",
            6: "非法使用插件",
            7: "帐号因为非法使用被封禁",
            8: "ver_info不在你设置的附加白名单中",
            77: "机器码或者IP因为非法使用，而被封禁",
            -8: "版本附加信息长度超过了20",
            -9: "版本附加信息里包含了非法字母"
        }
        message = error_messages.get(ret_code, f"未知返回码: {ret_code}")
        print(f"大漠插件注册失败: {message}")

    def is_valid(self):
        """检查大漠插件是否成功初始化和注册。"""
        return self.dm is not None

    def get_window_list(self):
        """
        使用 win32gui 枚举当前所有可见且有标题的窗口。
        Returns:
            list: 包含 (hwnd, title) 元组的列表。
        """
        windows = []

        def _enum_windows_callback(hwnd, _):
            if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd):
                windows.append((hwnd, win32gui.GetWindowText(hwnd)))
            return True
        win32gui.EnumWindows(_enum_windows_callback, None)
        return windows

    def bind_window(self, hwnd, display, mouse, keypad, mode):
        """
        绑定指定句柄的窗口。
        Returns:
            bool: 绑定成功返回 True，失败返回 False。
        """
        if not self.is_valid():
            print("错误: 大漠插件未初始化。")
            return False
        
        ret = self.dm.BindWindow(hwnd, display, mouse, keypad, mode)
        if ret == 1:
            self.hwnd = hwnd
            print(f"窗口绑定成功 (HWND: {hwnd})")
            # 自动设置真实模拟参数
            self.set_keypad_delay("normal", 50)
            self.set_mouse_delay("normal", 30)
            self.enable_real_mouse(2, 10, 2)  # 随机曲线, 10ms间隔, 2px步长
            self.enable_real_keypad(1)
            print("已自动设置键盘和鼠标真实模拟参数。")
            return True
        else:
            last_error = self.dm.GetLastError()
            print(
                f"窗口绑定失败 (HWND: {hwnd}), 返回码: {ret}, "
                f"GetLastError: {last_error}")
            return False

    def bind_window_ex(self, hwnd, display, mouse, keypad, public, mode):
        """
        绑定指定的窗口,并指定这个窗口的屏幕颜色获取方式,鼠标仿真模式,键盘仿真模式,公共属性和模式。
        Args:
            hwnd (int): 指定的窗口句柄。
            display (str): 屏幕颜色获取方式。
            mouse (str): 鼠标仿真模式。
            keypad (str): 键盘仿真模式。
            public (str): 公共属性。
            mode (int): 模式。
        Returns:
            int: 1表示成功，0表示失败。
        """
        if not self.is_valid():
            print("错误: 大漠插件未初始化。")
            return 0
        
        ret = self.dm.BindWindowEx(hwnd, display, mouse, keypad, public, mode)
        if ret == 1:
            self.hwnd = hwnd
            print(f"窗口绑定成功 (HWND: {hwnd})")
            # 自动设置真实模拟参数
            self.set_keypad_delay(keypad, 50)  # 使用传入的keypad类型
            self.set_mouse_delay(mouse, 30)    # 使用传入的mouse类型
            self.enable_real_mouse(2, 10, 2)  # 随机曲线, 10ms间隔, 2px步长
            self.enable_real_keypad(1)
            print("已自动设置键盘和鼠标真实模拟参数。")
            return 1
        else:
            last_error = self.dm.GetLastError()
            print(
                f"窗口绑定失败 (HWND: {hwnd}), 返回码: {ret}, "
                f"GetLastError: {last_error}")
            return 0

    def unbind_window(self):
        """解绑当前窗口。"""
        if not self.is_valid() or self.hwnd == 0:
            return False
        
        ret = self.dm.UnBindWindow()
        if ret == 1:
            print(f"窗口解绑成功 (HWND: {self.hwnd})")
            self.hwnd = 0
            return True
        else:
            print(f"窗口解绑失败, 返回码: {ret}")
            return False

    def key_press(self, key_code):
        """
        向当前绑定的窗口发送一个按键。
        Args:
            key_code (int): 虚拟按键码。
        """
        if self.hwnd != 0:
            return self.dm.KeyPress(key_code)
        return 0

    def key_down(self, key_code):
        """
        按住指定的虚拟键码。
        Args:
            key_code (int): 虚拟按键码。
        """
        if self.hwnd != 0:
            return self.dm.KeyDown(key_code)
        return 0

    def key_up(self, key_code):
        """
        弹起指定的虚拟键码。
        Args:
            key_code (int): 虚拟按键码。
        """
        if self.hwnd != 0:
            return self.dm.KeyUp(key_code)
        return 0

    def get_window_process_info(self, hwnd):
        """
        获取指定窗口的进程ID和进程名。
        Returns:
            tuple: (pid, process_name) or (None, None)
        """
        if not self.is_valid():
            return None, None
        
        pid = self.dm.GetWindowProcessId(hwnd)
        if pid == 0:
            return None, None
        
        process_path = self.dm.GetWindowProcessPath(hwnd)
        if process_path:
            process_name = os.path.basename(process_path)
        else:
            process_name = "未知进程"
        
        return pid, process_name

    def move_to(self, x, y):
        """
        移动鼠标到指定坐标。
        Args:
            x (int): X坐标。
            y (int): Y坐标。
        """
        if self.is_valid():
            self.dm.MoveTo(x, y)

    def left_click(self):
        """
        执行鼠标左键单击。
        Returns:
            int: 1表示成功，0表示失败。
        """
        if self.is_valid():
            return self.dm.LeftClick()
        return 0

    def left_double_click(self):
        """
        双击鼠标左键。
        Returns:
            int: 1表示成功，0表示失败。
        """
        if self.is_valid():
            return self.dm.LeftDoubleClick()
        return 0

    def set_window_state(self, hwnd, flag):
        """
        设置窗口的状态。
        Args:
            hwnd (int): 指定的窗口句柄。
            flag (int): 状态标志 (0-15)。
        Returns:
            int: 1表示成功，0表示失败。
        """
        if not self.is_valid():
            return 0
        return self.dm.SetWindowState(hwnd, flag)

    def find_pic(self, x1, y1, x2, y2, pic_name, delta_color, sim, dir):
        """
        在指定区域内查找图片。
        Args:
            x1, y1, x2, y2 (int): 查找区域的左上角和右下角坐标。
            pic_name (str): 图片文件名，位于resources/images目录下。
            delta_color (str): 颜色色偏字符串，例如 "050505"。
            sim (float): 相似度，0.1 到 1.0 之间。
            dir (int): 查找方向。
        Returns:
            tuple: (x, y) or (-1, -1)
        """
        if not self.is_valid():
            return -1, -1
        
        ret = self.dm.FindPic(x1, y1, x2, y2, pic_name, delta_color, sim, dir)
        
        # 根据大漠插件的文档，FindPic返回找到的图片的序号，从0开始索引。如果没找到返回-1。
        # win32com.client通常会将通过指针返回的intX, intY作为返回值的额外元素。
        # 因此，如果找到，ret可能是一个包含(index, x, y)的元组。
        if isinstance(ret, int) and ret == -1:
            return -1, -1
        elif isinstance(ret, tuple) and len(ret) == 3:
            # 假设返回格式为 (index, x, y)
            return ret[1], ret[2]
        else:
            # 处理意外的返回格式
            print(f"警告: FindPic返回了未知格式: {ret}")
            return -1, -1

    def find_str(self, x1, y1, x2, y2, string, color_format, sim):
        """
        在指定区域内查找字符串。
        Args:
            x1, y1, x2, y2 (int): 查找区域的左上角和右下角坐标。
            string (str): 要查找的字符串。
            color_format (str): 颜色格式串，例如 "ffffff-000000"。
            sim (float): 相似度，0.1 到 1.0 之间。
        Returns:
            tuple: (x, y) or (-1, -1)
        """
        if not self.is_valid():
            return -1, -1
        
        ret = self.dm.FindStr(x1, y1, x2, y2, string, color_format, sim)

        # 参照官方文档，正确处理返回值
        # 1. 如果返回整数 -1，表示未找到
        if isinstance(ret, int) and ret == -1:
            return -1, -1
        # 2. 如果返回元组 (index, x, y)，需要额外判断坐标有效性
        elif isinstance(ret, tuple) and len(ret) == 3:
            x, y = ret[1], ret[2]
            if x >= 0 and y >= 0:
                return x, y
            else:
                return -1, -1
        # 3. 处理其他未知情况
        else:
            logging.warning(f"FindStr返回了未知格式: {ret}")
            return -1, -1

    def ocr(self, x1, y1, x2, y2, color_format, sim):
        """
        在指定区域内识别字符串。
        Args:
            x1, y1, x2, y2 (int): 查找区域的左上角和右下角坐标。
            color_format (str): 颜色格式串。
            sim (float): 相似度，0.1 到 1.0 之间。
        Returns:
            str: 识别到的字符串，失败返回空字符串。
        """
        if not self.is_valid():
            return ""
        return self.dm.Ocr(x1, y1, x2, y2, color_format, sim)

    def ocr_ex(self, x1, y1, x2, y2, color_format, sim):
        """
        在指定区域内识别字符串，并返回每个字符的坐标。
        Args:
            x1, y1, x2, y2 (int): 查找区域的左上角和右下角坐标。
            color_format (str): 颜色格式串。
            sim (float): 相似度，0.1 到 1.0 之间。
        Returns:
            str: 识别到的字符串信息，格式为 "字符0$x0$y0|...|字符n$xn$yn"。
                 失败返回空字符串。
        """
        if not self.is_valid():
            return ""
        return self.dm.OcrEx(x1, y1, x2, y2, color_format, sim)

    def cmp_color(self, x, y, color, sim):
        """
        比较指定坐标点(x,y)的颜色。
        Args:
            x (int): X坐标。
            y (int): Y坐标。
            color (str): 颜色字符串,可以支持偏色,多色。
            sim (float): 相似度(0.1-1.0)。
        Returns:
            int: 0表示颜色匹配，1表示颜色不匹配。
        """
        if not self.is_valid():
            return 1  # 插件无效时认为不匹配
        return self.dm.CmpColor(x, y, color, sim)

    def get_color(self, x, y):
        """
        获取(x,y)的颜色,颜色返回格式"RRGGBB"。
        Args:
            x (int): X坐标。
            y (int): Y坐标。
        Returns:
            str: 颜色字符串(小写字符)。
        """
        if not self.is_valid():
            return ""
        return self.dm.GetColor(x, y)

    def find_color_ex(self, x1, y1, x2, y2, color, sim, dir):
        """
        查找指定区域内的所有颜色。
        Args:
            x1, y1, x2, y2 (int): 区域的左上和右下坐标。
            color (str): 颜色格式 "RRGGBB-DRDGDB"，支持多色和反色模式。
            sim (float): 相似度，取值范围0.1-1.0。
            dir (int): 查找方向。
        Returns:
            str: 返回所有颜色信息的坐标值，例如 "x,y|x,y|..."。
        """
        if not self.is_valid():
            return ""
        return self.dm.FindColorEx(x1, y1, x2, y2, color, sim, dir)

    def find_color(self, x1, y1, x2, y2, color, sim, dir):
        """
        查找指定区域内的颜色。
        Args:
            x1, y1, x2, y2 (int): 区域的左上和右下坐标。
            color (str): 颜色格式 "RRGGBB-DRDGDB"，支持多色和反色模式。
            sim (float): 相似度，取值范围0.1-1.0。
            dir (int): 查找方向。
        Returns:
            tuple: (found, x, y)，found为True表示找到，x, y为坐标；否则found为False，x, y为-1。
        """
        if not self.is_valid():
            return False, -1, -1
        
        # 大漠插件的FindColor返回0表示没找到，1表示找到，并通过intX, intY返回坐标
        # win32com.client 会将 intX, intY 作为返回值的额外元素
        ret = self.dm.FindColor(x1, y1, x2, y2, color, sim, dir)

        if isinstance(ret, int) and ret == 0:  # 没找到
            return False, -1, -1
        elif isinstance(ret, tuple) and len(ret) == 3:  # 找到，返回 (result, x, y)
            # 增加一层保护，防止大漠返回 (1, -1, -1) 的情况
            if ret[1] != -1 and ret[2] != -1:
                return True, ret[1], ret[2]
            else:
                return False, -1, -1
        else:
            logging.warning(f"FindColor返回了未知格式: {ret}")
            return False, -1, -1

    def enable_keypad_msg(self, enable):
        """
        是否在使用dx键盘时开启windows消息.默认开启.
        Args:
            enable (int): 0 禁止, 1 开启。
        Returns:
            int: 1表示成功，0表示失败。
        """
        if not self.is_valid():
            print("错误: 大漠插件未初始化。")
            return 0
        return self.dm.EnableKeypadMsg(enable)

    def set_keypad_delay(self, keypad_type, delay):
        """
        设置按键时,键盘按下和弹起的时间间隔。
        Args:
            keypad_type (str): 键盘类型 ("normal", "windows", "dx")。
            delay (int): 延时,单位是毫秒。
        Returns:
            int: 1表示成功，0表示失败。
        """
        if not self.is_valid():
            print("错误: 大漠插件未初始化。")
            return 0
        return self.dm.SetKeypadDelay(keypad_type, delay)

    def set_mouse_delay(self, mouse_type, delay):
        """
        设置鼠标单击或者双击时,鼠标按下和弹起的时间间隔。
        Args:
            mouse_type (str): 鼠标类型 ("normal", "windows", "dx")。
            delay (int): 延时,单位是毫秒。
        Returns:
            int: 1表示成功，0表示失败。
        """
        if not self.is_valid():
            print("错误: 大漠插件未初始化。")
            return 0
        return self.dm.SetMouseDelay(mouse_type, delay)

    def enable_real_mouse(self, enable, mousedelay, mousestep):
        """
        鼠标动作模拟真实操作,带移动轨迹,以及点击延时随机.
        Args:
            enable (int): 0 关闭模拟, 1 开启直线模拟, 2 开启随机曲线, 3 开启小弧度曲线, 4 开启大弧度曲线.
            mousedelay (int): 每移动一次的时间间隔 (毫秒)。
            mousestep (int): 每移动一次的距离。
        Returns:
            int: 1表示成功，0表示失败。
        """
        if not self.is_valid():
            print("错误: 大漠插件未初始化。")
            return 0
        return self.dm.EnableRealMouse(enable, mousedelay, mousestep)

    def enable_real_keypad(self, enable):
        """
        键盘动作模拟真实操作,点击延时随机.
        Args:
            enable (int): 0 关闭模拟, 1 开启模拟。
        Returns:
            int: 1表示成功，0表示失败。
        """
        if not self.is_valid():
            print("错误: 大漠插件未初始化。")
            return 0
        return self.dm.EnableRealKeypad(enable)

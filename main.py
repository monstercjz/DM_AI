import tkinter as tk
from tkinter import messagebox
from utils.path_helper import ensure_files_exist
from config.config import settings
from core.dm_control import DmController
from bot.monster_killer import MonsterKillerBot
from ui.main_window import MainWindow


def main():
    """
    主函数，程序的入口点。
    """
    try:
        # 0. (仅在打包后生效) 检查并释放必要的外部文件
        ensure_files_exist()

        # 1. 初始化大漠控制器
        reg_code = settings.get('DM', 'reg_code')
        ver_info = settings.get('DM', 'ver_info')
        dict_file = settings.get(
            'GameSettings', 'dictionary_file', fallback=None
        )
        dm_controller = DmController(reg_code, ver_info, dict_file)

        if not dm_controller.is_valid():
            messagebox.showerror("错误", "大漠插件初始化失败！请检查配置或插件文件。")
            return

        # 2. 初始化机器人逻辑
        bot = MonsterKillerBot(dm_controller)

        # 3. 初始化并运行UI
        root = tk.Tk()
        app = MainWindow(root, dm_controller, bot)
        root.protocol("WM_DELETE_WINDOW", app.on_closing)
        root.mainloop()

    except FileNotFoundError as e:
        messagebox.showerror("配置错误", str(e))
    except Exception as e:
        messagebox.showerror("未知错误", f"发生了一个未预料的错误: {e}")


if __name__ == "__main__":
    main()

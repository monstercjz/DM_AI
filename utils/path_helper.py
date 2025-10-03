import sys
import os
import shutil


def get_project_root():
    """
    获取项目的根目录路径。
    - 在开发环境中（运行 .py），返回项目文件夹路径。
    - 在打包后的环境中（运行 .exe），返回可执行文件所在的目录路径。
    """
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_internal_path(relative_path):
    """
    获取打包在EXE内部的资源路径。
    在开发环境中，这与普通路径相同。
    """
    if getattr(sys, 'frozen', False):
        # _MEIPASS是PyInstaller创建的临时文件夹
        return os.path.join(sys._MEIPASS, relative_path)
    else:
        return os.path.join(get_project_root(), relative_path)


def get_resource_path():
    """
    获取资源文件夹的绝对路径。
    """
    return os.path.join(get_project_root(), "resources")


def ensure_files_exist():
    """
    确保必要的外部文件存在。如果不存在，则从内部释放。
    这只在打包后的环境中有效。
    """
    if not getattr(sys, 'frozen', False):
        # 只在打包模式下运行
        return

    root_dir = get_project_root()
    
    # 定义需要检查和释放的文件/文件夹列表
    resources_to_check = {
        "config.ini": "file",
        "dm.dll": "file",
        "DmReg.dll": "file",
        "resources": "dir"
    }

    for name, type in resources_to_check.items():
        external_path = os.path.join(root_dir, name)
        if not os.path.exists(external_path):
            print(f"外部资源 '{name}' 不存在，正在从内部释放...")
            internal_path = get_internal_path(name)
            try:
                if type == "file":
                    shutil.copy2(internal_path, external_path)
                elif type == "dir":
                    shutil.copytree(internal_path, external_path)
                print(f"'{name}' 已成功释放到: {external_path}")
            except Exception as e:
                print(f"释放资源 '{name}' 时发生错误: {e}")
                # 在实际应用中，这里可能需要弹窗提示用户

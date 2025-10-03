import configparser
import os
import logging
from utils.path_helper import get_project_root


class Config:
    """
    配置管理类
    - 读取 config.ini 文件。
    - 提供获取配置项的接口。
    """
    def __init__(self, config_file='config.ini'):
        self.config = configparser.ConfigParser()
        root_dir = get_project_root()
        config_path = os.path.join(root_dir, config_file)
        
        self.config_path = config_path
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"配置文件未找到: {self.config_path}")
            
        self.config.read(self.config_path, encoding='utf-8')

    def set(self, section, option, value):
        """设置一个配置项。"""
        if not self.config.has_section(section):
            self.config.add_section(section)
        self.config.set(section, option, str(value))

    def save(self):
        """将当前配置保存回 .ini 文件。"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as configfile:
                self.config.write(configfile)
            print(f"配置已保存到: {self.config_path}")
        except Exception as e:
            print(f"保存配置文件时出错: {e}")

    def get(self, section, option, fallback=None):
        """获取一个字符串配置项。"""
        return self.config.get(section, option, fallback=fallback)

    def get_int(self, section, option, fallback=None):
        """获取一个整数配置项。"""
        return self.config.getint(section, option, fallback=fallback)

    def get_float(self, section, option, fallback=None):
        """获取一个浮点数配置项。"""
        return self.config.getfloat(section, option, fallback=fallback)

    def get_list(self, section, option, delimiter=',', fallback=None):
        """获取一个列表配置项。"""
        value = self.get(section, option, fallback=None)
        if value is None:
            return fallback
        return [item.strip() for item in value.split(delimiter)]

    def get_boolean(self, section, option, fallback=None):
        """获取一个布尔值配置项。"""
        return self.config.getboolean(section, option, fallback=fallback)

    def get_tuple_int(self, section, option, fallback=None):
        """获取整数元组配置，例如坐标 (x,y,x,y)。"""
        value = self.get(section, option, fallback=None)
        if value:
            try:
                # 注意：这里我们复用 get_list，但要确保它使用默认的逗号分隔符
                return tuple(map(int, self.get_list(section, option)))
            except (ValueError, TypeError):
                logging.error(f"配置项 [{section}]->{option} 的值 '{value}' 格式错误。")
                return fallback
        return fallback

    def get_tuple_float(self, section, option, fallback=None):
        """获取浮点数元组配置，例如延迟范围 (min,max)。"""
        value = self.get(section, option, fallback=None)
        if value:
            try:
                return tuple(map(float, self.get_list(section, option)))
            except (ValueError, TypeError):
                logging.error(f"配置项 [{section}]->{option} 的值 '{value}' 格式错误。")
                return fallback
        return fallback

# 创建一个全局配置实例，方便其他模块直接导入使用
# from config.config import settings


settings = Config()

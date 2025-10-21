"""
命令模块

自动导入所有命令，确保它们被注册到命令注册器中。

教学要点：
1. 导入模块会执行 @command 装饰器，完成自动注册
2. 这是 Python 模块系统的巧妙应用
3. 新增命令只需创建文件并导入即可
"""

# 导入基础组件
from .base import Command, CommandContext, CommandRegistry, registry

# 导入所有命令模块（触发装饰器注册）
from . import string_commands
from . import list_commands
from . import hash_commands
from . import set_commands
from . import generic_commands

__all__ = [
    "Command",
    "CommandContext",
    "CommandRegistry",
    "registry",
]

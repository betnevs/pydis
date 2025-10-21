"""
命令处理框架

这个模块定义了 Redis 命令的基础架构，包括：
1. 命令基类
2. 命令注册器
3. 命令装饰器

教学要点：
1. 使用面向对象设计，每个命令是一个类
2. 使用装饰器模式简化命令注册
3. 类型提示确保代码正确性
"""

from abc import ABC, abstractmethod
from typing import Any
from dataclasses import dataclass


@dataclass
class CommandContext:
    """
    命令执行上下文

    包含执行命令所需的所有信息：
    - store: 数据存储引擎
    - args: 命令参数
    - client_id: 客户端标识（用于 PUBLISH/SUBSCRIBE 等）

    教学要点：
    1. 使用上下文对象传递依赖，而不是全局变量
    2. 便于测试和扩展
    3. 类似于 Web 框架中的 Request 对象
    """

    store: Any  # Store 实例
    args: list[bytes]  # 命令参数
    client_id: str | None = None  # 客户端 ID


class Command(ABC):
    """
    命令基类

    所有 Redis 命令都继承这个类。

    教学要点：
    1. 抽象基类（ABC）强制子类实现 execute 方法
    2. 模板方法模式：定义了命令执行的框架
    3. validate 方法用于参数验证，默认实现可以被覆盖
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """命令名称（大写）"""
        pass

    @property
    def min_args(self) -> int:
        """最少参数数量（不包括命令本身）"""
        return 0

    @property
    def max_args(self) -> int | None:
        """最多参数数量（None 表示无限制）"""
        return None

    def validate(self, args: list[bytes]) -> None:
        """
        验证命令参数

        Args:
            args: 命令参数（不包括命令名）

        Raises:
            ValueError: 参数数量不正确

        教学要点：
        1. 参数验证提前到执行之前，快速失败
        2. 子类可以覆盖这个方法添加自定义验证
        """
        arg_count = len(args)

        if arg_count < self.min_args:
            raise ValueError(
                f"ERR wrong number of arguments for '{self.name}' command"
            )

        if self.max_args is not None and arg_count > self.max_args:
            raise ValueError(
                f"ERR wrong number of arguments for '{self.name}' command"
            )

    @abstractmethod
    async def execute(self, ctx: CommandContext) -> Any:
        """
        执行命令

        Args:
            ctx: 命令上下文

        Returns:
            命令执行结果（会被 RESP 编码器编码）

        教学要点：
        1. 所有命令都是异步的，支持并发执行
        2. 返回值可以是任意 Python 对象，编码器会自动处理
        """
        pass


class CommandRegistry:
    """
    命令注册器

    负责：
    1. 注册命令
    2. 查找命令
    3. 执行命令

    教学要点：
    1. 单例模式：全局只有一个注册器
    2. 字典映射：命令名 -> 命令实例
    3. 大小写不敏感：Redis 命令不区分大小写
    """

    def __init__(self):
        """初始化命令注册器"""
        self._commands: dict[str, Command] = {}

    def register(self, command: Command) -> None:
        """
        注册命令

        Args:
            command: 命令实例

        教学要点：
        1. 使用命令名的大写形式作为键
        2. 允许同一个命令有多个别名
        """
        self._commands[command.name.upper()] = command

    def get(self, name: str) -> Command | None:
        """
        获取命令

        Args:
            name: 命令名（不区分大小写）

        Returns:
            命令实例，如果不存在返回 None
        """
        return self._commands.get(name.upper())

    async def execute(self, ctx: CommandContext) -> Any:
        """
        执行命令

        Args:
            ctx: 命令上下文（args[0] 是命令名）

        Returns:
            命令执行结果

        Raises:
            ValueError: 命令不存在或参数错误

        教学要点：
        1. 从参数中提取命令名
        2. 验证参数
        3. 执行命令
        4. 统一的错误处理
        """
        if not ctx.args:
            raise ValueError("ERR empty command")

        # 提取命令名和参数
        command_name = ctx.args[0].decode("utf-8")
        command_args = ctx.args[1:]

        # 查找命令
        command = self.get(command_name)
        if command is None:
            raise ValueError(f"ERR unknown command '{command_name}'")

        # 验证参数
        command.validate(command_args)

        # 更新上下文
        ctx.args = command_args

        # 执行命令
        return await command.execute(ctx)

    def list_commands(self) -> list[str]:
        """列出所有已注册的命令"""
        return sorted(self._commands.keys())


# 全局命令注册器实例
registry = CommandRegistry()


def command(cls: type[Command]) -> type[Command]:
    """
    命令装饰器

    用于自动注册命令类。

    使用示例：
        @command
        class GetCommand(Command):
            @property
            def name(self) -> str:
                return "GET"

            async def execute(self, ctx: CommandContext) -> Any:
                ...

    教学要点：
    1. 装饰器模式：在类定义时自动执行注册
    2. 简化代码：不需要手动调用 registry.register()
    3. 类装饰器：Python 3.x 的高级特性
    """
    # 实例化命令并注册
    registry.register(cls())
    return cls

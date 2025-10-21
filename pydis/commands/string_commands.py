"""
String 命令实现

实现 Redis 的字符串相关命令：
- GET: 获取值
- SET: 设置值（支持 EX, NX, XX 选项）
- DEL: 删除键
- INCR: 整数增加
- DECR: 整数减少
- EXISTS: 检查键是否存在
- APPEND: 追加字符串

教学要点：
1. 每个命令都是独立的类，职责单一
2. 使用 @command 装饰器自动注册
3. 参数解析和验证在各个命令中完成
"""

from typing import Any
from .base import Command, CommandContext, command


@command
class GetCommand(Command):
    """
    GET 命令

    语法: GET key
    返回: 键的值，如果键不存在返回 nil

    教学要点：
    1. 最简单的读命令
    2. 返回 None 会被编码为 RESP 的 null
    """

    @property
    def name(self) -> str:
        return "GET"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        return await ctx.store.get_string(key)


@command
class SetCommand(Command):
    """
    SET 命令

    语法: SET key value [EX seconds] [NX|XX]
    - EX: 设置过期时间（秒）
    - NX: 仅在键不存在时设置
    - XX: 仅在键存在时设置

    教学要点：
    1. 复杂的参数解析：支持多个可选参数
    2. 原子操作：设置值和过期时间是原子的
    3. 条件设置：NX 和 XX 用于实现分布式锁
    """

    @property
    def name(self) -> str:
        return "SET"

    @property
    def min_args(self) -> int:
        return 2

    def validate(self, args: list[bytes]) -> None:
        """自定义验证：检查选项是否合法"""
        if len(args) < 2:
            raise ValueError("ERR wrong number of arguments for 'SET' command")

        # 解析选项
        i = 2
        while i < len(args):
            option = args[i].decode("utf-8").upper()

            if option == "EX":
                if i + 1 >= len(args):
                    raise ValueError("ERR syntax error")
                i += 2
            elif option in ("NX", "XX"):
                i += 1
            else:
                raise ValueError(f"ERR syntax error")

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        value = ctx.args[1]

        # 解析选项
        ex = None
        nx = False
        xx = False

        i = 2
        while i < len(ctx.args):
            option = ctx.args[i].decode("utf-8").upper()

            if option == "EX":
                ex = int(ctx.args[i + 1])
                i += 2
            elif option == "NX":
                nx = True
                i += 1
            elif option == "XX":
                xx = True
                i += 1

        # 执行设置
        success = await ctx.store.set_string(key, value, ex=ex, nx=nx, xx=xx)

        # Redis SET 命令返回 OK 或 nil
        return "OK" if success else None


@command
class DelCommand(Command):
    """
    DEL 命令

    语法: DEL key [key ...]
    返回: 实际删除的键数量

    教学要点：
    1. 支持批量操作：一次删除多个键
    2. 返回整数：被删除的键数量
    """

    @property
    def name(self) -> str:
        return "DEL"

    @property
    def min_args(self) -> int:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        keys = [arg.decode("utf-8") for arg in ctx.args]
        return await ctx.store.delete(*keys)


@command
class IncrCommand(Command):
    """
    INCR 命令

    语法: INCR key
    功能: 将键的值增加 1
    返回: 增加后的值

    教学要点：
    1. 原子操作：读取-修改-写入是原子的
    2. 自动初始化：键不存在时初始化为 0
    3. 用于实现计数器、限流器等
    """

    @property
    def name(self) -> str:
        return "INCR"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        return await ctx.store.incr(key, delta=1)


@command
class DecrCommand(Command):
    """
    DECR 命令

    语法: DECR key
    功能: 将键的值减少 1
    """

    @property
    def name(self) -> str:
        return "DECR"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        return await ctx.store.incr(key, delta=-1)


@command
class IncrByCommand(Command):
    """
    INCRBY 命令

    语法: INCRBY key increment
    功能: 将键的值增加指定数值
    """

    @property
    def name(self) -> str:
        return "INCRBY"

    @property
    def min_args(self) -> int:
        return 2

    @property
    def max_args(self) -> int | None:
        return 2

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        delta = int(ctx.args[1])
        return await ctx.store.incr(key, delta=delta)


@command
class DecrByCommand(Command):
    """
    DECRBY 命令

    语法: DECRBY key decrement
    功能: 将键的值减少指定数值
    """

    @property
    def name(self) -> str:
        return "DECRBY"

    @property
    def min_args(self) -> int:
        return 2

    @property
    def max_args(self) -> int | None:
        return 2

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        delta = int(ctx.args[1])
        return await ctx.store.incr(key, delta=-delta)


@command
class ExistsCommand(Command):
    """
    EXISTS 命令

    语法: EXISTS key [key ...]
    返回: 存在的键数量

    教学要点：
    1. Redis 3.0.3+ 支持检查多个键
    2. 返回存在的键数量，不是 true/false
    """

    @property
    def name(self) -> str:
        return "EXISTS"

    @property
    def min_args(self) -> int:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        count = 0
        for arg in ctx.args:
            key = arg.decode("utf-8")
            if await ctx.store.exists(key):
                count += 1
        return count


@command
class AppendCommand(Command):
    """
    APPEND 命令

    语法: APPEND key value
    功能: 在键的值末尾追加字符串
    返回: 追加后字符串的长度

    教学要点：
    1. 如果键不存在，相当于 SET
    2. 返回追加后的总长度
    """

    @property
    def name(self) -> str:
        return "APPEND"

    @property
    def min_args(self) -> int:
        return 2

    @property
    def max_args(self) -> int | None:
        return 2

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        value = ctx.args[1]

        # 获取当前值
        current = await ctx.store.get_string(key)

        # 如果不存在，直接设置
        if current is None:
            await ctx.store.set_string(key, value)
            return len(value)

        # 追加
        new_value = current + value
        await ctx.store.set_string(key, new_value)
        return len(new_value)


@command
class StrlenCommand(Command):
    """
    STRLEN 命令

    语法: STRLEN key
    返回: 字符串的长度，键不存在返回 0
    """

    @property
    def name(self) -> str:
        return "STRLEN"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        value = await ctx.store.get_string(key)
        return len(value) if value else 0

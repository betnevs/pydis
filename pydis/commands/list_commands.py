"""
List 命令实现

实现 Redis 的列表相关命令：
- LPUSH: 从左侧插入
- RPUSH: 从右侧插入
- LPOP: 从左侧弹出
- RPOP: 从右侧弹出
- LRANGE: 获取范围内的元素
- LLEN: 获取列表长度

教学要点：
1. List 是双向链表，支持两端高效操作
2. 常用于队列、栈等数据结构
3. 索引支持负数（-1 表示最后一个元素）
"""

from typing import Any
from .base import Command, CommandContext, command


@command
class LPushCommand(Command):
    """
    LPUSH 命令

    语法: LPUSH key value [value ...]
    功能: 从列表左侧插入一个或多个值
    返回: 插入后列表的长度

    教学要点：
    1. 支持批量插入
    2. 多个值从左到右依次插入，所以最后一个值会在最左边
    3. 常用于实现栈（LPUSH + LPOP）
    """

    @property
    def name(self) -> str:
        return "LPUSH"

    @property
    def min_args(self) -> int:
        return 2

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        values = ctx.args[1:]
        return await ctx.store.lpush(key, *values)


@command
class RPushCommand(Command):
    """
    RPUSH 命令

    语法: RPUSH key value [value ...]
    功能: 从列表右侧插入一个或多个值
    返回: 插入后列表的长度

    教学要点：
    1. 常用于实现队列（RPUSH + LPOP）
    2. 配合 LPUSH 可以实现双端队列
    """

    @property
    def name(self) -> str:
        return "RPUSH"

    @property
    def min_args(self) -> int:
        return 2

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        values = ctx.args[1:]
        return await ctx.store.rpush(key, *values)


@command
class LPopCommand(Command):
    """
    LPOP 命令

    语法: LPOP key
    功能: 从列表左侧弹出一个元素
    返回: 弹出的元素，列表为空或不存在返回 nil
    """

    @property
    def name(self) -> str:
        return "LPOP"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        return await ctx.store.lpop(key)


@command
class RPopCommand(Command):
    """
    RPOP 命令

    语法: RPOP key
    功能: 从列表右侧弹出一个元素
    """

    @property
    def name(self) -> str:
        return "RPOP"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        return await ctx.store.rpop(key)


@command
class LRangeCommand(Command):
    """
    LRANGE 命令

    语法: LRANGE key start stop
    功能: 获取列表指定范围的元素
    返回: 元素列表

    教学要点：
    1. 范围是闭区间 [start, stop]，包含两端
    2. 索引从 0 开始
    3. 支持负索引：-1 表示最后一个，-2 表示倒数第二个
    4. LRANGE key 0 -1 可以获取整个列表
    """

    @property
    def name(self) -> str:
        return "LRANGE"

    @property
    def min_args(self) -> int:
        return 3

    @property
    def max_args(self) -> int | None:
        return 3

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        start = int(ctx.args[1])
        stop = int(ctx.args[2])
        return await ctx.store.lrange(key, start, stop)


@command
class LLenCommand(Command):
    """
    LLEN 命令

    语法: LLEN key
    功能: 获取列表长度
    返回: 列表长度，键不存在返回 0
    """

    @property
    def name(self) -> str:
        return "LLEN"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        return await ctx.store.llen(key)

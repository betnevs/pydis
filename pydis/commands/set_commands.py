"""
Set 命令实现

实现 Redis 的集合相关命令：
- SADD: 添加成员
- SREM: 删除成员
- SISMEMBER: 检查成员是否存在
- SMEMBERS: 获取所有成员
- SCARD: 获取成员数量

教学要点：
1. Set 是无序不重复集合
2. 成员查找是 O(1)，非常高效
3. 常用于标签系统、去重等场景
"""

from typing import Any
from .base import Command, CommandContext, command


@command
class SAddCommand(Command):
    """
    SADD 命令

    语法: SADD key member [member ...]
    功能: 向集合添加一个或多个成员
    返回: 实际添加的成员数量（已存在的不计）

    教学要点：
    1. 自动去重：重复的成员只会被添加一次
    2. 支持批量添加
    """

    @property
    def name(self) -> str:
        return "SADD"

    @property
    def min_args(self) -> int:
        return 2

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        members = ctx.args[1:]
        return await ctx.store.sadd(key, *members)


@command
class SRemCommand(Command):
    """
    SREM 命令

    语法: SREM key member [member ...]
    功能: 从集合删除一个或多个成员
    返回: 实际删除的成员数量
    """

    @property
    def name(self) -> str:
        return "SREM"

    @property
    def min_args(self) -> int:
        return 2

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        members = ctx.args[1:]
        return await ctx.store.srem(key, *members)


@command
class SIsMemberCommand(Command):
    """
    SISMEMBER 命令

    语法: SISMEMBER key member
    功能: 检查成员是否在集合中
    返回: 1 表示存在，0 表示不存在
    """

    @property
    def name(self) -> str:
        return "SISMEMBER"

    @property
    def min_args(self) -> int:
        return 2

    @property
    def max_args(self) -> int | None:
        return 2

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        member = ctx.args[1]
        is_member = await ctx.store.sismember(key, member)
        return 1 if is_member else 0


@command
class SMembersCommand(Command):
    """
    SMEMBERS 命令

    语法: SMEMBERS key
    功能: 获取集合中所有成员
    返回: 成员列表（无序）

    教学要点：
    1. 返回的成员顺序是不确定的
    2. 大集合可能影响性能
    """

    @property
    def name(self) -> str:
        return "SMEMBERS"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        members = await ctx.store.smembers(key)
        return list(members)


@command
class SCardCommand(Command):
    """
    SCARD 命令

    语法: SCARD key
    功能: 获取集合成员数量
    返回: 成员数量，键不存在返回 0
    """

    @property
    def name(self) -> str:
        return "SCARD"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        return await ctx.store.scard(key)

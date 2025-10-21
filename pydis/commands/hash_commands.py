"""
Hash 命令实现

实现 Redis 的哈希表相关命令：
- HSET: 设置字段值
- HGET: 获取字段值
- HGETALL: 获取所有字段和值
- HDEL: 删除字段
- HEXISTS: 检查字段是否存在
- HKEYS: 获取所有字段名
- HVALS: 获取所有值
- HLEN: 获取字段数量

教学要点：
1. Hash 用于存储对象，比序列化整个对象更高效
2. 可以单独操作对象的某个字段
3. 常用于存储用户信息、配置等
"""

from typing import Any
from .base import Command, CommandContext, command


@command
class HSetCommand(Command):
    """
    HSET 命令

    语法: HSET key field value
    功能: 设置哈希表中字段的值
    返回: 1 表示新字段，0 表示更新已有字段

    教学要点：
    1. Redis 4.0+ 支持 HSET key field1 value1 field2 value2 的语法
    2. 这里简化为单个字段，可以扩展为批量设置
    """

    @property
    def name(self) -> str:
        return "HSET"

    @property
    def min_args(self) -> int:
        return 3

    @property
    def max_args(self) -> int | None:
        return 3

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        field = ctx.args[1]
        value = ctx.args[2]
        return await ctx.store.hset(key, field, value)


@command
class HGetCommand(Command):
    """
    HGET 命令

    语法: HGET key field
    功能: 获取哈希表中字段的值
    返回: 字段值，字段不存在返回 nil
    """

    @property
    def name(self) -> str:
        return "HGET"

    @property
    def min_args(self) -> int:
        return 2

    @property
    def max_args(self) -> int | None:
        return 2

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        field = ctx.args[1]
        return await ctx.store.hget(key, field)


@command
class HGetAllCommand(Command):
    """
    HGETALL 命令

    语法: HGETALL key
    功能: 获取哈希表中所有字段和值
    返回: 字段和值的列表（交替出现）

    教学要点：
    1. 返回格式：[field1, value1, field2, value2, ...]
    2. 可以一次性获取整个对象
    3. 大哈希表可能影响性能，生产环境需注意
    """

    @property
    def name(self) -> str:
        return "HGETALL"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        hash_data = await ctx.store.hgetall(key)

        # 转换为 Redis 格式：[field1, value1, field2, value2, ...]
        result = []
        for field, value in hash_data.items():
            result.append(field)
            result.append(value)

        return result


@command
class HDelCommand(Command):
    """
    HDEL 命令

    语法: HDEL key field [field ...]
    功能: 删除哈希表中的一个或多个字段
    返回: 实际删除的字段数量
    """

    @property
    def name(self) -> str:
        return "HDEL"

    @property
    def min_args(self) -> int:
        return 2

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        fields = ctx.args[1:]
        return await ctx.store.hdel(key, *fields)


@command
class HExistsCommand(Command):
    """
    HEXISTS 命令

    语法: HEXISTS key field
    功能: 检查哈希表中字段是否存在
    返回: 1 表示存在，0 表示不存在
    """

    @property
    def name(self) -> str:
        return "HEXISTS"

    @property
    def min_args(self) -> int:
        return 2

    @property
    def max_args(self) -> int | None:
        return 2

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        field = ctx.args[1]
        exists = await ctx.store.hexists(key, field)
        return 1 if exists else 0


@command
class HKeysCommand(Command):
    """
    HKEYS 命令

    语法: HKEYS key
    功能: 获取哈希表中所有字段名
    返回: 字段名列表
    """

    @property
    def name(self) -> str:
        return "HKEYS"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        hash_data = await ctx.store.hgetall(key)
        return list(hash_data.keys())


@command
class HValsCommand(Command):
    """
    HVALS 命令

    语法: HVALS key
    功能: 获取哈希表中所有值
    返回: 值列表
    """

    @property
    def name(self) -> str:
        return "HVALS"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        hash_data = await ctx.store.hgetall(key)
        return list(hash_data.values())


@command
class HLenCommand(Command):
    """
    HLEN 命令

    语法: HLEN key
    功能: 获取哈希表中字段的数量
    返回: 字段数量，键不存在返回 0
    """

    @property
    def name(self) -> str:
        return "HLEN"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        hash_data = await ctx.store.hgetall(key)
        return len(hash_data)

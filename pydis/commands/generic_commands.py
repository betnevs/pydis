"""
通用命令实现

实现 Redis 的通用命令：
- PING: 测试连接
- ECHO: 回显消息
- KEYS: 查找键
- TYPE: 获取键的类型
- EXPIRE: 设置过期时间
- TTL: 获取剩余生存时间
- DBSIZE: 获取键数量
- FLUSHDB: 清空数据库

教学要点：
1. 这些命令适用于所有数据类型
2. PING 用于健康检查
3. EXPIRE 和 TTL 是 Redis 的核心特性
"""

from typing import Any
from .base import Command, CommandContext, command


@command
class PingCommand(Command):
    """
    PING 命令

    语法: PING [message]
    功能: 测试连接是否正常
    返回: 无参数时返回 "PONG"，有参数时返回参数本身

    教学要点：
    1. 用于健康检查和心跳检测
    2. 最简单的 Redis 命令
    """

    @property
    def name(self) -> str:
        return "PING"

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        if ctx.args:
            return ctx.args[0]
        return "PONG"


@command
class EchoCommand(Command):
    """
    ECHO 命令

    语法: ECHO message
    功能: 回显消息
    返回: 消息本身
    """

    @property
    def name(self) -> str:
        return "ECHO"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        return ctx.args[0]


@command
class KeysCommand(Command):
    """
    KEYS 命令

    语法: KEYS pattern
    功能: 查找匹配模式的所有键
    返回: 键列表

    教学要点：
    1. 支持简单的通配符 *
    2. 生产环境慎用：会阻塞服务器
    3. 应该使用 SCAN 命令代替（流式迭代）
    """

    @property
    def name(self) -> str:
        return "KEYS"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        pattern = ctx.args[0].decode("utf-8")
        keys = await ctx.store.keys(pattern)
        return [k.encode("utf-8") for k in keys]


@command
class TypeCommand(Command):
    """
    TYPE 命令

    语法: TYPE key
    功能: 获取键的数据类型
    返回: string, list, hash, set, zset, none

    教学要点：
    1. 用于判断键的类型，避免类型错误
    2. 键不存在返回 "none"
    """

    @property
    def name(self) -> str:
        return "TYPE"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        data_type = await ctx.store.get_type(key)

        if data_type is None:
            return "none"

        return data_type.value


@command
class ExpireCommand(Command):
    """
    EXPIRE 命令

    语法: EXPIRE key seconds
    功能: 设置键的过期时间
    返回: 1 表示成功，0 表示键不存在

    教学要点：
    1. 过期时间是相对的（从现在开始计算）
    2. 过期后键会自动删除
    3. 可以用 TTL 命令查看剩余时间
    4. 常用于缓存、会话管理等
    """

    @property
    def name(self) -> str:
        return "EXPIRE"

    @property
    def min_args(self) -> int:
        return 2

    @property
    def max_args(self) -> int | None:
        return 2

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        seconds = int(ctx.args[1])

        if seconds <= 0:
            # 负数或 0 表示立即删除
            await ctx.store.delete(key)
            return 1

        success = await ctx.store.expire(key, seconds)
        return 1 if success else 0


@command
class TTLCommand(Command):
    """
    TTL 命令

    语法: TTL key
    功能: 获取键的剩余生存时间（秒）
    返回:
        - 正整数：剩余秒数
        - -1：键存在但没有过期时间
        - -2：键不存在

    教学要点：
    1. Time To Live 的缩写
    2. 返回值的特殊含义需要记住
    3. 配合 EXPIRE 使用
    """

    @property
    def name(self) -> str:
        return "TTL"

    @property
    def min_args(self) -> int:
        return 1

    @property
    def max_args(self) -> int | None:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        return await ctx.store.ttl(key)


@command
class DBSizeCommand(Command):
    """
    DBSIZE 命令

    语法: DBSIZE
    功能: 返回数据库中键的数量
    返回: 键数量

    教学要点：
    1. O(1) 操作，不会遍历所有键
    2. 会自动清理过期键
    """

    @property
    def name(self) -> str:
        return "DBSIZE"

    async def execute(self, ctx: CommandContext) -> Any:
        return await ctx.store.dbsize()


@command
class FlushDBCommand(Command):
    """
    FLUSHDB 命令

    语法: FLUSHDB
    功能: 清空当前数据库的所有键
    返回: OK

    教学要点：
    1. 危险操作：会删除所有数据
    2. 同步操作：会阻塞服务器
    3. 生产环境应该有权限控制
    """

    @property
    def name(self) -> str:
        return "FLUSHDB"

    async def execute(self, ctx: CommandContext) -> Any:
        await ctx.store.flushdb()
        return "OK"


@command
class CommandCommand(Command):
    """
    COMMAND 命令

    语法:
        COMMAND
        COMMAND COUNT
        COMMAND INFO cmd1 [cmd2 ...]

    功能: 返回所有支持的命令信息或子命令结果
    返回: 命令信息数组或命令数量

    教学要点：
    1. Redis 的 COMMAND 命令支持多个子命令
    2. COMMAND - 返回所有命令的详细信息
    3. COMMAND COUNT - 返回命令数量
    4. COMMAND INFO - 返回指定命令的信息
    5. 格式：[命令名, arity, flags, first_key, last_key, step, ...]

    Redis COMMAND 格式：
    - 命令名（字符串）
    - arity（整数）：参数数量，负数表示至少需要的参数数
    - flags（数组）：命令标志，如 readonly, write 等
    - first_key（整数）：第一个键参数的位置
    - last_key（整数）：最后一个键参数的位置
    - step（整数）：键参数的步长
    """

    @property
    def name(self) -> str:
        return "COMMAND"

    @property
    def min_args(self) -> int:
        return 0  # COMMAND 可以没有参数

    async def execute(self, ctx: CommandContext) -> Any:
        from .base import registry

        # 检查是否有子命令
        if ctx.args:
            subcommand = ctx.args[0].decode("utf-8").upper()

            if subcommand == "COUNT":
                # COMMAND COUNT - 返回命令数量
                return len(registry.list_commands())

            elif subcommand == "INFO":
                # COMMAND INFO cmd1 [cmd2 ...] - 返回指定命令的信息
                if len(ctx.args) < 2:
                    raise ValueError("ERR wrong number of arguments for COMMAND INFO")

                result = []
                for i in range(1, len(ctx.args)):
                    cmd_name = ctx.args[i].decode("utf-8").upper()
                    cmd = registry.get(cmd_name)
                    if cmd:
                        cmd_info = self._get_command_info(cmd_name)
                        result.append(cmd_info)
                    else:
                        # 命令不存在，返回 null
                        result.append(None)
                return result

            else:
                raise ValueError(f"ERR Unknown subcommand '{subcommand}'. Try COMMAND HELP.")

        # 没有子命令，返回所有命令信息
        commands = registry.list_commands()
        result = []
        for cmd_name in commands:
            cmd_info = self._get_command_info(cmd_name)
            result.append(cmd_info)

        return result

    def _get_command_info(self, cmd_name: str) -> list:
        """
        获取单个命令的信息

        返回格式：[name, arity, flags, first_key, last_key, step]
        """
        return [
            cmd_name.encode("utf-8"),  # 命令名
            -1,  # arity: -1 表示可变参数
            [],  # flags: 空数组（简化实现）
            0,   # first_key: 0 表示没有键参数（简化）
            0,   # last_key
            0,   # step
        ]

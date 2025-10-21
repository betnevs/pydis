"""
数据存储引擎

这个模块实现了 Redis 的内存数据存储，支持多种数据类型和过期管理。

设计要点：
1. 使用 Python 原生数据结构实现 Redis 数据类型
2. 类型安全：每个键都有类型标记，防止类型混用
3. 过期管理：使用时间戳跟踪过期时间
4. 线程安全：使用 asyncio.Lock 保护并发访问
"""

import asyncio
import time
from typing import Any, Set as PySet
from enum import Enum
from collections import deque
from dataclasses import dataclass


class DataType(Enum):
    """
    Redis 数据类型枚举

    教学要点：
    1. 使用枚举（Enum）而不是字符串，提供类型安全和 IDE 支持
    2. 每个键在存储时都会标记其类型，防止类型错误
    """

    STRING = "string"
    LIST = "list"
    HASH = "hash"
    SET = "set"
    ZSET = "zset"


@dataclass
class StoredValue:
    """
    存储值的包装类

    教学要点：
    1. 使用 @dataclass 简化数据类的定义
    2. 每个存储的值都包含：数据本身、类型、过期时间
    3. 这种设计使得类型检查和过期管理变得简单
    """

    data: Any  # 实际存储的数据
    data_type: DataType  # 数据类型
    expires_at: float | None = None  # 过期时间戳（None 表示永不过期）

    def is_expired(self) -> bool:
        """
        检查值是否已过期

        教学要点：
        1. 使用时间戳（Unix timestamp）而不是 datetime，性能更好
        2. None 表示永不过期
        3. 惰性删除：只在访问时检查是否过期
        """
        if self.expires_at is None:
            return False
        return time.time() > self.expires_at


class Store:
    """
    Redis 数据存储引擎

    这是整个 Redis 实现的核心，负责：
    1. 存储和检索数据
    2. 类型检查和转换
    3. 过期键的管理
    4. 并发访问控制

    教学要点：
    1. 单例模式：整个服务器共享一个 Store 实例
    2. 使用 asyncio.Lock 确保并发安全
    3. 所有方法都是 async，支持高并发
    """

    def __init__(self):
        """
        初始化存储引擎

        教学要点：
        1. self._data: 主存储字典，键 -> StoredValue
        2. self._lock: 异步锁，保护并发访问
        3. 未来可以添加更多索引（如按过期时间排序）
        """
        self._data: dict[str, StoredValue] = {}
        self._lock = asyncio.Lock()

    async def _cleanup_expired(self, key: str) -> bool:
        """
        清理过期的键

        教学要点：
        1. 惰性删除策略：只在访问时检查和删除
        2. 这比定时扫描更高效，避免了无用的清理工作
        3. 返回 True 表示键已过期并被删除
        """
        if key in self._data and self._data[key].is_expired():
            del self._data[key]
            return True
        return False

    async def exists(self, key: str) -> bool:
        """检查键是否存在（会自动清理过期键）"""
        async with self._lock:
            await self._cleanup_expired(key)
            return key in self._data

    async def get_type(self, key: str) -> DataType | None:
        """获取键的数据类型"""
        async with self._lock:
            await self._cleanup_expired(key)
            if key in self._data:
                return self._data[key].data_type
            return None

    async def delete(self, *keys: str) -> int:
        """
        删除一个或多个键

        Args:
            *keys: 要删除的键列表

        Returns:
            实际删除的键数量

        教学要点：
        1. 使用 *args 支持批量删除（Redis DEL 命令的行为）
        2. 返回删除数量，不是 True/False
        """
        async with self._lock:
            count = 0
            for key in keys:
                if key in self._data:
                    del self._data[key]
                    count += 1
            return count

    async def expire(self, key: str, seconds: int) -> bool:
        """
        设置键的过期时间

        Args:
            key: 键名
            seconds: 过期秒数

        Returns:
            成功返回 True，键不存在返回 False

        教学要点：
        1. 使用相对时间（秒数）转换为绝对时间（时间戳）
        2. 这样存储更高效，检查时只需比较时间戳
        """
        async with self._lock:
            await self._cleanup_expired(key)
            if key not in self._data:
                return False

            self._data[key].expires_at = time.time() + seconds
            return True

    async def ttl(self, key: str) -> int:
        """
        获取键的剩余生存时间

        Returns:
            剩余秒数，-1 表示永不过期，-2 表示键不存在

        教学要点：
        1. Redis 的 TTL 命令返回约定：-1 和 -2 有特殊含义
        2. 需要精确计算剩余时间，避免时间漂移
        """
        async with self._lock:
            await self._cleanup_expired(key)
            if key not in self._data:
                return -2

            stored_value = self._data[key]
            if stored_value.expires_at is None:
                return -1

            remaining = int(stored_value.expires_at - time.time())
            return max(0, remaining)

    # ==================== String 操作 ====================

    async def set_string(
        self, key: str, value: bytes, ex: int | None = None, nx: bool = False, xx: bool = False
    ) -> bool:
        """
        设置字符串值

        Args:
            key: 键名
            value: 值（字节串）
            ex: 过期时间（秒）
            nx: 仅在键不存在时设置（SET NX）
            xx: 仅在键存在时设置（SET XX）

        Returns:
            成功返回 True，条件不满足返回 False

        教学要点：
        1. Redis 的 SET 命令支持多种选项，这里实现了常用的几个
        2. NX 和 XX 是互斥的，用于实现分布式锁等高级功能
        3. ex 参数用于原子地设置值和过期时间
        """
        async with self._lock:
            await self._cleanup_expired(key)

            # NX: 仅在键不存在时设置
            if nx and key in self._data:
                return False

            # XX: 仅在键存在时设置
            if xx and key not in self._data:
                return False

            # 计算过期时间
            expires_at = None
            if ex is not None:
                expires_at = time.time() + ex

            # 存储值
            self._data[key] = StoredValue(
                data=value, data_type=DataType.STRING, expires_at=expires_at
            )
            return True

    async def get_string(self, key: str) -> bytes | None:
        """
        获取字符串值

        Returns:
            键的值，键不存在或类型错误返回 None

        教学要点：
        1. 类型检查：确保键的类型是 STRING
        2. 返回 None 而不是抛异常，符合 Redis 行为
        """
        async with self._lock:
            await self._cleanup_expired(key)

            if key not in self._data:
                return None

            stored = self._data[key]
            if stored.data_type != DataType.STRING:
                raise TypeError(f"WRONGTYPE Operation against a key holding the wrong kind of value")

            return stored.data

    async def incr(self, key: str, delta: int = 1) -> int:
        """
        整数增加

        Args:
            key: 键名
            delta: 增量（可以是负数用于 DECR）

        Returns:
            增加后的值

        教学要点：
        1. Redis 的 INCR 命令如果键不存在，会将其初始化为 0
        2. 如果值不是整数格式，会报错
        3. 这是 Redis 实现原子计数器的基础
        """
        async with self._lock:
            await self._cleanup_expired(key)

            # 键不存在，初始化为 0
            if key not in self._data:
                self._data[key] = StoredValue(data=b"0", data_type=DataType.STRING)

            stored = self._data[key]
            if stored.data_type != DataType.STRING:
                raise TypeError("WRONGTYPE Operation against a key holding the wrong kind of value")

            # 解析当前值
            try:
                current_value = int(stored.data)
            except ValueError:
                raise ValueError("ERR value is not an integer or out of range")

            # 增加并保存
            new_value = current_value + delta
            stored.data = str(new_value).encode()

            return new_value

    # ==================== List 操作 ====================

    async def _get_or_create_list(self, key: str) -> deque:
        """
        获取或创建列表

        教学要点：
        1. 辅助方法，用于减少代码重复
        2. 如果键不存在，创建空列表
        3. 如果键存在但类型不对，抛出异常
        """
        if key not in self._data:
            self._data[key] = StoredValue(data=deque(), data_type=DataType.LIST)

        stored = self._data[key]
        if stored.data_type != DataType.LIST:
            raise TypeError("WRONGTYPE Operation against a key holding the wrong kind of value")

        return stored.data

    async def lpush(self, key: str, *values: bytes) -> int:
        """
        从左侧插入列表

        教学要点：
        1. 使用 deque（双端队列）实现 List，左右插入都是 O(1)
        2. 支持批量插入多个值
        3. 返回插入后的列表长度
        """
        async with self._lock:
            await self._cleanup_expired(key)
            lst = await self._get_or_create_list(key)

            for value in values:
                lst.appendleft(value)

            return len(lst)

    async def rpush(self, key: str, *values: bytes) -> int:
        """从右侧插入列表"""
        async with self._lock:
            await self._cleanup_expired(key)
            lst = await self._get_or_create_list(key)

            for value in values:
                lst.append(value)

            return len(lst)

    async def lpop(self, key: str) -> bytes | None:
        """从左侧弹出元素"""
        async with self._lock:
            await self._cleanup_expired(key)

            if key not in self._data:
                return None

            stored = self._data[key]
            if stored.data_type != DataType.LIST:
                raise TypeError("WRONGTYPE Operation against a key holding the wrong kind of value")

            lst = stored.data
            if not lst:
                return None

            return lst.popleft()

    async def rpop(self, key: str) -> bytes | None:
        """从右侧弹出元素"""
        async with self._lock:
            await self._cleanup_expired(key)

            if key not in self._data:
                return None

            stored = self._data[key]
            if stored.data_type != DataType.LIST:
                raise TypeError("WRONGTYPE Operation against a key holding the wrong kind of value")

            lst = stored.data
            if not lst:
                return None

            return lst.pop()

    async def lrange(self, key: str, start: int, stop: int) -> list[bytes]:
        """
        获取列表范围

        教学要点：
        1. Redis 的索引支持负数（-1 表示最后一个元素）
        2. 范围是闭区间 [start, stop]，包含两端
        3. 超出范围不报错，自动裁剪
        """
        async with self._lock:
            await self._cleanup_expired(key)

            if key not in self._data:
                return []

            stored = self._data[key]
            if stored.data_type != DataType.LIST:
                raise TypeError("WRONGTYPE Operation against a key holding the wrong kind of value")

            lst = list(stored.data)
            length = len(lst)

            # 处理负索引
            if start < 0:
                start = max(0, length + start)
            if stop < 0:
                stop = length + stop

            # Redis 的范围是闭区间
            return lst[start : stop + 1]

    async def llen(self, key: str) -> int:
        """获取列表长度"""
        async with self._lock:
            await self._cleanup_expired(key)

            if key not in self._data:
                return 0

            stored = self._data[key]
            if stored.data_type != DataType.LIST:
                raise TypeError("WRONGTYPE Operation against a key holding the wrong kind of value")

            return len(stored.data)

    # ==================== Hash 操作 ====================

    async def _get_or_create_hash(self, key: str) -> dict:
        """获取或创建哈希表"""
        if key not in self._data:
            self._data[key] = StoredValue(data={}, data_type=DataType.HASH)

        stored = self._data[key]
        if stored.data_type != DataType.HASH:
            raise TypeError("WRONGTYPE Operation against a key holding the wrong kind of value")

        return stored.data

    async def hset(self, key: str, field: bytes, value: bytes) -> int:
        """
        设置哈希字段

        Returns:
            1 表示新字段，0 表示更新已有字段

        教学要点：
        1. Redis Hash 用于存储对象，如用户信息
        2. 字段级别的操作，比整个对象序列化更高效
        """
        async with self._lock:
            await self._cleanup_expired(key)
            hash_data = await self._get_or_create_hash(key)

            is_new = field not in hash_data
            hash_data[field] = value

            return 1 if is_new else 0

    async def hget(self, key: str, field: bytes) -> bytes | None:
        """获取哈希字段值"""
        async with self._lock:
            await self._cleanup_expired(key)

            if key not in self._data:
                return None

            stored = self._data[key]
            if stored.data_type != DataType.HASH:
                raise TypeError("WRONGTYPE Operation against a key holding the wrong kind of value")

            return stored.data.get(field)

    async def hgetall(self, key: str) -> dict[bytes, bytes]:
        """获取所有哈希字段和值"""
        async with self._lock:
            await self._cleanup_expired(key)

            if key not in self._data:
                return {}

            stored = self._data[key]
            if stored.data_type != DataType.HASH:
                raise TypeError("WRONGTYPE Operation against a key holding the wrong kind of value")

            return dict(stored.data)

    async def hdel(self, key: str, *fields: bytes) -> int:
        """删除哈希字段"""
        async with self._lock:
            await self._cleanup_expired(key)

            if key not in self._data:
                return 0

            stored = self._data[key]
            if stored.data_type != DataType.HASH:
                raise TypeError("WRONGTYPE Operation against a key holding the wrong kind of value")

            count = 0
            for field in fields:
                if field in stored.data:
                    del stored.data[field]
                    count += 1

            return count

    async def hexists(self, key: str, field: bytes) -> bool:
        """检查哈希字段是否存在"""
        async with self._lock:
            await self._cleanup_expired(key)

            if key not in self._data:
                return False

            stored = self._data[key]
            if stored.data_type != DataType.HASH:
                return False

            return field in stored.data

    # ==================== Set 操作 ====================

    async def _get_or_create_set(self, key: str) -> PySet[bytes]:
        """获取或创建集合"""
        if key not in self._data:
            self._data[key] = StoredValue(data=set(), data_type=DataType.SET)

        stored = self._data[key]
        if stored.data_type != DataType.SET:
            raise TypeError("WRONGTYPE Operation against a key holding the wrong kind of value")

        return stored.data

    async def sadd(self, key: str, *members: bytes) -> int:
        """
        添加集合成员

        Returns:
            实际添加的成员数量（已存在的不计）

        教学要点：
        1. 使用 Python 的 set 实现，自动去重
        2. 成员查找是 O(1)，性能很好
        """
        async with self._lock:
            await self._cleanup_expired(key)
            s = await self._get_or_create_set(key)

            before = len(s)
            s.update(members)
            after = len(s)

            return after - before

    async def srem(self, key: str, *members: bytes) -> int:
        """删除集合成员"""
        async with self._lock:
            await self._cleanup_expired(key)

            if key not in self._data:
                return 0

            stored = self._data[key]
            if stored.data_type != DataType.SET:
                raise TypeError("WRONGTYPE Operation against a key holding the wrong kind of value")

            count = 0
            for member in members:
                if member in stored.data:
                    stored.data.remove(member)
                    count += 1

            return count

    async def sismember(self, key: str, member: bytes) -> bool:
        """检查成员是否在集合中"""
        async with self._lock:
            await self._cleanup_expired(key)

            if key not in self._data:
                return False

            stored = self._data[key]
            if stored.data_type != DataType.SET:
                return False

            return member in stored.data

    async def smembers(self, key: str) -> PySet[bytes]:
        """获取所有集合成员"""
        async with self._lock:
            await self._cleanup_expired(key)

            if key not in self._data:
                return set()

            stored = self._data[key]
            if stored.data_type != DataType.SET:
                raise TypeError("WRONGTYPE Operation against a key holding the wrong kind of value")

            return set(stored.data)

    async def scard(self, key: str) -> int:
        """获取集合成员数量"""
        async with self._lock:
            await self._cleanup_expired(key)

            if key not in self._data:
                return 0

            stored = self._data[key]
            if stored.data_type != DataType.SET:
                return 0

            return len(stored.data)

    # ==================== 通用操作 ====================

    async def keys(self, pattern: str = "*") -> list[str]:
        """
        获取所有键（支持简单的 * 通配符）

        教学要点：
        1. 生产环境中 KEYS 命令很危险，会阻塞服务器
        2. 这里仅实现简单版本用于调试
        3. 生产环境应该用 SCAN 命令（流式迭代）
        """
        async with self._lock:
            # 清理所有过期键
            expired_keys = [k for k in self._data.keys() if self._data[k].is_expired()]
            for k in expired_keys:
                del self._data[k]

            # 简单的通配符支持
            if pattern == "*":
                return list(self._data.keys())
            else:
                # 这里可以实现更复杂的模式匹配
                return [k for k in self._data.keys() if pattern in k]

    async def dbsize(self) -> int:
        """返回数据库中键的数量"""
        async with self._lock:
            # 清理过期键
            expired_keys = [k for k in self._data.keys() if self._data[k].is_expired()]
            for k in expired_keys:
                del self._data[k]

            return len(self._data)

    async def flushdb(self) -> None:
        """清空数据库"""
        async with self._lock:
            self._data.clear()

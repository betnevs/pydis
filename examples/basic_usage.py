"""
PyDis 基础使用示例

这个示例展示如何使用 Python Redis 客户端连接到 PyDis 服务器。

运行步骤：
1. 先启动 PyDis 服务器: python main.py
2. 安装 redis 客户端: uv add redis
3. 运行这个示例: python examples/basic_usage.py

教学要点：
1. PyDis 完全兼容 Redis 协议，可以使用任何 Redis 客户端
2. 这里使用官方的 redis-py 库
3. 所有操作都是异步的，性能很好
"""

import asyncio
import redis.asyncio as redis


async def string_operations():
    """字符串操作示例"""
    print("\n" + "=" * 50)
    print("字符串操作示例")
    print("=" * 50)

    # 连接到 PyDis
    client = redis.Redis(host="127.0.0.1", port=6379, decode_responses=True)

    try:
        # 1. SET 和 GET
        print("\n1. SET 和 GET 操作")
        await client.set("name", "PyDis")
        name = await client.get("name")
        print(f"   GET name: {name}")

        # 2. SET 带过期时间
        print("\n2. SET 带过期时间（EX）")
        await client.set("temp_key", "temporary", ex=10)
        ttl = await client.ttl("temp_key")
        print(f"   TTL temp_key: {ttl} 秒")

        # 3. INCR 和 DECR
        print("\n3. INCR 和 DECR（原子计数）")
        await client.set("counter", 0)
        await client.incr("counter")
        await client.incr("counter")
        counter = await client.get("counter")
        print(f"   Counter: {counter}")

        await client.decr("counter")
        counter = await client.get("counter")
        print(f"   Counter after DECR: {counter}")

        # 4. APPEND
        print("\n4. APPEND（追加字符串）")
        await client.set("message", "Hello")
        await client.append("message", " World!")
        message = await client.get("message")
        print(f"   Message: {message}")

    finally:
        await client.aclose()


async def list_operations():
    """列表操作示例"""
    print("\n" + "=" * 50)
    print("列表操作示例")
    print("=" * 50)

    client = redis.Redis(host="127.0.0.1", port=6379, decode_responses=True)

    try:
        # 1. LPUSH 和 RPUSH
        print("\n1. LPUSH 和 RPUSH（两端插入）")
        await client.delete("tasks")  # 清空列表
        await client.rpush("tasks", "task1", "task2", "task3")
        await client.lpush("tasks", "urgent_task")

        # 2. LRANGE
        print("\n2. LRANGE（获取范围）")
        tasks = await client.lrange("tasks", 0, -1)
        print(f"   所有任务: {tasks}")

        # 3. LPOP 和 RPOP
        print("\n3. LPOP 和 RPOP（弹出元素）")
        first = await client.lpop("tasks")
        last = await client.rpop("tasks")
        print(f"   弹出的第一个: {first}")
        print(f"   弹出的最后一个: {last}")

        remaining = await client.lrange("tasks", 0, -1)
        print(f"   剩余任务: {remaining}")

        # 4. LLEN
        print("\n4. LLEN（列表长度）")
        length = await client.llen("tasks")
        print(f"   列表长度: {length}")

    finally:
        await client.aclose()


async def hash_operations():
    """哈希表操作示例"""
    print("\n" + "=" * 50)
    print("哈希表操作示例")
    print("=" * 50)

    client = redis.Redis(host="127.0.0.1", port=6379, decode_responses=True)

    try:
        # 1. HSET 和 HGET
        print("\n1. HSET 和 HGET（设置和获取字段）")
        await client.hset("user:1001", "name", "Alice")
        await client.hset("user:1001", "age", "25")
        await client.hset("user:1001", "city", "Beijing")

        name = await client.hget("user:1001", "name")
        age = await client.hget("user:1001", "age")
        print(f"   Name: {name}, Age: {age}")

        # 2. HGETALL
        print("\n2. HGETALL（获取所有字段）")
        user = await client.hgetall("user:1001")
        print(f"   User: {user}")

        # 3. HEXISTS
        print("\n3. HEXISTS（检查字段是否存在）")
        exists = await client.hexists("user:1001", "email")
        print(f"   字段 'email' 存在: {exists}")

        # 4. HDEL
        print("\n4. HDEL（删除字段）")
        await client.hdel("user:1001", "city")
        user = await client.hgetall("user:1001")
        print(f"   删除 city 后: {user}")

    finally:
        await client.aclose()


async def set_operations():
    """集合操作示例"""
    print("\n" + "=" * 50)
    print("集合操作示例")
    print("=" * 50)

    client = redis.Redis(host="127.0.0.1", port=6379, decode_responses=True)

    try:
        # 1. SADD
        print("\n1. SADD（添加成员）")
        await client.delete("tags")
        await client.sadd("tags", "python", "redis", "asyncio")
        await client.sadd("tags", "python")  # 重复添加不会改变集合

        # 2. SMEMBERS
        print("\n2. SMEMBERS（获取所有成员）")
        tags = await client.smembers("tags")
        print(f"   Tags: {tags}")

        # 3. SISMEMBER
        print("\n3. SISMEMBER（检查成员）")
        is_member = await client.sismember("tags", "python")
        print(f"   'python' 在集合中: {is_member}")

        # 4. SCARD
        print("\n4. SCARD（集合大小）")
        size = await client.scard("tags")
        print(f"   集合大小: {size}")

        # 5. SREM
        print("\n5. SREM（删除成员）")
        await client.srem("tags", "asyncio")
        tags = await client.smembers("tags")
        print(f"   删除后的 tags: {tags}")

    finally:
        await client.aclose()


async def expiration_demo():
    """过期机制示例"""
    print("\n" + "=" * 50)
    print("过期机制示例")
    print("=" * 50)

    client = redis.Redis(host="127.0.0.1", port=6379, decode_responses=True)

    try:
        # 1. SET 带过期时间
        print("\n1. 设置 5 秒过期的键")
        await client.set("session:abc123", "user_data", ex=5)

        # 2. 检查 TTL
        print("\n2. 检查 TTL")
        for i in range(6):
            ttl = await client.ttl("session:abc123")
            exists = await client.exists("session:abc123")
            print(f"   第 {i + 1} 秒: TTL={ttl}, EXISTS={exists}")
            await asyncio.sleep(1)

        # 3. EXPIRE 命令
        print("\n3. 使用 EXPIRE 命令")
        await client.set("data", "important")
        await client.expire("data", 3)
        ttl = await client.ttl("data")
        print(f"   设置过期时间后 TTL: {ttl}")

    finally:
        await client.aclose()


async def main():
    """主函数"""
    print("\n" + "=" * 50)
    print("PyDis 使用示例")
    print("=" * 50)
    print("\n确保 PyDis 服务器正在运行：python main.py\n")

    try:
        # 测试连接
        client = redis.Redis(host="127.0.0.1", port=6379)
        await client.ping()
        print("✓ 成功连接到 PyDis 服务器\n")
        await client.aclose()

        # 运行各种示例
        await string_operations()
        await list_operations()
        await hash_operations()
        await set_operations()
        await expiration_demo()

        print("\n" + "=" * 50)
        print("所有示例运行完成！")
        print("=" * 50 + "\n")

    except redis.ConnectionError:
        print("❌ 无法连接到 PyDis 服务器")
        print("   请先运行: python main.py")
    except Exception as e:
        print(f"❌ 错误: {e}")


if __name__ == "__main__":
    asyncio.run(main())

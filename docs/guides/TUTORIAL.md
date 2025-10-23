# PyDis 教程：从零构建 Redis

这是一个完整的教程，带你从零开始理解和构建一个生产级的 Redis 实现。

## 目录

1. [项目概述](#项目概述)
2. [核心概念](#核心概念)
3. [实现步骤](#实现步骤)
4. [使用示例](#使用示例)
5. [高级主题](#高级主题)

## 项目概述

**PyDis** 是一个使用 Python 3.12+ 和 asyncio 实现的 Redis 服务器，包含：
- ✅ 38 个 Redis 命令
- ✅ 4 种数据类型（String, List, Hash, Set）
- ✅ TTL 过期管理
- ✅ 完整的 RESP 协议支持
- ✅ 异步高并发处理

## 核心概念

### 1. 为什么要实现 Redis？

**学习价值**：
1. **理解网络协议**：Redis 使用简单的 RESP 协议
2. **掌握异步编程**：asyncio 是 Python 的核心技能
3. **学习数据结构**：理解各种数据结构的应用场景
4. **系统设计**：分层架构、模块化设计
5. **生产级代码**：错误处理、日志、测试

### 2. RESP 协议详解

RESP (REdis Serialization Protocol) 是 Redis 的通信协议。

#### 为什么需要协议？

客户端和服务器需要一种**约定的格式**来交换数据：

```
客户端想说："给我 key 的值"
但网络只能传输字节：b"GET key"？
服务器收到后怎么解析？
```

RESP 提供了标准化的解决方案。

#### RESP 的 5 种数据类型

1. **Simple String（简单字符串）**
```
格式: +内容\r\n
示例: +OK\r\n
用途: 简单的状态响应
```

2. **Error（错误）**
```
格式: -错误信息\r\n
示例: -ERR unknown command 'FOOBAR'\r\n
用途: 错误响应
```

3. **Integer（整数）**
```
格式: :数字\r\n
示例: :1000\r\n
用途: 数值响应（如计数、索引）
```

4. **Bulk String（批量字符串）**
```
格式: $长度\r\n内容\r\n
示例: $6\r\nfoobar\r\n
用途: 二进制安全的字符串
特殊: $-1\r\n 表示 NULL
```

为什么需要长度？
```python
# 如果字符串包含 \r\n，怎么知道在哪里结束？
"Hello\r\nWorld"  # 没有长度，解析器会误判

# 有了长度就安全了
$12\r\nHello\r\nWorld\r\n
# 解析器先读长度 12，然后读取恰好 12 字节
```

5. **Array（数组）**
```
格式: *元素个数\r\n元素1元素2...
示例: *2\r\n$3\r\nfoo\r\n$3\r\nbar\r\n
用途: 命令参数、批量响应
```

#### 实际例子

**客户端发送 GET 命令**：
```
*2\r\n          # 数组，2 个元素
$3\r\nGET\r\n  # 第 1 个元素："GET"
$3\r\nkey\r\n  # 第 2 个元素："key"
```

**服务器响应值**：
```
$5\r\nvalue\r\n  # "value"
```

**服务器响应 NULL**：
```
$-1\r\n  # 键不存在
```

### 3. asyncio 异步编程

#### 为什么需要异步？

**传统同步方式**：
```python
# 每个客户端一个线程
def handle_client(socket):
    while True:
        data = socket.recv(1024)  # 阻塞！
        # 处理数据

# 1000 个客户端 = 1000 个线程
# 内存占用：1000 * 8MB = 8GB
# 线程切换开销巨大
```

**异步方式**：
```python
# 所有客户端共享一个线程
async def handle_client(reader, writer):
    while True:
        data = await reader.read(1024)  # 让出控制权
        # 处理数据

# 1000 个客户端 = 1000 个协程
# 内存占用：1000 * 2KB = 2MB
# 无需线程切换
```

#### asyncio 核心概念

1. **协程（Coroutine）**
```python
async def my_function():  # async 定义协程
    result = await other_coroutine()  # await 等待另一个协程
    return result
```

2. **事件循环（Event Loop）**
```python
# 事件循环负责调度协程
asyncio.run(main())  # 创建事件循环并运行
```

3. **并发执行**
```python
# 同时执行多个协程
results = await asyncio.gather(
    task1(),
    task2(),
    task3()
)
```

#### PyDis 中的异步流程

```python
# 1. 启动服务器
server = await asyncio.start_server(handle_client, host, port)

# 2. 每个连接创建一个协程
async def handle_client(reader, writer):
    while True:
        # 3. 异步读取（不阻塞其他客户端）
        request = await parser.parse_stream(reader)

        # 4. 异步处理（可能涉及 I/O）
        result = await execute_command(request)

        # 5. 异步写入（不阻塞其他客户端）
        writer.write(response)
        await writer.drain()
```

### 4. 数据结构设计

#### String（字符串）

**存储**：直接存储 bytes
```python
self._data["key"] = StoredValue(
    data=b"value",
    data_type=DataType.STRING
)
```

**操作**：
- GET: O(1)
- SET: O(1)
- INCR: O(1)（解析 + 加法 + 编码）

**应用场景**：
- 缓存：`SET user:1001 '{"name":"Alice"}'`
- 计数器：`INCR page_views`
- 分布式锁：`SET lock:resource 1 NX EX 10`

#### List（列表）

**存储**：使用 `collections.deque`
```python
from collections import deque

self._data["tasks"] = StoredValue(
    data=deque([b"task1", b"task2"]),
    data_type=DataType.LIST
)
```

**为什么用 deque？**
```python
# list 的问题
my_list = [1, 2, 3]
my_list.insert(0, 0)  # O(n) - 需要移动所有元素

# deque 的优势
my_deque = deque([1, 2, 3])
my_deque.appendleft(0)  # O(1) - 直接在头部插入
```

**操作**：
- LPUSH/RPUSH: O(1)
- LPOP/RPOP: O(1)
- LRANGE: O(n)

**应用场景**：
- 消息队列：`RPUSH queue job1` → `LPOP queue`
- 最新动态：`LPUSH feed:user1 post_id`
- 栈：`LPUSH stack item` → `LPOP stack`

#### Hash（哈希表）

**存储**：使用 Python `dict`
```python
self._data["user:1001"] = StoredValue(
    data={
        b"name": b"Alice",
        b"age": b"25",
        b"city": b"Beijing"
    },
    data_type=DataType.HASH
)
```

**操作**：
- HSET: O(1)
- HGET: O(1)
- HGETALL: O(n)

**应用场景**：
- 用户信息：`HSET user:1001 name Alice`
- 配置管理：`HSET config:app timeout 30`
- 购物车：`HSET cart:user1 item123 2`

#### Set（集合）

**存储**：使用 Python `set`
```python
self._data["tags"] = StoredValue(
    data={b"python", b"redis", b"asyncio"},
    data_type=DataType.SET
)
```

**操作**：
- SADD: O(1)
- SREM: O(1)
- SISMEMBER: O(1)
- SMEMBERS: O(n)

**应用场景**：
- 标签系统：`SADD article:1 python redis`
- 去重：`SADD unique_visitors user_id`
- 关注关系：`SADD followers:alice bob charlie`

### 5. 过期管理

#### 为什么需要过期？

**应用场景**：
- 缓存：`SET cache:data value EX 3600`（1 小时后过期）
- 会话：`SET session:abc123 user_data EX 1800`（30 分钟后过期）
- 验证码：`SET code:phone 123456 EX 300`（5 分钟后过期）

#### 过期策略

**1. 定时删除（不推荐）**
```python
# 每秒扫描所有键，删除过期的
while True:
    for key in all_keys():
        if is_expired(key):
            delete(key)
    await asyncio.sleep(1)

# 问题：浪费 CPU，键很多时性能差
```

**2. 惰性删除（PyDis 使用）**
```python
# 只在访问时检查
async def get_string(self, key: str):
    await self._cleanup_expired(key)  # 检查并删除过期键
    if key in self._data:
        return self._data[key].data
    return None

# 优点：按需删除，不浪费 CPU
# 缺点：过期键可能占用内存（直到被访问）
```

**3. 定期删除（生产环境）**
```python
# 每秒随机检查一部分键
while True:
    sample_keys = random.sample(all_keys(), 100)
    for key in sample_keys:
        if is_expired(key):
            delete(key)
    await asyncio.sleep(1)

# 折中方案：定期删除一部分 + 惰性删除
```

#### 时间存储

```python
# 使用 Unix 时间戳（秒）
import time

expires_at = time.time() + 3600  # 当前时间 + 1 小时

# 检查过期
if time.time() > expires_at:
    # 已过期
```

## 实现步骤

### 步骤 1：RESP 协议解析器

**目标**：能够解析和编码 RESP 格式的数据

```python
# 解析
parser = RESPParser()
result = await parser.parse_stream(reader)
# b"*2\r\n$3\r\nGET\r\n$3\r\nkey\r\n"
# → [b"GET", b"key"]

# 编码
response = RESPEncoder.encode(b"value")
# b"value" → b"$5\r\nvalue\r\n"
```

**关键点**：
- 异步读取（不阻塞）
- 递归解析（数组可以包含数组）
- 二进制安全（不能假设数据是文本）

### 步骤 2：数据存储引擎

**目标**：实现数据的存储、检索、类型检查、过期管理

```python
store = Store()

# String
await store.set_string("name", b"Alice")
value = await store.get_string("name")

# List
await store.lpush("tasks", b"task1")
await store.rpush("tasks", b"task2")

# Hash
await store.hset("user:1001", b"name", b"Alice")

# TTL
await store.expire("name", 60)  # 60 秒后过期
ttl = await store.ttl("name")  # 剩余时间
```

**关键点**：
- 类型安全（防止对 List 执行 GET）
- 并发安全（asyncio.Lock）
- 过期管理（时间戳）

### 步骤 3：命令系统

**目标**：实现 Redis 命令，自动注册和路由

```python
# 定义命令
@command
class GetCommand(Command):
    @property
    def name(self) -> str:
        return "GET"

    async def execute(self, ctx: CommandContext) -> Any:
        key = ctx.args[0].decode("utf-8")
        return await ctx.store.get_string(key)

# 自动注册到全局注册器
# 客户端发送 GET 命令时，自动路由到这里
```

**关键点**：
- 装饰器自动注册
- 参数验证
- 上下文传递

### 步骤 4：网络服务器

**目标**：监听 TCP 连接，处理客户端请求

```python
async def handle_client(reader, writer):
    while True:
        # 1. 接收请求
        request = await parser.parse_stream(reader)

        # 2. 执行命令
        ctx = CommandContext(store=store, args=request)
        result = await registry.execute(ctx)

        # 3. 发送响应
        response = RESPEncoder.encode(result)
        writer.write(response)
        await writer.drain()

# 启动服务器
server = await asyncio.start_server(handle_client, "127.0.0.1", 6379)
```

**关键点**：
- 每个连接一个协程
- 错误处理
- 优雅关闭

## 使用示例

### 启动服务器

```bash
# 默认配置
python main.py

# 自定义端口
python main.py --port 7000

# 允许远程连接
python main.py --host 0.0.0.0
```

### 使用 redis-cli 测试

```bash
$ redis-cli -p 6379

# String 操作
127.0.0.1:6379> SET name "PyDis"
OK
127.0.0.1:6379> GET name
"PyDis"
127.0.0.1:6379> INCR counter
(integer) 1

# List 操作
127.0.0.1:6379> LPUSH tasks "task1" "task2"
(integer) 2
127.0.0.1:6379> LRANGE tasks 0 -1
1) "task2"
2) "task1"

# Hash 操作
127.0.0.1:6379> HSET user:1001 name "Alice"
(integer) 1
127.0.0.1:6379> HGETALL user:1001
1) "name"
2) "Alice"

# 过期管理
127.0.0.1:6379> SET temp "data" EX 10
OK
127.0.0.1:6379> TTL temp
(integer) 8
```

### 使用 Python 客户端

```python
import asyncio
import redis.asyncio as redis


async def main():
    # 连接
    client = redis.Redis(host="127.0.0.1", port=6379, decode_responses=True)

    # String 操作
    await client.set("name", "PyDis")
    name = await client.get("name")
    print(f"Name: {name}")  # Name: PyDis

    # List 操作
    await client.rpush("tasks", "task1", "task2")
    tasks = await client.lrange("tasks", 0, -1)
    print(f"Tasks: {tasks}")  # Tasks: ['task1', 'task2']

    # Hash 操作
    await client.hset("user:1001", "name", "Alice")
    await client.hset("user:1001", "age", "25")
    user = await client.hgetall("user:1001")
    print(f"User: {user}")  # User: {'name': 'Alice', 'age': '25'}

    await client.aclose()


asyncio.run(main())
```

## 高级主题

### 1. 性能优化

#### 使用 uvloop

```python
import uvloop

# 替换默认的 asyncio 事件循环
asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())

# uvloop 是 C 实现，性能提升 2-4 倍
```

#### 连接池

```python
# 客户端使用连接池
client = redis.Redis(
    host="127.0.0.1",
    port=6379,
    max_connections=50  # 连接池大小
)
```

### 2. 持久化

#### RDB 快照

```python
class RDBPersistence:
    async def save_snapshot(self, store: Store, filename: str):
        """保存内存快照到文件"""
        import pickle

        data = {
            "version": 1,
            "data": store._data,
            "timestamp": time.time()
        }

        with open(filename, 'wb') as f:
            pickle.dump(data, f)

    async def load_snapshot(self, filename: str) -> Store:
        """从文件加载快照"""
        import pickle

        with open(filename, 'rb') as f:
            data = pickle.load(f)

        store = Store()
        store._data = data["data"]
        return store
```

#### AOF 日志

```python
class AOFPersistence:
    def __init__(self, filename: str):
        self.file = open(filename, 'ab')

    async def log_command(self, command: List[bytes]):
        """记录每个写命令"""
        # 以 RESP 格式写入
        resp_data = RESPEncoder.encode(command)
        self.file.write(resp_data)
        self.file.flush()  # 立即写入磁盘

    async def replay(self, store: Store):
        """重放命令恢复数据"""
        with open(self.filename, 'rb') as f:
            parser = RESPParser()
            while True:
                try:
                    command = await parser.parse_stream(f)
                    await execute_command(store, command)
                except EOFError:
                    break
```

### 3. 发布/订阅

```python
class PubSubManager:
    def __init__(self):
        self.channels = defaultdict(set)  # channel -> {clients}

    async def subscribe(self, client_id: str, channel: str):
        """订阅频道"""
        self.channels[channel].add(client_id)

    async def publish(self, channel: str, message: bytes):
        """发布消息"""
        subscribers = self.channels[channel]
        for client_id in subscribers:
            await self.send_to_client(client_id, message)

# SUBSCRIBE news
# PUBLISH news "Hello World"
```

### 4. 集群和分片

```python
class ShardingRouter:
    def __init__(self, nodes: List[str]):
        self.nodes = nodes

    def get_node(self, key: str) -> str:
        """一致性哈希选择节点"""
        hash_value = hash(key)
        node_index = hash_value % len(self.nodes)
        return self.nodes[node_index]

# 客户端请求 GET key1
# → 路由器计算 hash(key1) % 3 = 1
# → 转发到节点 1
```

## 总结

### 你学到了什么？

1. **网络协议设计**
   - RESP 协议的设计思想
   - 二进制安全的重要性
   - 协议的编码和解析

2. **异步编程**
   - asyncio 的工作原理
   - 协程和事件循环
   - 异步 I/O 的优势

3. **数据结构**
   - 不同数据结构的应用场景
   - Python 内置数据结构的特点
   - 时间复杂度的考虑

4. **系统设计**
   - 分层架构
   - 模块化设计
   - 单一职责原则

5. **生产级代码**
   - 错误处理
   - 日志记录
   - 类型安全
   - 测试策略

### 下一步？

1. **阅读源码**：理解每一行代码的作用
2. **运行测试**：看看各个模块如何工作
3. **添加功能**：尝试实现新的 Redis 命令
4. **性能测试**：使用 redis-benchmark 测试性能
5. **扩展项目**：添加持久化、集群等高级功能

### 推荐资源

- [Redis 官方文档](https://redis.io/documentation)
- [RESP 协议规范](https://redis.io/docs/reference/protocol-spec/)
- [asyncio 官方文档](https://docs.python.org/3/library/asyncio.html)
- [Python 类型提示](https://docs.python.org/3/library/typing.html)

---

**恭喜！** 你已经掌握了构建高性能数据库的核心技能。

PyDis 不仅是一个 Redis 实现，更是一个**学习现代 Python 开发的完整案例**。

# PyDis 架构设计文档

## 整体架构

PyDis 采用分层架构，从底层到上层分为：

```
┌─────────────────────────────────────┐
│         应用层 (main.py)            │
│     命令行参数解析、服务启动        │
└─────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────┐
│   网络层 (server/redis_server.py)  │
│   TCP 服务器、连接管理、协议处理    │
└─────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────┐
│    协议层 (protocol/resp.py)        │
│   RESP 编码器和解析器               │
└─────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────┐
│    命令层 (commands/*)              │
│   命令注册、路由、执行              │
└─────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────┐
│  存储层 (datastructures/store.py)   │
│   数据存储、类型管理、过期处理      │
└─────────────────────────────────────┘
```

## 核心模块详解

### 1. 协议层 (protocol/resp.py)

**职责**：
- RESP 协议的编码和解析
- 处理 Redis 客户端和服务器之间的数据传输

**关键类**：
- `RESPParser`：将字节流解析为 Python 对象
- `RESPEncoder`：将 Python 对象编码为 RESP 格式

**设计要点**：
```python
# 解析器使用异步流式处理，支持大数据
async def parse_stream(self, reader: asyncio.StreamReader) -> Any:
    type_byte = await reader.read(1)
    # 根据类型标识符调用对应的解析方法
    if type_byte == b"+":
        return await self._parse_simple_string(reader)
    # ...
```

**教学重点**：
- RESP 协议的 5 种数据类型
- 二进制安全的实现（Bulk String）
- 递归解析（Array 可以包含 Array）

### 2. 存储层 (datastructures/store.py)

**职责**：
- 数据的存储和检索
- 类型检查和转换
- 过期键的管理
- 并发访问控制

**关键类**：
- `DataType`：数据类型枚举
- `StoredValue`：存储值的包装类
- `Store`：核心存储引擎

**设计模式**：

1. **包装器模式**：
```python
@dataclass
class StoredValue:
    data: Any           # 实际数据
    data_type: DataType # 类型标记
    expires_at: Optional[float]  # 过期时间
```

2. **单例模式**：
- 整个服务器共享一个 Store 实例
- 所有客户端访问同一份数据

3. **策略模式**：
- 不同数据类型使用不同的 Python 数据结构
- String → bytes
- List → deque
- Hash → dict
- Set → set

**并发控制**：
```python
async def set_string(self, key: str, value: bytes) -> bool:
    async with self._lock:  # 使用异步锁保护
        self._data[key] = StoredValue(...)
```

**过期管理**：
- 惰性删除：只在访问时检查过期
- 时间戳存储：使用 Unix 时间戳，高效比较

**教学重点**：
- 为什么使用 deque 而不是 list（O(1) 两端操作）
- 异步锁的作用和使用
- 类型安全的重要性

### 3. 命令层 (commands/*)

**职责**：
- 定义命令接口
- 实现具体命令
- 命令注册和路由

**架构设计**：

1. **命令基类** (base.py)：
```python
class Command(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    async def execute(self, ctx: CommandContext) -> Any:
        pass
```

2. **装饰器模式**：
```python
@command
class GetCommand(Command):
    # 装饰器自动注册到全局注册器
    ...
```

3. **命令注册器**：
```python
class CommandRegistry:
    def __init__(self):
        self._commands: Dict[str, Command] = {}

    def register(self, command: Command) -> None:
        self._commands[command.name.upper()] = command
```

**命令分类**：
- `string_commands.py`：10 个字符串命令
- `list_commands.py`：6 个列表命令
- `hash_commands.py`：8 个哈希命令
- `set_commands.py`：5 个集合命令
- `generic_commands.py`：9 个通用命令

**扩展新命令**：
```python
@command
class NewCommand(Command):
    @property
    def name(self) -> str:
        return "NEWCMD"

    @property
    def min_args(self) -> int:
        return 1

    async def execute(self, ctx: CommandContext) -> Any:
        # 实现命令逻辑
        return "OK"
```

**教学重点**：
- 抽象基类（ABC）的使用
- 装饰器的工作原理
- 命令参数验证的最佳实践

### 4. 网络层 (server/redis_server.py)

**职责**：
- TCP 服务器管理
- 客户端连接处理
- 请求解析和响应编码
- 错误处理和日志记录

**核心流程**：

```python
async def handle_client(self, reader, writer):
    # 1. 解析请求
    request = await parser.parse_stream(reader)

    # 2. 创建上下文
    ctx = CommandContext(store=self.store, args=request)

    # 3. 执行命令
    result = await registry.execute(ctx)

    # 4. 编码响应
    response = RESPEncoder.encode(result)

    # 5. 发送响应
    writer.write(response)
    await writer.drain()
```

**异步 I/O 优势**：
```python
# asyncio.start_server 创建 TCP 服务器
self.server = await asyncio.start_server(
    self.handle_client,  # 每个连接的处理函数
    self.host,
    self.port
)

# 每个客户端在独立的协程中运行
# 可以同时处理数千个连接
```

**错误处理策略**：
1. 协议错误 → 发送错误响应
2. 命令错误 → 发送错误响应
3. 未知错误 → 记录日志并发送通用错误

**教学重点**：
- asyncio 的事件循环机制
- StreamReader 和 StreamWriter 的使用
- 优雅关闭连接的重要性
- 日志记录的最佳实践

## 数据流示例

### GET 命令的完整流程

```
客户端                服务器
  │                    │
  │  *2\r\n            │  1. 接收 RESP 数据
  │  $3\r\nGET\r\n     │
  │  $3\r\nkey\r\n     │
  ├───────────────────>│
  │                    │
  │                    │  2. RESPParser 解析
  │                    │     → [b"GET", b"key"]
  │                    │
  │                    │  3. CommandRegistry 查找
  │                    │     → GetCommand
  │                    │
  │                    │  4. GetCommand.execute()
  │                    │     → store.get_string("key")
  │                    │     → b"value"
  │                    │
  │                    │  5. RESPEncoder 编码
  │                    │     → $5\r\nvalue\r\n
  │                    │
  │  $5\r\nvalue\r\n   │  6. 发送响应
  │<───────────────────┤
  │                    │
```

### SET 命令的完整流程

```
客户端                服务器
  │                    │
  │  *3\r\n            │  1. 接收 RESP 数据
  │  $3\r\nSET\r\n     │
  │  $3\r\nkey\r\n     │
  │  $5\r\nvalue\r\n   │
  ├───────────────────>│
  │                    │
  │                    │  2. RESPParser 解析
  │                    │     → [b"SET", b"key", b"value"]
  │                    │
  │                    │  3. SetCommand.execute()
  │                    │     → store.set_string("key", b"value")
  │                    │
  │                    │  4. Store 加锁
  │                    │     async with self._lock:
  │                    │         self._data["key"] = StoredValue(...)
  │                    │
  │                    │  5. RESPEncoder 编码
  │                    │     → +OK\r\n
  │                    │
  │  +OK\r\n           │  6. 发送响应
  │<───────────────────┤
  │                    │
```

## 性能优化要点

### 1. 异步 I/O

**问题**：传统同步 I/O 会阻塞线程
**解决**：使用 asyncio，单线程处理多个连接

```python
# 同步 I/O（阻塞）
data = socket.recv(1024)  # 阻塞等待数据

# 异步 I/O（非阻塞）
data = await reader.read(1024)  # 让出控制权，其他协程可以运行
```

### 2. 内存效率

**数据结构选择**：
- List 使用 `deque`：两端操作 O(1)
- Set 使用 `set`：成员查找 O(1)
- Hash 使用 `dict`：字段访问 O(1)

**惰性删除**：
```python
# 不使用定时扫描（浪费 CPU）
# 而是在访问时检查过期
async def _cleanup_expired(self, key: str) -> bool:
    if key in self._data and self._data[key].is_expired():
        del self._data[key]
        return True
    return False
```

### 3. 锁粒度

当前实现：全局锁（简单但有性能瓶颈）

```python
async with self._lock:  # 整个存储引擎一个锁
    # 操作数据
```

**优化方向**：
- 分段锁：不同的键范围使用不同的锁
- 读写锁：读操作不互斥，写操作互斥

## 测试策略

### 单元测试

```python
# tests/test_resp.py
@pytest.mark.asyncio
async def test_parse_simple_string():
    parser = RESPParser()
    reader = MockStreamReader(b"+OK\r\n")
    result = await parser.parse_stream(reader)
    assert result == "OK"
```

### 集成测试

```python
# 使用真实的 Redis 客户端测试
import redis.asyncio as redis

async def test_integration():
    client = redis.Redis(host="127.0.0.1", port=6379)
    await client.set("key", "value")
    result = await client.get("key")
    assert result == b"value"
```

## 扩展方向

### 1. 持久化 (RDB)

```python
class RDBPersistence:
    async def save(self, store: Store, filename: str):
        """保存快照到文件"""
        data = await store.dump()
        with open(filename, 'wb') as f:
            pickle.dump(data, f)

    async def load(self, filename: str) -> Store:
        """从文件加载快照"""
        with open(filename, 'rb') as f:
            data = pickle.load(f)
        store = Store()
        await store.restore(data)
        return store
```

### 2. AOF 持久化

```python
class AOFPersistence:
    async def log_command(self, command: str, args: List[bytes]):
        """记录每个写命令"""
        with open(self.aof_file, 'ab') as f:
            # 写入 RESP 格式的命令
            ...
```

### 3. 发布/订阅

```python
class PubSub:
    def __init__(self):
        self.channels = defaultdict(set)  # channel -> subscribers

    async def publish(self, channel: str, message: bytes):
        """发布消息"""
        for subscriber in self.channels[channel]:
            await subscriber.send(message)
```

### 4. 事务支持

```python
class Transaction:
    def __init__(self, store: Store):
        self.store = store
        self.commands = []  # 缓存的命令

    async def multi(self):
        """开始事务"""
        self.commands.clear()

    async def exec(self):
        """执行事务"""
        results = []
        for cmd in self.commands:
            result = await cmd.execute()
            results.append(result)
        return results
```

## 总结

PyDis 是一个**教学型项目**，展示了如何使用现代 Python 技术栈构建生产级应用：

**核心技术**：
- ✅ Python 3.12+ 类型提示
- ✅ asyncio 异步 I/O
- ✅ 面向对象设计
- ✅ 设计模式应用
- ✅ 模块化架构

**学习价值**：
- 理解 Redis 的工作原理
- 掌握异步编程
- 学习网络协议设计
- 实践软件工程最佳实践

**生产级特性**：
- 完整的错误处理
- 详细的日志记录
- 类型安全
- 可扩展架构
- 性能优化考虑

这不仅是一个 Redis 实现，更是一个**系统设计的案例研究**。

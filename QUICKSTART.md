# PyDis 快速入门

5 分钟快速上手 PyDis！

## 第一步：安装依赖

```bash
# 确保你在项目目录中
cd /Users/nevs/PythonProjects/pydis

# 使用 uv 安装依赖（推荐）
uv sync

# 或使用 pip
pip install -e ".[dev]"
```

## 第二步：启动服务器

```bash
# 方式 1：使用 uv（推荐）
uv run python main.py

# 方式 2：直接运行
python main.py

# 你应该看到：
# INFO - Starting PyDis server on 127.0.0.1:6379
# INFO - Server is listening on ('127.0.0.1', 6379)
# INFO - Press Ctrl+C to stop the server
```

## 第三步：连接测试

### 方式 1：使用 redis-cli（如果已安装 Redis）

```bash
# 打开新的终端窗口
redis-cli -p 6379

# 测试连接
127.0.0.1:6379> PING
PONG

# 试试 String 命令
127.0.0.1:6379> SET greeting "Hello PyDis!"
OK
127.0.0.1:6379> GET greeting
"Hello PyDis!"

# 试试 List 命令
127.0.0.1:6379> RPUSH tasks "Learn Redis" "Build PyDis"
(integer) 2
127.0.0.1:6379> LRANGE tasks 0 -1
1) "Learn Redis"
2) "Build PyDis"

# 试试过期
127.0.0.1:6379> SET temp "data" EX 10
OK
127.0.0.1:6379> TTL temp
(integer) 7
```

### 方式 2：使用 Python 客户端

```bash
# 安装 Redis Python 客户端
uv add redis

# 创建测试脚本 test_pydis.py
cat > test_pydis.py << 'EOF'
import asyncio
import redis.asyncio as redis


async def main():
    # 连接到 PyDis
    client = redis.Redis(host="127.0.0.1", port=6379, decode_responses=True)

    try:
        # 测试 PING
        pong = await client.ping()
        print(f"✓ PING: {pong}")

        # 测试 SET/GET
        await client.set("name", "PyDis")
        name = await client.get("name")
        print(f"✓ GET name: {name}")

        # 测试 INCR
        await client.set("counter", 0)
        await client.incr("counter")
        await client.incr("counter")
        counter = await client.get("counter")
        print(f"✓ Counter: {counter}")

        # 测试 List
        await client.rpush("tasks", "task1", "task2", "task3")
        tasks = await client.lrange("tasks", 0, -1)
        print(f"✓ Tasks: {tasks}")

        # 测试 Hash
        await client.hset("user:1001", "name", "Alice")
        await client.hset("user:1001", "age", "25")
        user = await client.hgetall("user:1001")
        print(f"✓ User: {user}")

        print("\n✅ 所有测试通过！PyDis 运行正常。")

    finally:
        await client.aclose()


asyncio.run(main())
EOF

# 运行测试
python test_pydis.py
```

### 方式 3：运行官方示例

```bash
# 运行完整的使用示例
python examples/basic_usage.py

# 你会看到各种数据类型的操作演示
```

## 第四步：查看支持的命令

```bash
# 使用 redis-cli
127.0.0.1:6379> COMMAND
# 会列出所有 38 个支持的命令

# 或使用 Python
cat > list_commands.py << 'EOF'
import asyncio
import redis.asyncio as redis


async def main():
    client = redis.Redis(host="127.0.0.1", port=6379, decode_responses=True)
    commands = await client.execute_command("COMMAND")
    print(f"PyDis 支持 {len(commands)} 个命令:")
    print(", ".join(sorted([cmd.decode() for cmd in commands])))
    await client.aclose()


asyncio.run(main())
EOF

python list_commands.py
```

## 第五步：停止服务器

```bash
# 在服务器终端按 Ctrl+C
# 你会看到：
# ^C
# INFO - Received Ctrl+C, shutting down...
# INFO - Stopping server...
# INFO - Server stopped
```

## 常见命令示例

### String 命令

```bash
# 基础操作
SET key value
GET key
DEL key

# 带选项的 SET
SET session:abc "user_data" EX 3600  # 1 小时后过期
SET lock:resource "1" NX             # 仅在不存在时设置（分布式锁）

# 数值操作
SET counter 0
INCR counter        # counter = 1
INCRBY counter 10   # counter = 11
DECR counter        # counter = 10

# 字符串操作
SET message "Hello"
APPEND message " World!"  # message = "Hello World!"
STRLEN message            # 12

# 检查键
EXISTS key1 key2 key3     # 返回存在的键数量
```

### List 命令

```bash
# 队列操作（FIFO）
RPUSH queue "job1"   # 右侧插入
RPUSH queue "job2"
LPOP queue           # 左侧弹出 → "job1"

# 栈操作（LIFO）
LPUSH stack "item1"  # 左侧插入
LPUSH stack "item2"
LPOP stack           # 左侧弹出 → "item2"

# 范围操作
RPUSH numbers 1 2 3 4 5
LRANGE numbers 0 -1  # 获取所有：[1, 2, 3, 4, 5]
LRANGE numbers 0 2   # 获取前 3 个：[1, 2, 3]
LRANGE numbers -2 -1 # 获取后 2 个：[4, 5]

# 长度
LLEN numbers         # 5
```

### Hash 命令

```bash
# 用户信息
HSET user:1001 name "Alice"
HSET user:1001 age "25"
HSET user:1001 city "Beijing"
HGET user:1001 name              # "Alice"
HGETALL user:1001                # {"name": "Alice", "age": "25", ...}

# 检查和删除
HEXISTS user:1001 email          # 0（不存在）
HDEL user:1001 city              # 删除字段
HKEYS user:1001                  # ["name", "age"]
HVALS user:1001                  # ["Alice", "25"]
HLEN user:1001                   # 2
```

### Set 命令

```bash
# 标签系统
SADD article:1 python redis asyncio
SADD article:2 python django
SMEMBERS article:1               # {"python", "redis", "asyncio"}

# 检查成员
SISMEMBER article:1 python       # 1（存在）
SISMEMBER article:1 java         # 0（不存在）

# 删除和计数
SREM article:1 asyncio           # 删除成员
SCARD article:1                  # 2（成员数量）
```

### 过期管理

```bash
# 设置过期时间
SET session:abc "data"
EXPIRE session:abc 3600          # 1 小时后过期

# 或在 SET 时指定
SET session:def "data" EX 3600

# 查看剩余时间
TTL session:abc                  # 返回剩余秒数
# 返回值：
#   > 0  : 剩余秒数
#   -1   : 永不过期
#   -2   : 键不存在

# 10 秒后键会自动删除
SET temp "data" EX 10
GET temp                         # "data"
# 等待 10 秒...
GET temp                         # (nil)
```

### 通用命令

```bash
# 测试连接
PING                  # PONG
PING "Hello"          # "Hello"

# 回显
ECHO "Hello World"    # "Hello World"

# 查看键类型
SET name "Alice"
TYPE name             # string
LPUSH tasks "task1"
TYPE tasks            # list

# 数据库操作
DBSIZE                # 返回键数量
KEYS *                # 列出所有键（生产环境慎用！）
FLUSHDB               # 清空数据库（危险！）
```

## 下一步

### 📚 深入学习

1. **阅读教程**
   ```bash
   cat TUTORIAL.md
   ```
   完整的教程，从零开始理解 Redis 和 PyDis

2. **查看架构文档**
   ```bash
   cat ARCHITECTURE.md
   ```
   了解系统的设计和实现

3. **查看项目总结**
   ```bash
   cat PROJECT_SUMMARY.md
   ```
   项目的完整统计和成就

### 🔧 开发和扩展

1. **运行测试**
   ```bash
   uv run pytest tests/ -v
   ```

2. **添加新命令**
   - 阅读 `pydis/commands/` 下的代码
   - 参考现有命令实现新的命令
   - 在 `commands/__init__.py` 中导入

3. **性能测试**
   ```bash
   # 如果安装了 Redis，可以使用 redis-benchmark
   redis-benchmark -p 6379 -t GET,SET -n 10000 -c 50
   ```

### 📖 参考资源

- **README.md** - 项目概述
- **ARCHITECTURE.md** - 架构设计
- **TUTORIAL.md** - 完整教程
- **PROJECT_SUMMARY.md** - 项目总结
- **examples/basic_usage.py** - 使用示例

### 💡 实验建议

1. **并发测试**
   - 启动多个客户端连接
   - 观察服务器如何处理并发请求

2. **过期测试**
   - 设置不同的过期时间
   - 观察键的自动删除

3. **性能测试**
   - 测试不同命令的性能
   - 比较不同数据类型的操作速度

4. **错误处理**
   - 尝试发送错误的命令
   - 观察服务器的错误响应

## 常见问题

### Q: 端口已被占用

```bash
# 错误：Address already in use
# 解决：使用不同的端口
python main.py --port 7000
```

### Q: 连接被拒绝

```bash
# 错误：Connection refused
# 检查：
1. 服务器是否正在运行？
2. 端口是否正确？
3. 防火墙是否阻止了连接？
```

### Q: 如何清空所有数据？

```bash
# 方式 1：使用 FLUSHDB 命令
redis-cli -p 6379 FLUSHDB

# 方式 2：重启服务器（数据在内存中，重启即清空）
Ctrl+C  # 停止
python main.py  # 重启
```

### Q: 如何查看日志？

```bash
# 服务器运行时会在终端输出日志
# 包括：连接、命令执行、错误等信息
```

## 总结

🎉 恭喜！你已经成功运行 PyDis 并测试了基本功能。

**你现在可以：**
- ✅ 启动和停止 PyDis 服务器
- ✅ 使用各种 Redis 命令
- ✅ 理解不同数据类型的用法
- ✅ 进行基础的开发和测试

**继续探索：**
- 📚 阅读详细教程学习原理
- 🔧 尝试添加新功能
- 🚀 进行性能测试和优化

祝你学习愉快！ 🚀

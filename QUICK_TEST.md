# PyDis 快速测试指南

## 快速启动

### 1. 启动服务器

```bash
uv run python main.py
```

### 2. 测试连接（3 种方法）

#### 方法 A：使用 redis-cli（推荐）

```bash
# 在新终端中
redis-cli -h 127.0.0.1 -p 6379

# 测试基本命令
127.0.0.1:6379> PING
PONG

127.0.0.1:6379> SET hello "world"
OK

127.0.0.1:6379> GET hello
"world"

127.0.0.1:6379> COMMAND COUNT
(integer) 40
```

#### 方法 B：使用测试脚本

```bash
# 连接测试
uv run python test_connection.py

# COMMAND 子命令测试
uv run python test_command_subcommands.py

# redis-cli 集成测试
bash test_redis_cli.sh
```

#### 方法 C：使用单元测试

```bash
# 运行所有测试
uv run pytest tests/ -v

# 只运行 RESP 协议测试
uv run pytest tests/test_resp.py -v
```

## 常用命令速查

### 字符串操作
```
SET key value
GET key
INCR key
DECR key
APPEND key value
STRLEN key
```

### 列表操作
```
LPUSH list item1 item2
RPUSH list item1 item2
LPOP list
RPOP list
LRANGE list 0 -1
LLEN list
```

### 哈希操作
```
HSET hash field value
HGET hash field
HGETALL hash
HDEL hash field
HEXISTS hash field
HLEN hash
```

### 集合操作
```
SADD set member1 member2
SREM set member
SMEMBERS set
SISMEMBER set member
SCARD set
```

### 通用命令
```
PING
ECHO message
KEYS pattern
TYPE key
EXPIRE key seconds
TTL key
DBSIZE
FLUSHDB
COMMAND
COMMAND COUNT
COMMAND INFO cmd1 cmd2
```

## 验证清单

- [ ] 服务器成功启动（127.0.0.1:6379）
- [ ] redis-cli 可以连接（无断言错误）
- [ ] PING 返回 PONG
- [ ] SET/GET 正常工作
- [ ] COMMAND COUNT 返回 40
- [ ] COMMAND INFO GET 返回命令信息
- [ ] 单元测试全部通过（11/11）
- [ ] 连接测试通过
- [ ] 无 ERROR 级别日志（正常断开除外）

## 故障排查

### 端口被占用

```bash
# 使用不同端口
uv run python main.py --port 7000

# 连接到新端口
redis-cli -h 127.0.0.1 -p 7000
```

### redis-cli 断言失败

确保已应用最新修复：
- ✅ COMMAND 命令返回正确格式
- ✅ 支持 COMMAND COUNT 子命令
- ✅ 支持 COMMAND INFO 子命令

### 连接被拒绝

1. 检查服务器是否运行：`lsof -i :6379`
2. 检查防火墙设置
3. 确认端口号正确

## 性能基准

简单测试（本地环境）：

```bash
# 使用 redis-cli 测试
redis-cli -h 127.0.0.1 -p 6379 --intrinsic-latency 1
```

预期性能：
- PING 延迟：< 1ms
- SET/GET QPS：~10,000
- 并发连接：1000+

## 下一步

- 查看完整文档：`README.md`
- 了解架构设计：`PROJECT_SUMMARY.md`
- 查看修复历史：`REDIS_CLI_FIX.md`、`CONNECTION_FIX.md`、`PYTHON312_FIXES.md`

---

**PyDis** - 生产级代码质量的教学项目 🚀

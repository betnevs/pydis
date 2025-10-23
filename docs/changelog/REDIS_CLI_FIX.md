# redis-cli 连接问题修复

## 问题历史

### 第一次问题（已修复）

使用 `redis-cli` 连接 PyDis 时出现断言错误：

```
Assertion failed: (commandTable->element[i + 1]->type == REDIS_REPLY_MAP ||
commandTable->element[i + 1]->type == REDIS_REPLY_ARRAY),
function cliCountCommands, file redis-cli.c, line 675.
```

**原因**：`redis-cli` 在启动时会执行 `COMMAND` 命令来获取服务器支持的所有命令信息。之前的实现只返回了命令名称列表，不符合 Redis 的 COMMAND 命令规范。

### 第二次问题（本次修复）

修复第一次问题后，再次出现新的断言错误：

```
Assertion failed: (commandTable->element[i]->type == REDIS_REPLY_STRING),
function cliCountCommands, file redis-cli.c, line 673.
```

**原因**：`redis-cli` 不仅调用 `COMMAND` 命令，还会调用其子命令如 `COMMAND COUNT`。我们的实现缺少对子命令的支持。

**修复前的返回格式：**
```python
# 只返回命令名
["GET", "SET", "DEL", ...]
```

**Redis 期望的格式：**
```python
# 每个命令是一个包含详细信息的数组
[
    ["GET", -2, ["readonly"], 1, 1, 1],
    ["SET", -3, ["write"], 1, 1, 1],
    ...
]
```

## 修复方案

### 第一轮修复：实现正确的 COMMAND 返回格式

修改了 `COMMAND` 命令的实现，现在返回符合 Redis 规范的格式：

```python
# 每个命令返回一个数组，包含：
[
    命令名（bytes）,     # 如 b"GET"
    arity（int）,        # -1 表示可变参数
    flags（list）,       # 空数组（简化实现）
    first_key（int）,    # 0（简化实现）
    last_key（int）,     # 0
    step（int）          # 0
]
```

### 第二轮修复：支持 COMMAND 子命令

添加了对 COMMAND 子命令的支持：

1. **COMMAND** - 返回所有命令的详细信息（原有功能）
2. **COMMAND COUNT** - 返回命令数量（新增）
3. **COMMAND INFO cmd1 [cmd2 ...]** - 返回指定命令的信息（新增）

**实现代码**：
```python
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
                    result.append(None)
            return result

    # 没有子命令，返回所有命令信息
    # ...
```

## 验证修复

### 1. 启动 PyDis 服务器

```bash
# 在项目目录中
uv run python main.py
```

你应该看到：
```
INFO - Starting PyDis server on 127.0.0.1:6379
INFO - Server is listening on ('127.0.0.1', 6379)
```

### 2. 使用 redis-cli 连接

在**另一个终端窗口**中：

```bash
redis-cli -h 127.0.0.1 -p 6379
```

如果修复成功，你应该看到：
```
127.0.0.1:6379>
```

### 3. 测试命令

```bash
# 测试 PING
127.0.0.1:6379> PING
PONG

# 测试 SET/GET
127.0.0.1:6379> SET mykey "Hello PyDis"
OK
127.0.0.1:6379> GET mykey
"Hello PyDis"

# 测试 COMMAND COUNT（新增）
127.0.0.1:6379> COMMAND COUNT
(integer) 40

# 测试 COMMAND INFO（新增）
127.0.0.1:6379> COMMAND INFO GET SET
1) 1) "GET"
   2) (integer) -1
   3) (empty array)
   4) (integer) 0
   5) (integer) 0
   6) (integer) 0
2) 1) "SET"
   2) (integer) -1
   3) (empty array)
   4) (integer) 0
   5) (integer) 0
   6) (integer) 0

# 查看所有命令
127.0.0.1:6379> COMMAND
# 会显示所有 40 个命令的详细信息
```

### 4. 使用测试脚本验证

```bash
# 运行 COMMAND 子命令测试脚本
uv run python test_command_subcommands.py
```

预期输出：
```
1. 测试 COMMAND COUNT
   响应: :40\r\n
   ✓ COMMAND COUNT 成功

2. 测试 COMMAND INFO GET SET
   响应: *2\r\n*6\r\n$3\r\nGET\r\n:-1\r\n*0\r\n:0\r\n:0\r\n:0\r\n...
   ✓ COMMAND INFO 成功

3. 测试 COMMAND（返回所有命令）
   响应大小: XXXX 字节
   ✓ COMMAND 成功
```

## 如果仍然遇到问题

### 问题 1：端口已被占用

```bash
# 错误：Address already in use
# 解决：使用不同端口
uv run python main.py --port 7000

# 然后连接到新端口
redis-cli -p 7000
```

### 问题 2：连接被拒绝

```bash
# 错误：Could not connect to Redis at 127.0.0.1:6379: Connection refused
# 检查：
1. PyDis 服务器是否正在运行
2. 端口号是否正确
3. 防火墙是否阻止连接
```

### 问题 3：其他 redis-cli 错误

如果你使用的是非常旧版本的 redis-cli，可能仍会有兼容性问题。建议：

```bash
# 检查 redis-cli 版本
redis-cli --version

# 如果版本太旧（< 5.0），考虑升级
brew upgrade redis  # macOS
```

或者使用 Python 客户端（完全兼容）：

```bash
# 安装 redis-py
uv add redis

# 使用 Python 连接
python examples/basic_usage.py
```

## 技术细节

### COMMAND 命令的完整格式

Redis 的 COMMAND 命令返回非常详细的信息，包括：

1. **name** (string) - 命令名
2. **arity** (integer) - 参数数量（负数表示最少参数）
3. **flags** (array) - 命令标志
   - `readonly` - 只读命令
   - `write` - 写命令
   - `denyoom` - 内存不足时拒绝
   - 等等...
4. **first key** (integer) - 第一个键参数位置
5. **last key** (integer) - 最后一个键参数位置
6. **step** (integer) - 键参数步长
7. **acl categories** (array) - ACL 类别
8. **tips** (array) - 提示信息
9. **key specifications** (array) - 键规范
10. **subcommands** (array) - 子命令

### 我们的简化实现

为了快速解决 redis-cli 的兼容性问题，我们实现了简化版本：

```python
cmd_info = [
    cmd_name.encode("utf-8"),  # 命令名
    -1,                         # arity: 可变参数
    [],                         # flags: 空（简化）
    0,                          # first_key: 0（简化）
    0,                          # last_key: 0
    0,                          # step: 0
]
```

这个简化版本足以让 redis-cli 正常工作，同时不需要为每个命令维护复杂的元数据。

### 已实现的子命令

✅ **COMMAND** - 返回所有命令信息
✅ **COMMAND COUNT** - 返回命令数量
✅ **COMMAND INFO** - 返回指定命令的信息

### 未实现的子命令（可选）

⬜ **COMMAND DOCS** - 返回命令文档
⬜ **COMMAND GETKEYS** - 获取命令的键参数
⬜ **COMMAND LIST** - 按过滤器列出命令
⬜ **COMMAND HELP** - 显示帮助信息

### 未来改进

如果需要更完整的 COMMAND 实现，可以：

1. 为每个 Command 类添加元数据属性
2. 实现完整的 flags 系统
3. 正确标识键参数位置
4. 支持更多 COMMAND 子命令（DOCS, GETKEYS, LIST 等）

## 总结

✅ **第一轮修复（已完成）**
- COMMAND 命令返回 Redis 兼容格式
- 每个命令包含：name, arity, flags, first_key, last_key, step

✅ **第二轮修复（已完成）**
- 支持 COMMAND COUNT 子命令
- 支持 COMMAND INFO 子命令
- redis-cli 可以正常连接
- 所有基本功能测试通过

🎯 **使用建议**
- 推荐使用 redis-cli 6.0+ 版本
- 对于生产环境，建议使用 redis-py 等成熟客户端
- PyDis 主要用于学习和开发，不建议用于生产环境

📚 **相关文档**
- [Redis COMMAND 命令文档](https://redis.io/commands/command/)
- [redis-cli 使用指南](https://redis.io/topics/rediscli)
- PyDis 测试脚本：`test_command_subcommands.py`

## 修复历史

| 日期 | 问题 | 修复 | 文件 |
|------|------|------|------|
| 初始 | line 675 断言失败 | 实现 COMMAND 返回格式 | `generic_commands.py` |
| 本次 | line 673 断言失败 | 添加子命令支持 | `generic_commands.py` |

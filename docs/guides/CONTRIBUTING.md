# 贡献指南

感谢你对 PyDis 项目的关注！这是一个教学项目，旨在帮助开发者理解 Redis 的工作原理和异步编程。

## 如何贡献

### 报告 Bug

如果你发现了 bug，请创建一个 Issue，包含以下信息：

- Bug 的详细描述
- 重现步骤
- 预期行为 vs 实际行为
- 环境信息（Python 版本、操作系统等）
- 相关日志或截图

### 提交功能请求

我们欢迎新功能的建议！请创建一个 Issue 说明：

- 功能的用途和价值
- 预期的实现方式
- 可能的替代方案

### 提交代码

1. **Fork 项目**
   ```bash
   # 在 GitHub 上点击 Fork 按钮
   ```

2. **克隆你的 Fork**
   ```bash
   git clone https://github.com/YOUR_USERNAME/pydis.git
   cd pydis
   ```

3. **安装依赖**
   ```bash
   uv sync
   ```

4. **创建功能分支**
   ```bash
   git checkout -b feature/my-new-feature
   ```

5. **开发和测试**
   ```bash
   # 编写代码
   # 运行测试
   uv run pytest tests/ -v

   # 代码格式化
   uv run black pydis/

   # 代码检查
   uv run ruff check pydis/
   ```

6. **提交更改**
   ```bash
   git add .
   git commit -m "Add: 简短的功能描述"
   ```

7. **推送到你的 Fork**
   ```bash
   git push origin feature/my-new-feature
   ```

8. **创建 Pull Request**
   - 在 GitHub 上创建 PR
   - 清晰描述你的更改
   - 引用相关的 Issue

## 代码规范

### Python 代码风格

- **遵循 PEP 8**
- **使用 Black 自动格式化**（88 字符行宽）
- **使用 Ruff 进行 linting**
- **Python 3.12+ 语法**：
  - 使用 `X | None` 而非 `Optional[X]`
  - 使用 `list[X]` 而非 `List[X]`
  - 使用 `dict[K, V]` 而非 `Dict[K, V]`

### 类型注解

- **所有公共 API 必须有类型注解**
- **函数参数和返回值必须注解**
- **使用 Python 3.12 原生类型而非 typing 模块**

示例：
```python
# ✅ 正确
def get_value(key: str) -> bytes | None:
    return self._data.get(key)

# ❌ 错误
def get_value(key):
    return self._data.get(key)
```

### 文档字符串

- **所有公共类和方法必须有文档字符串**
- **使用 Google 风格的文档字符串**
- **包含教学要点（这是教学项目）**

示例：
```python
def execute(self, ctx: CommandContext) -> Any:
    """
    执行 GET 命令

    Args:
        ctx: 命令上下文，包含参数和存储引擎

    Returns:
        键对应的值，如果不存在返回 None

    Raises:
        TypeError: 如果键不是 String 类型

    教学要点：
    1. GET 是最基本的 Redis 命令
    2. 返回 None 表示键不存在
    3. 类型检查避免操作错误类型的键
    """
    # 实现...
```

### 测试

- **新功能必须有测试覆盖**
- **Bug 修复应该包含回归测试**
- **使用 pytest 框架**
- **测试应该独立且可重复**

示例：
```python
async def test_get_command():
    """测试 GET 命令"""
    store = Store()
    await store.set_string("key", b"value")

    ctx = CommandContext(store=store, args=[b"key"])
    cmd = GetCommand()
    result = await cmd.execute(ctx)

    assert result == b"value"
```

## 提交消息规范

使用清晰的提交消息，遵循以下格式：

```
类型: 简短描述（50 字符以内）

详细描述（可选，72 字符换行）

相关 Issue: #123
```

**类型**：
- `Add`: 新功能
- `Fix`: Bug 修复
- `Docs`: 文档更新
- `Style`: 代码格式（不影响功能）
- `Refactor`: 重构（不改变行为）
- `Test`: 测试相关
- `Chore`: 构建、依赖等

示例：
```
Add: 实现 COMMAND COUNT 子命令

添加了对 COMMAND COUNT 的支持，允许客户端查询
服务器支持的命令数量。这修复了 redis-cli 连接
时的断言错误。

相关 Issue: #5
```

## 开发流程

### 本地开发

```bash
# 安装依赖
uv sync

# 运行服务器
uv run python main.py

# 在另一个终端运行测试
uv run pytest tests/ -v

# 代码格式化
uv run black pydis/ tests/

# 代码检查
uv run ruff check pydis/ tests/
```

### 添加新命令

1. 在对应的命令文件中添加命令类（继承 `Command`）
2. 使用 `@command` 装饰器自动注册
3. 实现 `name` 属性和 `execute` 方法
4. 如果需要，在 `Store` 中添加数据操作方法
5. 添加测试用例
6. 更新文档

### 添加新数据类型

1. 在 `DataType` 枚举中添加类型
2. 在 `Store` 中添加相关方法
3. 实现对应的命令
4. 添加测试
5. 更新文档

## 项目结构

```
pydis/
├── pydis/
│   ├── protocol/        # RESP 协议
│   ├── datastructures/  # 数据存储
│   ├── commands/        # 命令实现
│   ├── server/          # 网络服务器
│   ├── persistence/     # 持久化（预留）
│   └── utils/           # 工具（预留）
├── tests/               # 测试
├── examples/            # 示例
└── docs/                # 文档
```

## 需要帮助的领域

以下是一些可以贡献的方向：

### 高优先级
- [ ] 实现 Sorted Set 数据类型
- [ ] 添加更多命令的测试
- [ ] 改进错误消息
- [ ] 性能优化

### 中优先级
- [ ] 实现 Pub/Sub 功能
- [ ] 添加事务支持（MULTI/EXEC）
- [ ] 实现 RDB 持久化
- [ ] 实现 AOF 持久化

### 低优先级（但有价值）
- [ ] 实现完整的 COMMAND 子命令
- [ ] 添加 Lua 脚本支持
- [ ] 实现主从复制
- [ ] 添加监控指标

### 文档改进
- [ ] 添加更多使用示例
- [ ] 创建视频教程
- [ ] 翻译文档到其他语言
- [ ] 改进 API 文档

## 行为准则

- **尊重**：尊重所有贡献者
- **友善**：保持友好和专业
- **包容**：欢迎不同背景的贡献者
- **建设性**：提供建设性的反馈
- **耐心**：这是一个教学项目，欢迎新手

## 许可证

通过贡献代码，你同意你的贡献将在 MIT 许可证下发布。

## 联系方式

- **Issue Tracker**: [GitHub Issues](https://github.com/YOUR_USERNAME/pydis/issues)
- **Discussions**: [GitHub Discussions](https://github.com/YOUR_USERNAME/pydis/discussions)

## 致谢

感谢所有为 PyDis 项目做出贡献的开发者！

---

再次感谢你的贡献！每一个 PR、Issue 和建议都让 PyDis 变得更好。

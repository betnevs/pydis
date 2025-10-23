# PyDis 测试套件

完整的测试体系,包括单元测试、集成测试和测试脚本。

## 📁 测试结构

```
tests/
├── README.md                   # 本文档 - 测试指南
├── __init__.py                 # 测试包初始化
│
├── test_resp.py                # 单元测试 - RESP 协议
│
├── integration/                # 集成测试
│   ├── test_connection.py     # 连接处理测试
│   └── test_command_subcommands.py  # COMMAND 子命令测试
│
└── scripts/                    # 测试脚本
    └── test_redis_cli.sh       # redis-cli 集成测试脚本
```

## 🧪 测试类型

### 1. 单元测试 (Unit Tests)

位置: `tests/test_*.py`

测试单个模块和函数的功能:

- **test_resp.py** - RESP 协议的编码和解析
  - ✅ 5 种 RESP 数据类型解析
  - ✅ 5 种 RESP 数据类型编码
  - ✅ 边界情况和错误处理

**运行方式**:
```bash
# 运行所有单元测试
uv run pytest tests/test_resp.py -v

# 运行特定测试
uv run pytest tests/test_resp.py::test_parse_simple_string -v

# 查看测试覆盖率
uv run pytest tests/test_resp.py --cov=pydis.protocol
```

**测试统计**:
- 测试用例数: 11
- 通过率: 100%
- 代码覆盖: RESP 协议模块

### 2. 集成测试 (Integration Tests)

位置: `tests/integration/`

测试多个模块协同工作的场景:

#### test_connection.py
测试连接处理和异常情况:
- ✅ 快速连接和断开
- ✅ 发送不完整数据后断开
- ✅ 正常命令执行
- ✅ 服务器日志无错误

**用途**: 验证连接处理修复 (CONNECTION_FIX.md)

**运行方式**:
```bash
# 1. 启动服务器(终端1)
python main.py

# 2. 运行测试(终端2)
uv run python tests/integration/test_connection.py
```

#### test_command_subcommands.py
测试 COMMAND 命令及其子命令:
- ✅ COMMAND (返回所有命令)
- ✅ COMMAND COUNT (返回命令数量)
- ✅ COMMAND INFO (返回指定命令信息)

**用途**: 验证 redis-cli 兼容性修复 (REDIS_CLI_FIX.md)

**运行方式**:
```bash
# 1. 启动服务器(终端1)
python main.py

# 2. 运行测试(终端2)
uv run python tests/integration/test_command_subcommands.py
```

### 3. 测试脚本 (Test Scripts)

位置: `tests/scripts/`

自动化测试脚本:

#### test_redis_cli.sh
完整的 redis-cli 集成测试:
- ✅ 环境检查 (redis-cli 版本、端口可用性)
- ✅ PING 命令测试
- ✅ SET/GET 命令测试
- ✅ COMMAND 命令测试
- ✅ 交互式会话引导

**运行方式**:
```bash
# 1. 启动服务器(终端1)
python main.py

# 2. 运行脚本(终端2)
bash tests/scripts/test_redis_cli.sh
```

**支持的场景**:
- 默认端口 (6379)
- 自定义端口 (通过提示选择)
- 端口冲突检测

## 🚀 快速开始

### 运行所有测试

```bash
# 1. 安装依赖
uv sync

# 2. 运行单元测试
uv run pytest -v

# 3. 启动服务器(新终端)
python main.py

# 4. 运行集成测试
uv run python tests/integration/test_connection.py
uv run python tests/integration/test_command_subcommands.py

# 5. 运行 shell 脚本测试
bash tests/scripts/test_redis_cli.sh
```

### 持续集成测试

```bash
# 一键运行所有单元测试
uv run pytest -v --cov=pydis

# 查看详细覆盖率报告
uv run pytest --cov=pydis --cov-report=html
open htmlcov/index.html
```

## 📊 测试覆盖

### 当前覆盖情况

| 模块 | 测试文件 | 测试数 | 覆盖率 | 状态 |
|------|---------|--------|--------|------|
| protocol/resp.py | test_resp.py | 11 | ~90% | ✅ |
| datastructures/store.py | - | 0 | 0% | ⏳ |
| commands/*.py | - | 0 | 0% | ⏳ |
| server/redis_server.py | integration/* | 2 | ~60% | ⏳ |

### 测试待办

需要添加的测试:

- [ ] **test_store.py** - 存储引擎测试
  - String 操作
  - List 操作
  - Hash 操作
  - Set 操作
  - TTL 管理

- [ ] **test_commands.py** - 命令测试
  - 所有 40+ 命令
  - 参数验证
  - 错误处理

- [ ] **test_server.py** - 服务器测试
  - 并发连接
  - 错误处理
  - 优雅关闭

- [ ] **test_integration.py** - 端到端测试
  - 多客户端场景
  - 大数据量
  - 性能测试

## 🔧 编写测试

### 单元测试模板

```python
"""测试模块说明"""
import pytest
from pydis.module import Function


class TestFunction:
    """测试 Function 类"""

    def test_basic_functionality(self):
        """测试基本功能"""
        result = Function.do_something()
        assert result == expected

    def test_edge_case(self):
        """测试边界情况"""
        with pytest.raises(ValueError):
            Function.invalid_input()

    @pytest.mark.asyncio
    async def test_async_function(self):
        """测试异步函数"""
        result = await Function.async_operation()
        assert result is not None
```

### 集成测试模板

```python
"""集成测试说明"""
import asyncio


async def test_feature():
    """测试完整功能"""
    print("=" * 50)
    print("功能测试")
    print("=" * 50)

    # 连接服务器
    reader, writer = await asyncio.open_connection('127.0.0.1', 6379)

    try:
        # 发送命令
        writer.write(b"*1\r\n$4\r\nPING\r\n")
        await writer.drain()

        # 读取响应
        response = await reader.read(1024)
        assert response == b"+PONG\r\n"

        print("✓ 测试通过")
    finally:
        writer.close()
        await writer.wait_closed()


if __name__ == "__main__":
    print("确保服务器正在运行: python main.py")
    input("按 Enter 开始测试...")
    asyncio.run(test_feature())
```

## 🎯 测试最佳实践

### 1. 单元测试原则

- ✅ **独立性**: 每个测试独立运行,不依赖其他测试
- ✅ **可重复**: 多次运行结果一致
- ✅ **快速**: 单元测试应该快速执行
- ✅ **清晰**: 测试名称清楚说明测试内容

### 2. 集成测试原则

- ✅ **真实环境**: 使用真实的网络连接
- ✅ **完整流程**: 测试完整的用户场景
- ✅ **错误处理**: 包含正常和异常情况
- ✅ **清理资源**: 确保连接正确关闭

### 3. 代码覆盖目标

- 🎯 **核心模块**: 80%+ 覆盖率
- 🎯 **协议层**: 90%+ 覆盖率
- 🎯 **命令层**: 70%+ 覆盖率
- 🎯 **整体**: 75%+ 覆盖率

## 📝 测试命名规范

### 文件命名

- 单元测试: `test_<module>.py`
- 集成测试: `test_<feature>.py`
- 测试脚本: `test_<tool>.sh`

### 函数命名

- `test_<function>_<scenario>` - 测试特定场景
- `test_<function>_success` - 测试成功情况
- `test_<function>_error` - 测试错误情况
- `test_<function>_edge_case` - 测试边界情况

### 示例

```python
def test_parse_simple_string()  # 测试解析简单字符串
def test_encode_null()          # 测试编码 NULL 值
def test_get_missing_key()      # 测试获取不存在的键
def test_set_with_ttl()         # 测试带 TTL 的 SET
```

## 🐛 调试测试

### 查看详细输出

```bash
# 显示 print 输出
uv run pytest -v -s

# 显示局部变量
uv run pytest -v -l

# 进入调试器
uv run pytest --pdb
```

### 只运行失败的测试

```bash
# 首次运行
uv run pytest

# 只重跑失败的
uv run pytest --lf
```

### 标记测试

```python
@pytest.mark.slow
def test_performance():
    pass

@pytest.mark.integration
def test_full_flow():
    pass
```

```bash
# 跳过慢测试
uv run pytest -v -m "not slow"

# 只运行集成测试
uv run pytest -v -m integration
```

## 📚 相关文档

- [快速测试指南](../docs/guides/QUICK_TEST.md) - 快速验证安装
- [连接处理修复](../docs/changelog/CONNECTION_FIX.md) - 连接测试背景
- [redis-cli 兼容性修复](../docs/changelog/REDIS_CLI_FIX.md) - COMMAND 测试背景
- [贡献指南](../docs/guides/CONTRIBUTING.md) - 测试要求

## 🤝 贡献测试

想要添加测试?

1. 选择合适的测试类型(单元/集成)
2. 创建测试文件
3. 遵循命名规范
4. 确保测试通过
5. 提交 PR

查看[贡献指南](../docs/guides/CONTRIBUTING.md)了解更多。

---

**PyDis 测试** - 保证代码质量的基石 ✅

最后更新: 2025-10-23

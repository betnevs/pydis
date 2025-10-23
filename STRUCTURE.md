# PyDis 项目结构

本文档描述 PyDis 项目的完整目录结构和组织方式。

## 📁 项目根目录

```
pydis/
├── README.md                    # 项目首页和快速开始
├── LICENSE                      # MIT 许可证
├── pyproject.toml              # 项目配置和依赖
├── uv.lock                     # uv 依赖锁定文件
├── main.py                     # 服务器入口文件
│
├── pydis/                      # 主包 - 核心代码
├── tests/                      # 测试套件
├── examples/                   # 使用示例
├── docs/                       # 📚 文档中心
├── .github/                    # GitHub 配置
│
├── test_*.py                   # 测试脚本
└── test_*.sh                   # 测试脚本
```

## 📦 核心代码 (pydis/)

PyDis 的核心实现,采用分层架构:

```
pydis/
├── __init__.py                 # 包初始化
│
├── protocol/                   # 协议层 - RESP 实现
│   ├── __init__.py
│   └── resp.py                 # RESP 编码器和解析器
│
├── datastructures/             # 存储层 - 数据结构
│   ├── __init__.py
│   └── store.py                # 内存存储引擎
│
├── commands/                   # 命令层 - Redis 命令
│   ├── __init__.py            # 命令注册
│   ├── base.py                 # 命令基类和注册表
│   ├── generic_commands.py     # 通用命令 (PING, KEYS, etc.)
│   ├── string_commands.py      # String 命令
│   ├── list_commands.py        # List 命令
│   ├── hash_commands.py        # Hash 命令
│   └── set_commands.py         # Set 命令
│
├── server/                     # 网络层 - TCP 服务器
│   ├── __init__.py
│   └── redis_server.py         # asyncio TCP 服务器
│
├── persistence/                # 持久化层 (预留)
│   └── __init__.py
│
└── utils/                      # 工具层 (预留)
    └── __init__.py
```

### 代码统计

| 模块 | 文件数 | 代码行数 | 说明 |
|------|--------|----------|------|
| protocol/ | 1 | ~200 行 | RESP 协议实现 |
| datastructures/ | 1 | ~300 行 | 数据存储引擎 |
| commands/ | 6 | ~800 行 | 40+ Redis 命令 |
| server/ | 1 | ~200 行 | TCP 服务器 |
| **总计** | **9** | **~1500 行** | 高质量生产级代码 |

## 🧪 测试 (tests/)

完整的测试体系:

```
tests/
├── README.md                   # 测试文档和指南
├── __init__.py
│
├── test_resp.py                # 单元测试 - RESP 协议 (11 个测试)
│
├── integration/                # 集成测试
│   ├── test_connection.py     # 连接处理测试
│   └── test_command_subcommands.py  # COMMAND 子命令测试
│
└── scripts/                    # 测试脚本
    ├── test_redis_cli.sh       # redis-cli 兼容性测试
    └── run_all_tests.sh        # 一键运行所有测试
```

**测试覆盖**:
- ✅ RESP 协议解析和编码 (~90%)
- ✅ 连接处理和异常情况
- ✅ COMMAND 命令及子命令
- ✅ redis-cli 兼容性

**测试统计**:
- 单元测试: 11 个用例
- 集成测试: 5 个场景
- 测试脚本: 2 个
- 一键测试: ✅ 支持

详见 [tests/README.md](tests/README.md)

## 📖 示例 (examples/)

使用示例代码:

```
examples/
├── __init__.py
└── basic_usage.py              # Python 客户端使用示例
```

**示例内容**:
- 连接到 PyDis
- String 操作示例
- List 操作示例
- Hash 操作示例
- Set 操作示例
- TTL 操作示例

## 📚 文档 (docs/)

完整的文档体系:

```
docs/
├── README.md                   # 📘 文档导航中心
│
├── guides/                     # 用户指南
│   ├── QUICKSTART.md          # ⭐ 快速开始 (推荐)
│   ├── QUICK_TEST.md          # 快速测试指南
│   ├── TUTORIAL.md            # 📚 完整教程 (~700 行)
│   ├── CONTRIBUTING.md        # 贡献指南
│   └── GITHUB_SETUP.md        # GitHub 设置指南
│
├── technical/                  # 技术文档
│   ├── ARCHITECTURE.md        # 架构设计详解 (~450 行)
│   └── PROJECT_SUMMARY.md     # 项目总结 (~550 行)
│
└── changelog/                  # 更新日志
    ├── PYTHON312_FIXES.md     # Python 3.12 语法修复
    ├── CONNECTION_FIX.md      # 连接处理修复
    ├── REDIS_CLI_FIX.md       # redis-cli 兼容性修复
    └── DOCS_REORGANIZATION.md # 文档重组说明
```

### 文档统计

| 类别 | 文件数 | 总字数 | 说明 |
|------|--------|--------|------|
| 用户指南 | 5 | ~15,000 字 | 从入门到精通 |
| 技术文档 | 2 | ~10,000 字 | 架构和总结 |
| 更新日志 | 4 | ~5,000 字 | 修复和改进记录 |
| **总计** | **12** | **~30,000 字** | 完整文档体系 |

## 🔧 GitHub 配置 (.github/)

专业的 GitHub 模板:

```
.github/
├── ISSUE_TEMPLATE/
│   ├── bug_report.md          # Bug 报告模板
│   └── feature_request.md     # 功能请求模板
│
└── pull_request_template.md   # Pull Request 模板
```

**用途**:
- 规范 Issue 格式
- 规范 PR 格式
- 提高协作效率

## 🧰 测试快速运行

所有测试已整理到 `tests/` 目录:

```bash
# 运行所有测试(推荐)
bash tests/scripts/run_all_tests.sh

# 或分类运行
uv run pytest tests/ -v                              # 单元测试
uv run python tests/integration/test_connection.py  # 连接测试
bash tests/scripts/test_redis_cli.sh                # redis-cli 测试
```

**特性**:
- ✅ 一键运行所有测试
- ✅ 彩色输出和统计
- ✅ 自动检测依赖
- ✅ 详细的测试文档

## 📊 完整统计

### 代码统计
- **Python 代码**: ~1,500 行
- **测试代码**: ~300 行
- **示例代码**: ~100 行
- **总代码量**: ~1,900 行

### 文档统计
- **Markdown 文件**: 14 个
- **总文档字数**: ~30,000 字
- **代码示例**: 100+ 个

### 项目结构
- **主模块**: 4 个 (protocol, datastructures, commands, server)
- **命令文件**: 5 个 (40+ 命令)
- **文档分类**: 3 个 (guides, technical, changelog)

## 🎯 设计原则

### 1. 模块化设计
- 每个模块职责单一
- 清晰的模块间依赖
- 易于测试和扩展

### 2. 分层架构
```
应用层 (main.py)
    ↓
网络层 (server/)
    ↓
协议层 (protocol/)
    ↓
命令层 (commands/)
    ↓
存储层 (datastructures/)
```

### 3. 文档优先
- 完整的用户指南
- 详细的技术文档
- 清晰的代码注释

### 4. 测试覆盖
- 单元测试
- 集成测试
- 端到端测试

## 📖 使用建议

### 阅读代码顺序

**新手推荐路径**:
1. `main.py` - 了解入口点
2. `pydis/server/redis_server.py` - 理解服务器流程
3. `pydis/protocol/resp.py` - 理解协议
4. `pydis/commands/base.py` - 理解命令系统
5. `pydis/commands/string_commands.py` - 看具体命令实现
6. `pydis/datastructures/store.py` - 理解存储引擎

**进阶开发路径**:
1. 阅读 `docs/technical/ARCHITECTURE.md`
2. 浏览所有命令文件,了解模式
3. 选择感兴趣的模块深入研究
4. 尝试添加新功能

### 开发工作流

1. **阅读文档**: 先看 README.md 和相关指南
2. **搭建环境**: `uv sync`
3. **运行测试**: `uv run pytest -v`
4. **启动服务**: `python main.py`
5. **修改代码**: 遵循项目规范
6. **添加测试**: 确保测试通过
7. **提交代码**: 使用规范的提交消息

## 🔗 相关链接

- **主文档**: [README.md](README.md)
- **文档中心**: [docs/README.md](docs/README.md)
- **快速开始**: [docs/guides/QUICKSTART.md](docs/guides/QUICKSTART.md)
- **架构设计**: [docs/technical/ARCHITECTURE.md](docs/technical/ARCHITECTURE.md)
- **贡献指南**: [docs/guides/CONTRIBUTING.md](docs/guides/CONTRIBUTING.md)

---

**PyDis** - 清晰的结构,优质的代码,完整的文档 🚀

最后更新: 2025-10-23

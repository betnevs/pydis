# PyDis 文档中心

欢迎来到 PyDis 文档中心!这里包含了项目的完整文档。

## 📖 文档导航

### 🚀 新手入门

适合第一次接触 PyDis 的开发者:

- **[快速开始指南](guides/QUICKSTART.md)** ⭐ 推荐首选
  - 5 分钟快速上手
  - 安装、启动、测试一气呵成
  - 包含常用命令速查表

- **[快速测试指南](guides/QUICK_TEST.md)**
  - 验证安装是否成功
  - 测试基本功能
  - 故障排查

- **[完整教程](guides/TUTORIAL.md)** 📚 深度学习
  - 从零开始理解 Redis
  - RESP 协议详解
  - 异步编程入门
  - 数据结构设计原理

---

### 🏗️ 技术文档

适合想深入了解实现细节的开发者:

- **[架构设计](technical/ARCHITECTURE.md)**
  - 分层架构详解
  - 模块职责划分
  - 数据流分析
  - 设计模式应用
  - 性能优化要点

- **[项目总结](technical/PROJECT_SUMMARY.md)**
  - 项目完整概览
  - 技术栈说明
  - 核心功能介绍
  - 迭代改进历史
  - 测试覆盖情况
  - 与真实 Redis 的对比

---

### 👨‍💻 开发指南

适合想参与项目开发的贡献者:

- **[贡献指南](guides/CONTRIBUTING.md)**
  - 如何报告 Bug
  - 如何提交 PR
  - 代码规范
  - 测试要求
  - 提交消息规范

- **[GitHub 设置指南](guides/GITHUB_SETUP.md)**
  - 创建 GitHub 仓库
  - 推送代码
  - 配置认证
  - 常见问题

---

### 📝 更新日志

记录项目重要的修复和改进:

- **[Python 3.12 语法修复](changelog/PYTHON312_FIXES.md)**
  - 类型注解现代化
  - Optional → | None
  - List/Dict → list/dict
  - 影响文件: 11 个

- **[连接处理修复](changelog/CONNECTION_FIX.md)**
  - 客户端断开连接处理
  - 错误日志优化
  - 异常处理增强
  - 影响文件: 1 个 (~30 行)

- **[redis-cli 兼容性修复](changelog/REDIS_CLI_FIX.md)**
  - COMMAND 命令格式修复
  - 子命令支持 (COUNT, INFO)
  - redis-cli 断言错误修复

---

## 🗂️ 文档结构

```
docs/
├── README.md                    # 本文档 - 文档导航中心
├── guides/                      # 用户指南
│   ├── QUICKSTART.md           # ⭐ 快速开始(推荐)
│   ├── QUICK_TEST.md           # 快速测试
│   ├── TUTORIAL.md             # 📚 完整教程
│   ├── CONTRIBUTING.md         # 贡献指南
│   └── GITHUB_SETUP.md         # GitHub 设置
├── technical/                   # 技术文档
│   ├── ARCHITECTURE.md         # 架构设计
│   └── PROJECT_SUMMARY.md      # 项目总结
└── changelog/                   # 更新日志
    ├── PYTHON312_FIXES.md      # Python 3.12 语法修复
    ├── CONNECTION_FIX.md       # 连接处理修复
    └── REDIS_CLI_FIX.md        # redis-cli 兼容性修复
```

---

## 🎯 推荐阅读路径

### 路径 1: 快速上手(适合急需使用的开发者)

1. [快速开始指南](guides/QUICKSTART.md) - 5 分钟
2. [快速测试指南](guides/QUICK_TEST.md) - 2 分钟
3. 开始使用 PyDis!

### 路径 2: 深度学习(适合想理解原理的开发者)

1. [快速开始指南](guides/QUICKSTART.md) - 5 分钟
2. [完整教程](guides/TUTORIAL.md) - 30-60 分钟
3. [架构设计](technical/ARCHITECTURE.md) - 20-30 分钟
4. [项目总结](technical/PROJECT_SUMMARY.md) - 10-15 分钟
5. 阅读源代码,理解实现细节

### 路径 3: 贡献代码(适合想参与开发的贡献者)

1. [快速开始指南](guides/QUICKSTART.md) - 5 分钟
2. [架构设计](technical/ARCHITECTURE.md) - 20-30 分钟
3. [贡献指南](guides/CONTRIBUTING.md) - 10 分钟
4. 阅读源代码,找到感兴趣的模块
5. 开始编码!

---

## 🔍 快速查找

### 我想...

- **快速启动服务器** → [快速开始 - 启动服务器](guides/QUICKSTART.md#第二步启动服务器)
- **测试连接** → [快速测试指南](guides/QUICK_TEST.md)
- **查看所有命令** → [快速开始 - 常用命令](guides/QUICKSTART.md#常见命令示例)
- **理解 RESP 协议** → [教程 - RESP 协议详解](guides/TUTORIAL.md#2-resp-协议详解)
- **理解异步编程** → [教程 - asyncio 异步编程](guides/TUTORIAL.md#3-asyncio-异步编程)
- **理解架构设计** → [架构设计文档](technical/ARCHITECTURE.md)
- **添加新命令** → [贡献指南 - 添加新命令](guides/CONTRIBUTING.md#添加新命令)
- **提交代码** → [贡献指南](guides/CONTRIBUTING.md)
- **推送到 GitHub** → [GitHub 设置指南](guides/GITHUB_SETUP.md)

---

## ❓ 获取帮助

如果在文档中找不到答案:

1. 🔍 使用浏览器搜索功能(Ctrl+F / Cmd+F)在文档中搜索关键词
2. 💬 在 [GitHub Issues](https://github.com/YOUR_USERNAME/pydis/issues) 提问
3. 📧 联系项目维护者

---

## 🤝 改进文档

发现文档有错误或可以改进的地方?

1. 在 [GitHub Issues](https://github.com/YOUR_USERNAME/pydis/issues) 报告问题
2. 提交 Pull Request 修复
3. 查看[贡献指南](guides/CONTRIBUTING.md)了解更多

---

**PyDis 文档** - 让学习 Redis 和异步编程变得简单 🚀

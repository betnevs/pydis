#!/bin/bash

echo "======================================"
echo "PyDis + redis-cli 连接测试"
echo "======================================"
echo ""

# 检查 redis-cli 是否安装
if ! command -v redis-cli &> /dev/null; then
    echo "❌ redis-cli 未安装"
    echo ""
    echo "请先安装 Redis："
    echo "  macOS:   brew install redis"
    echo "  Ubuntu:  sudo apt-get install redis-tools"
    echo "  CentOS:  sudo yum install redis"
    exit 1
fi

echo "✓ redis-cli 版本: $(redis-cli --version)"
echo ""

# 检查端口 6379 是否可用
if lsof -Pi :6379 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "⚠️  端口 6379 已被占用"
    echo ""
    echo "选项："
    echo "  1. 停止占用端口的服务"
    echo "  2. 使用不同端口启动 PyDis："
    echo "     uv run python main.py --port 7000"
    echo ""
    read -p "是否使用端口 7000 测试？(y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        PORT=7000
    else
        exit 1
    fi
else
    PORT=6379
fi

echo "======================================"
echo "步骤 1: 启动 PyDis 服务器"
echo "======================================"
echo ""
echo "在另一个终端窗口运行："
echo "  cd $(pwd)"
echo "  uv run python main.py --port $PORT"
echo ""
read -p "服务器启动后按 Enter 继续..."
echo ""

echo "======================================"
echo "步骤 2: 测试 redis-cli 连接"
echo "======================================"
echo ""
echo "测试连接到 127.0.0.1:$PORT..."
echo ""

# 测试 PING
echo "测试 PING 命令..."
PONG=$(redis-cli -h 127.0.0.1 -p $PORT PING 2>&1)
if [[ $PONG == "PONG" ]]; then
    echo "✓ PING 成功: $PONG"
else
    echo "✗ PING 失败: $PONG"
    echo ""
    echo "可能的原因："
    echo "  1. PyDis 服务器未启动"
    echo "  2. 端口号不匹配"
    echo "  3. 防火墙阻止连接"
    exit 1
fi
echo ""

# 测试 SET/GET
echo "测试 SET/GET 命令..."
redis-cli -h 127.0.0.1 -p $PORT SET testkey "Hello PyDis" > /dev/null
VALUE=$(redis-cli -h 127.0.0.1 -p $PORT GET testkey)
if [[ $VALUE == "Hello PyDis" ]]; then
    echo "✓ SET/GET 成功: $VALUE"
else
    echo "✗ SET/GET 失败"
    exit 1
fi
echo ""

# 测试 COMMAND
echo "测试 COMMAND 命令..."
CMD_COUNT=$(redis-cli -h 127.0.0.1 -p $PORT COMMAND COUNT 2>&1)
if [[ $CMD_COUNT =~ ^[0-9]+$ ]]; then
    echo "✓ COMMAND 成功: 支持 $CMD_COUNT 个命令"
else
    echo "⚠️  COMMAND 返回: $CMD_COUNT"
    echo "   (这可能是正常的，取决于 redis-cli 版本)"
fi
echo ""

echo "======================================"
echo "步骤 3: 交互式连接"
echo "======================================"
echo ""
echo "现在可以使用 redis-cli 交互式连接："
echo ""
echo "  redis-cli -h 127.0.0.1 -p $PORT"
echo ""
echo "然后尝试以下命令："
echo "  PING"
echo "  SET name 'PyDis'"
echo "  GET name"
echo "  LPUSH tasks task1 task2"
echo "  LRANGE tasks 0 -1"
echo "  HSET user:1 name Alice"
echo "  HGETALL user:1"
echo ""
read -p "按 Enter 启动交互式会话..."
echo ""

redis-cli -h 127.0.0.1 -p $PORT

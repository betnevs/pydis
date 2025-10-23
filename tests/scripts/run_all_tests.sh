#!/bin/bash

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║              PyDis 完整测试套件                              ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 测试结果统计
TOTAL_TESTS=0
PASSED_TESTS=0
FAILED_TESTS=0

# 函数: 打印分隔线
print_separator() {
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
}

# 函数: 打印测试标题
print_title() {
    echo ""
    print_separator
    echo -e "${YELLOW}$1${NC}"
    print_separator
    echo ""
}

# 函数: 检查服务器是否运行
check_server() {
    if lsof -Pi :6379 -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo -e "${GREEN}✓${NC} PyDis 服务器正在运行 (端口 6379)"
        return 0
    else
        echo -e "${RED}✗${NC} PyDis 服务器未运行"
        echo ""
        echo "请在另一个终端启动服务器:"
        echo "  python main.py"
        echo ""
        return 1
    fi
}

# 步骤 1: 单元测试
print_title "步骤 1/3: 单元测试"

echo "运行 RESP 协议测试..."
if uv run pytest tests/test_resp.py -v; then
    echo -e "\n${GREEN}✓ 单元测试通过${NC}\n"
    PASSED_TESTS=$((PASSED_TESTS + 1))
else
    echo -e "\n${RED}✗ 单元测试失败${NC}\n"
    FAILED_TESTS=$((FAILED_TESTS + 1))
fi
TOTAL_TESTS=$((TOTAL_TESTS + 1))

# 步骤 2: 集成测试
print_title "步骤 2/3: 集成测试"

# 检查服务器
if ! check_server; then
    echo -e "${YELLOW}跳过集成测试 (需要运行的服务器)${NC}"
    echo ""
else
    echo ""

    # 连接测试
    echo "━━━ 连接处理测试 ━━━"
    echo ""
    if uv run python tests/integration/test_connection.py; then
        echo -e "\n${GREEN}✓ 连接测试通过${NC}\n"
        PASSED_TESTS=$((PASSED_TESTS + 1))
    else
        echo -e "\n${RED}✗ 连接测试失败${NC}\n"
        FAILED_TESTS=$((FAILED_TESTS + 1))
    fi
    TOTAL_TESTS=$((TOTAL_TESTS + 1))

    echo ""

    # COMMAND 子命令测试
    echo "━━━ COMMAND 子命令测试 ━━━"
    echo ""
    if uv run python tests/integration/test_command_subcommands.py; then
        echo -e "\n${GREEN}✓ COMMAND 测试通过${NC}\n"
        PASSED_TESTS=$((PASSED_TESTS + 1))
    else
        echo -e "\n${RED}✗ COMMAND 测试失败${NC}\n"
        FAILED_TESTS=$((FAILED_TESTS + 1))
    fi
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
fi

# 步骤 3: redis-cli 测试
print_title "步骤 3/3: redis-cli 兼容性测试"

# 检查 redis-cli
if ! command -v redis-cli &> /dev/null; then
    echo -e "${YELLOW}跳过 redis-cli 测试 (redis-cli 未安装)${NC}"
    echo ""
    echo "安装 redis-cli:"
    echo "  macOS:   brew install redis"
    echo "  Ubuntu:  sudo apt-get install redis-tools"
    echo ""
else
    # 检查服务器
    if ! check_server; then
        echo -e "${YELLOW}跳过 redis-cli 测试 (需要运行的服务器)${NC}"
        echo ""
    else
        echo ""
        echo "测试 PING..."
        if redis-cli -h 127.0.0.1 -p 6379 PING > /dev/null 2>&1; then
            echo -e "${GREEN}✓${NC} PING 成功"

            echo "测试 SET/GET..."
            redis-cli -h 127.0.0.1 -p 6379 SET test_key "test_value" > /dev/null 2>&1
            VALUE=$(redis-cli -h 127.0.0.1 -p 6379 GET test_key 2>&1)
            if [[ $VALUE == "test_value" ]]; then
                echo -e "${GREEN}✓${NC} SET/GET 成功"

                echo "测试 COMMAND COUNT..."
                COUNT=$(redis-cli -h 127.0.0.1 -p 6379 COMMAND COUNT 2>&1)
                if [[ $COUNT =~ ^[0-9]+$ ]]; then
                    echo -e "${GREEN}✓${NC} COMMAND COUNT 成功 (支持 $COUNT 个命令)"
                    echo ""
                    echo -e "${GREEN}✓ redis-cli 测试通过${NC}\n"
                    PASSED_TESTS=$((PASSED_TESTS + 1))
                else
                    echo -e "${RED}✗${NC} COMMAND COUNT 失败"
                    echo ""
                    echo -e "${RED}✗ redis-cli 测试失败${NC}\n"
                    FAILED_TESTS=$((FAILED_TESTS + 1))
                fi
            else
                echo -e "${RED}✗${NC} SET/GET 失败"
                echo ""
                echo -e "${RED}✗ redis-cli 测试失败${NC}\n"
                FAILED_TESTS=$((FAILED_TESTS + 1))
            fi
        else
            echo -e "${RED}✗${NC} PING 失败"
            echo ""
            echo -e "${RED}✗ redis-cli 测试失败${NC}\n"
            FAILED_TESTS=$((FAILED_TESTS + 1))
        fi
        TOTAL_TESTS=$((TOTAL_TESTS + 1))
    fi
fi

# 测试总结
echo ""
print_separator
echo -e "${YELLOW}测试总结${NC}"
print_separator
echo ""
echo "  总测试数: $TOTAL_TESTS"
echo -e "  ${GREEN}通过:    $PASSED_TESTS${NC}"
if [ $FAILED_TESTS -gt 0 ]; then
    echo -e "  ${RED}失败:    $FAILED_TESTS${NC}"
else
    echo "  失败:    $FAILED_TESTS"
fi
echo ""

if [ $FAILED_TESTS -eq 0 ] && [ $TOTAL_TESTS -gt 0 ]; then
    echo -e "${GREEN}╔══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║            🎉 所有测试通过! PyDis 运行正常! 🎉             ║${NC}"
    echo -e "${GREEN}╚══════════════════════════════════════════════════════════════╝${NC}"
    exit 0
else
    echo -e "${RED}╔══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${RED}║               ⚠️  有测试失败,请检查错误信息               ║${NC}"
    echo -e "${RED}╚══════════════════════════════════════════════════════════════╝${NC}"
    exit 1
fi

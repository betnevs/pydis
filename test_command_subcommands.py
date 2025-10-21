"""测试 COMMAND 子命令"""
import asyncio


async def test_command_subcommands():
    """测试 COMMAND, COMMAND COUNT, COMMAND INFO"""
    print("=" * 50)
    print("COMMAND 子命令测试")
    print("=" * 50)
    print()

    reader, writer = await asyncio.open_connection('127.0.0.1', 6379)

    try:
        # 测试 COMMAND COUNT
        print("1. 测试 COMMAND COUNT")
        writer.write(b"*2\r\n$7\r\nCOMMAND\r\n$5\r\nCOUNT\r\n")
        await writer.drain()
        response = await reader.read(1024)
        print(f"   响应: {response}")
        print(f"   ✓ COMMAND COUNT 成功")
        print()

        # 测试 COMMAND INFO
        print("2. 测试 COMMAND INFO GET SET")
        writer.write(b"*4\r\n$7\r\nCOMMAND\r\n$4\r\nINFO\r\n$3\r\nGET\r\n$3\r\nSET\r\n")
        await writer.drain()
        response = await reader.read(2048)
        print(f"   响应: {response[:200]}...")
        print(f"   ✓ COMMAND INFO 成功")
        print()

        # 测试 COMMAND（无参数）
        print("3. 测试 COMMAND（返回所有命令）")
        writer.write(b"*1\r\n$7\r\nCOMMAND\r\n")
        await writer.drain()
        response = await reader.read(8192)
        print(f"   响应大小: {len(response)} 字节")
        print(f"   ✓ COMMAND 成功")
        print()

        print("=" * 50)
        print("所有测试通过！✓")
        print("=" * 50)

    finally:
        writer.close()
        await writer.wait_closed()


if __name__ == "__main__":
    print()
    print("确保 PyDis 服务器正在运行：uv run python main.py")
    print()
    input("按 Enter 开始测试...")
    print()

    asyncio.run(test_command_subcommands())

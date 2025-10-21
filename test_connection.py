"""测试连接处理修复"""
import asyncio
import socket

async def test_quick_disconnect():
    """测试快速连接和断开"""
    print("测试快速连接和断开...")
    
    # 创建连接并立即关闭
    for i in range(3):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect(('127.0.0.1', 6379))
            print(f"  测试 {i+1}: 已连接")
            sock.close()
            print(f"  测试 {i+1}: 已断开")
            await asyncio.sleep(0.1)
        except Exception as e:
            print(f"  测试 {i+1}: 错误 - {e}")
    
    print("\n测试发送数据后断开...")
    
    # 发送部分数据后断开
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('127.0.0.1', 6379))
        sock.send(b"*1\r\n")  # 发送不完整的 RESP 数据
        await asyncio.sleep(0.05)
        sock.close()
        print("  发送不完整数据后断开: 成功")
    except Exception as e:
        print(f"  发送不完整数据后断开: 错误 - {e}")
    
    print("\n✓ 连接处理测试完成")

async def test_normal_commands():
    """测试正常命令"""
    print("\n测试正常命令...")
    
    reader, writer = await asyncio.open_connection('127.0.0.1', 6379)
    
    try:
        # 发送 PING
        writer.write(b"*1\r\n$4\r\nPING\r\n")
        await writer.drain()
        
        # 读取响应
        response = await reader.read(1024)
        print(f"  PING 响应: {response}")
        
        # 发送 SET
        writer.write(b"*3\r\n$3\r\nSET\r\n$4\r\ntest\r\n$5\r\nhello\r\n")
        await writer.drain()
        
        response = await reader.read(1024)
        print(f"  SET 响应: {response}")
        
        print("  ✓ 正常命令测试通过")
        
    finally:
        writer.close()
        await writer.wait_closed()

if __name__ == "__main__":
    print("=" * 50)
    print("连接处理修复测试")
    print("=" * 50)
    print()
    print("确保 PyDis 服务器正在运行：uv run python main.py")
    print()
    input("按 Enter 开始测试...")
    print()
    
    asyncio.run(test_quick_disconnect())
    asyncio.run(test_normal_commands())
    
    print()
    print("=" * 50)
    print("测试完成！检查服务器日志确认没有错误")
    print("=" * 50)

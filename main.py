"""
PyDis - 生产级 Python Redis 实现

使用方法：
    python main.py [--host HOST] [--port PORT]

示例：
    python main.py                    # 使用默认配置 (127.0.0.1:6379)
    python main.py --port 7000        # 自定义端口
    python main.py --host 0.0.0.0     # 允许远程连接
"""

import asyncio
import argparse


def main():
    """命令行入口"""
    parser = argparse.ArgumentParser(description="PyDis - Production-grade Redis in Python")
    parser.add_argument(
        "--host", type=str, default="127.0.0.1", help="Server host (default: 127.0.0.1)"
    )
    parser.add_argument(
        "--port", type=int, default=6379, help="Server port (default: 6379)"
    )

    args = parser.parse_args()

    # 导入并启动服务器
    from pydis.server.redis_server import RedisServer

    async def run_server():
        server = RedisServer(host=args.host, port=args.port)
        try:
            await server.start()
        except KeyboardInterrupt:
            print("\nReceived Ctrl+C, shutting down...")
            await server.stop()

    asyncio.run(run_server())


if __name__ == "__main__":
    main()

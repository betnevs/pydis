"""
Redis 服务器实现

这是整个系统的核心，负责：
1. 监听 TCP 连接
2. 处理客户端请求
3. 执行命令
4. 返回响应

教学要点：
1. 使用 asyncio 实现高性能异步 I/O
2. 每个客户端连接是一个独立的协程
3. 服务器可以同时处理成千上万的并发连接
4. Python 3.12 的 asyncio 性能已经非常优秀
"""

import asyncio
import logging
from uuid import uuid4

from ..protocol.resp import RESPParser, RESPEncoder, RESPError
from ..datastructures.store import Store
from ..commands import registry, CommandContext


# 配置日志
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class RedisServer:
    """
    Redis 服务器

    教学要点：
    1. 使用面向对象设计，封装服务器逻辑
    2. 职责单一：只负责网络层，业务逻辑在命令层
    3. 可配置：主机、端口等参数可以自定义
    """

    def __init__(self, host: str = "127.0.0.1", port: int = 6379):
        """
        初始化服务器

        Args:
            host: 监听地址，默认 127.0.0.1（仅本地访问）
            port: 监听端口，默认 6379（Redis 标准端口）

        教学要点：
        1. 127.0.0.1 只允许本地连接，0.0.0.0 允许远程连接
        2. 6379 是 Redis 的标准端口
        3. Store 是全局单例，所有连接共享数据
        """
        self.host = host
        self.port = port
        self.store = Store()
        self.server: asyncio.Server | None = None
        self.client_count = 0  # 连接计数器

    async def handle_client(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        """
        处理单个客户端连接

        Args:
            reader: 异步读取器，用于接收客户端数据
            writer: 异步写入器，用于发送响应给客户端

        教学要点：
        1. 每个客户端连接都会调用这个方法（在独立的协程中）
        2. reader 和 writer 是 asyncio 的核心抽象
        3. 使用 try-finally 确保连接一定会被关闭
        4. 异常处理很重要：一个客户端出错不应影响其他客户端
        """
        # 获取客户端地址
        client_addr = writer.get_extra_info("peername")
        client_id = str(uuid4())[:8]  # 生成短 ID
        self.client_count += 1

        logger.info(f"[{client_id}] New connection from {client_addr}")

        # 创建 RESP 解析器
        parser = RESPParser()

        try:
            while True:
                # 1. 解析客户端请求
                try:
                    request = await parser.parse_stream(reader)
                except RESPError as e:
                    # 如果是连接关闭错误，直接退出循环
                    if "Connection closed" in str(e):
                        logger.debug(f"[{client_id}] Client closed connection")
                        break
                    # 其他 RESP 错误，尝试发送错误响应
                    logger.warning(f"[{client_id}] RESP parse error: {e}")
                    await self._send_error(writer, str(e))
                    continue
                except asyncio.IncompleteReadError:
                    # 客户端关闭连接
                    logger.debug(f"[{client_id}] Client disconnected (incomplete read)")
                    break
                except Exception as e:
                    logger.error(f"[{client_id}] Unexpected parse error: {e}")
                    break

                # 2. 检查请求格式
                if request is None:
                    # 客户端发送了空请求
                    break

                if not isinstance(request, list) or len(request) == 0:
                    await self._send_error(writer, "ERR invalid request format")
                    continue

                # 3. 执行命令
                try:
                    # 创建命令上下文
                    ctx = CommandContext(store=self.store, args=request, client_id=client_id)

                    # 执行命令
                    result = await registry.execute(ctx)

                    # 4. 发送响应
                    try:
                        response = RESPEncoder.encode(result)
                        writer.write(response)
                        await writer.drain()

                        # 日志记录（仅记录命令名）
                        command_name = request[0].decode("utf-8") if request else "UNKNOWN"
                        logger.debug(f"[{client_id}] Executed: {command_name}")
                    except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
                        # 客户端在响应发送过程中断开连接
                        logger.debug(f"[{client_id}] Client disconnected during response")
                        break

                except ValueError as e:
                    # 命令错误（参数错误、未知命令等）
                    await self._send_error(writer, str(e))
                except TypeError as e:
                    # 类型错误（操作了错误类型的键）
                    await self._send_error(writer, str(e))
                except Exception as e:
                    # 其他未知错误
                    logger.error(f"[{client_id}] Command execution error: {e}", exc_info=True)
                    await self._send_error(writer, f"ERR {str(e)}")

        finally:
            # 关闭连接
            try:
                writer.close()
                await writer.wait_closed()
            except (ConnectionResetError, BrokenPipeError):
                # 连接已被客户端关闭，这是正常情况
                pass
            except Exception as e:
                logger.warning(f"[{client_id}] Error closing connection: {e}")

            self.client_count -= 1
            logger.info(f"[{client_id}] Connection closed. Active connections: {self.client_count}")

    async def _send_error(self, writer: asyncio.StreamWriter, error_msg: str) -> None:
        """
        发送错误响应

        教学要点：
        1. 统一的错误处理方法，避免代码重复
        2. 使用 RESP 错误格式
        3. drain() 确保数据真正发送出去
        4. 优雅处理连接已关闭的情况
        """
        try:
            response = RESPEncoder.encode_error(error_msg)
            writer.write(response)
            await writer.drain()
        except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
            # 连接已关闭，无法发送错误响应，静默忽略
            pass
        except Exception as e:
            # 记录其他未预期的错误
            logger.debug(f"Failed to send error response: {e}")

    async def start(self) -> None:
        """
        启动服务器

        教学要点：
        1. asyncio.start_server 创建 TCP 服务器
        2. serve_forever() 让服务器一直运行
        3. 使用上下文管理器（async with）自动管理资源
        """
        logger.info(f"Starting PyDis server on {self.host}:{self.port}")

        # 创建服务器
        self.server = await asyncio.start_server(self.handle_client, self.host, self.port)

        # 获取服务器绑定的地址
        addrs = ", ".join(str(sock.getsockname()) for sock in self.server.sockets)
        logger.info(f"Server is listening on {addrs}")
        logger.info("Press Ctrl+C to stop the server")

        # 启动服务器
        async with self.server:
            await self.server.serve_forever()

    async def stop(self) -> None:
        """
        停止服务器

        教学要点：
        1. 优雅关闭：等待现有连接完成
        2. 生产环境应该有超时控制
        """
        if self.server:
            logger.info("Stopping server...")
            self.server.close()
            await self.server.wait_closed()
            logger.info("Server stopped")


async def main():
    """
    主函数

    教学要点：
    1. 创建服务器实例
    2. 捕获 KeyboardInterrupt 优雅退出
    3. 这是 asyncio 程序的标准结构
    """
    server = RedisServer()

    try:
        await server.start()
    except KeyboardInterrupt:
        logger.info("\nReceived Ctrl+C, shutting down...")
        await server.stop()
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        await server.stop()


if __name__ == "__main__":
    # Python 3.7+ 的标准启动方式
    asyncio.run(main())

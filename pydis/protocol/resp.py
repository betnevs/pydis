"""
RESP (REdis Serialization Protocol) 协议实现

这个模块实现了 Redis 的序列化协议，负责在客户端和服务器之间进行数据编码和解码。

RESP 协议规范：
- Simple String: +OK\r\n
- Error: -Error message\r\n
- Integer: :1000\r\n
- Bulk String: $6\r\nfoobar\r\n
- Array: *2\r\n$3\r\nfoo\r\n$3\r\nbar\r\n
- Null: $-1\r\n
"""

import asyncio
from typing import Any


class RESPError(Exception):
    """RESP 协议相关的异常"""

    pass


class RESPParser:
    """
    RESP 协议解析器

    这个类负责将字节流解析成 Python 对象，以及将 Python 对象编码成 RESP 格式。
    使用状态机模式逐字节解析，支持流式处理大数据。
    """

    # RESP 协议的行分隔符
    CRLF = b"\r\n"

    async def parse_stream(self, reader: asyncio.StreamReader) -> Any:
        """
        从异步流中解析 RESP 数据

        Args:
            reader: asyncio.StreamReader 对象，用于读取网络数据

        Returns:
            解析后的 Python 对象（可能是 str, int, list, None 等）

        教学要点：
        1. 使用 asyncio.StreamReader 进行异步 I/O，避免阻塞
        2. 先读取第一个字节判断类型，再根据类型调用对应的解析方法
        3. 这种设计模式叫做"策略模式"，根据不同类型选择不同的处理策略
        """
        # 读取第一个字节，用于判断数据类型
        type_byte = await reader.read(1)

        if not type_byte:
            raise RESPError("Connection closed")

        # 根据类型标识符，调用对应的解析方法
        if type_byte == b"+":
            return await self._parse_simple_string(reader)
        elif type_byte == b"-":
            return await self._parse_error(reader)
        elif type_byte == b":":
            return await self._parse_integer(reader)
        elif type_byte == b"$":
            return await self._parse_bulk_string(reader)
        elif type_byte == b"*":
            return await self._parse_array(reader)
        else:
            raise RESPError(f"Unknown RESP type: {type_byte}")

    async def _read_until_crlf(self, reader: asyncio.StreamReader) -> bytes:
        """
        读取数据直到遇到 \r\n

        这是 RESP 协议的核心工具方法，因为 RESP 使用 \r\n 作为行分隔符。

        教学要点：
        1. 使用 readuntil() 方法高效地读取到特定分隔符
        2. 去掉结尾的 \r\n，返回纯净的数据
        3. 异常处理：如果连接断开，会抛出 IncompleteReadError
        """
        try:
            line = await reader.readuntil(self.CRLF)
            # 去掉末尾的 \r\n
            return line[:-2]
        except asyncio.IncompleteReadError:
            raise RESPError("Incomplete RESP data")

    async def _parse_simple_string(self, reader: asyncio.StreamReader) -> str:
        """
        解析简单字符串: +OK\r\n

        Simple String 用于返回简单的状态信息，如 "OK"。
        不能包含 \r\n，适合短小的响应。
        """
        line = await self._read_until_crlf(reader)
        return line.decode("utf-8")

    async def _parse_error(self, reader: asyncio.StreamReader) -> Exception:
        """
        解析错误信息: -ERR unknown command\r\n

        教学要点：
        1. Redis 使用特殊的错误类型来区分正常响应和错误
        2. 错误信息会被包装成 Python 异常，但不会立即抛出
        3. 调用者可以选择如何处理这个错误对象
        """
        line = await self._read_until_crlf(reader)
        error_msg = line.decode("utf-8")
        return RESPError(error_msg)

    async def _parse_integer(self, reader: asyncio.StreamReader) -> int:
        """
        解析整数: :1000\r\n

        Integer 类型用于返回数值，如计数、索引等。
        """
        line = await self._read_until_crlf(reader)
        return int(line)

    async def _parse_bulk_string(self, reader: asyncio.StreamReader) -> bytes | None:
        """
        解析批量字符串: $6\r\nfoobar\r\n

        Bulk String 是 RESP 中最重要的类型之一：
        1. 第一行是字符串长度
        2. 第二行是实际内容
        3. 支持二进制安全（可以包含任意字节）
        4. $-1\r\n 表示 NULL

        教学要点：
        1. 先读取长度，再根据长度读取确切的字节数
        2. 这种设计避免了转义字符的问题，实现了二进制安全
        3. 返回 bytes 而不是 str，因为数据可能是二进制的
        """
        # 读取长度
        length_bytes = await self._read_until_crlf(reader)
        length = int(length_bytes)

        # -1 表示 NULL
        if length == -1:
            return None

        # 读取指定长度的数据
        data = await reader.readexactly(length)

        # 读取并丢弃结尾的 \r\n
        await reader.readexactly(2)

        return data

    async def _parse_array(self, reader: asyncio.StreamReader) -> list | None:
        """
        解析数组: *2\r\n$3\r\nfoo\r\n$3\r\nbar\r\n

        Array 是 RESP 中最复杂的类型：
        1. 第一行是数组元素个数
        2. 后面依次是每个元素（可以是任意 RESP 类型）
        3. 支持嵌套（数组的元素可以是数组）
        4. *-1\r\n 表示 NULL

        教学要点：
        1. 递归解析：数组元素可以是任意类型，包括数组本身
        2. 这是一个典型的递归数据结构
        3. Redis 命令就是通过数组发送的，如 SET key value 会被编码为：
           *3\r\n$3\r\nSET\r\n$3\r\nkey\r\n$5\r\nvalue\r\n
        """
        # 读取数组长度
        count_bytes = await self._read_until_crlf(reader)
        count = int(count_bytes)

        # -1 表示 NULL
        if count == -1:
            return None

        # 递归解析每个元素
        result = []
        for _ in range(count):
            element = await self.parse_stream(reader)
            result.append(element)

        return result


class RESPEncoder:
    """
    RESP 协议编码器

    将 Python 对象编码成 RESP 格式的字节串，用于服务器响应客户端。

    教学要点：
    1. 编码器是解析器的逆过程
    2. 使用静态方法，因为编码过程是无状态的
    3. 支持多种 Python 类型，自动选择最合适的 RESP 类型
    """

    @staticmethod
    def encode(obj: Any) -> bytes:
        """
        将 Python 对象编码成 RESP 格式

        Args:
            obj: Python 对象（str, bytes, int, list, None, Exception）

        Returns:
            RESP 格式的字节串

        教学要点：
        1. 使用类型检查（isinstance）来选择编码方法
        2. 这是一个多态的例子：同一个方法可以处理多种类型
        3. Python 3.10+ 可以用 match-case，这里为了兼容性用 if-elif
        """
        if obj is None:
            return RESPEncoder.encode_null()
        elif isinstance(obj, bytes):
            return RESPEncoder.encode_bulk_string(obj)
        elif isinstance(obj, str):
            return RESPEncoder.encode_simple_string(obj)
        elif isinstance(obj, int):
            return RESPEncoder.encode_integer(obj)
        elif isinstance(obj, list):
            return RESPEncoder.encode_array(obj)
        elif isinstance(obj, Exception):
            return RESPEncoder.encode_error(str(obj))
        else:
            # 未知类型转为字符串处理
            return RESPEncoder.encode_simple_string(str(obj))

    @staticmethod
    def encode_simple_string(s: str) -> bytes:
        """编码简单字符串: +OK\r\n"""
        return f"+{s}\r\n".encode("utf-8")

    @staticmethod
    def encode_error(error_msg: str) -> bytes:
        """编码错误: -Error message\r\n"""
        return f"-{error_msg}\r\n".encode("utf-8")

    @staticmethod
    def encode_integer(n: int) -> bytes:
        """编码整数: :1000\r\n"""
        return f":{n}\r\n".encode("utf-8")

    @staticmethod
    def encode_bulk_string(data: bytes) -> bytes:
        """
        编码批量字符串: $6\r\nfoobar\r\n

        教学要点：
        1. 先计算长度，写入长度行
        2. 再写入实际数据
        3. 最后加上 \r\n
        """
        length = len(data)
        return f"${length}\r\n".encode("utf-8") + data + b"\r\n"

    @staticmethod
    def encode_null() -> bytes:
        """编码 NULL: $-1\r\n"""
        return b"$-1\r\n"

    @staticmethod
    def encode_array(arr: list) -> bytes:
        """
        编码数组: *2\r\n$3\r\nfoo\r\n$3\r\nbar\r\n

        教学要点：
        1. 先写入数组长度
        2. 递归编码每个元素
        3. 拼接所有编码结果
        """
        if arr is None:
            return b"*-1\r\n"

        # 编码数组头部（元素个数）
        result = f"*{len(arr)}\r\n".encode("utf-8")

        # 递归编码每个元素
        for item in arr:
            result += RESPEncoder.encode(item)

        return result

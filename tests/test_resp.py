"""
RESP 协议测试

这个测试文件演示了如何使用 RESP 编码器和解析器。
"""

import asyncio
import pytest
from io import BytesIO
from pydis.protocol.resp import RESPParser, RESPEncoder, RESPError


class MockStreamReader:
    """模拟 asyncio.StreamReader 用于测试"""

    def __init__(self, data: bytes):
        self.data = data
        self.position = 0

    async def read(self, n: int) -> bytes:
        result = self.data[self.position : self.position + n]
        self.position += n
        return result

    async def readuntil(self, separator: bytes) -> bytes:
        start = self.position
        index = self.data.find(separator, start)
        if index == -1:
            raise asyncio.IncompleteReadError(self.data[start:], None)
        self.position = index + len(separator)
        return self.data[start : self.position]

    async def readexactly(self, n: int) -> bytes:
        result = self.data[self.position : self.position + n]
        if len(result) < n:
            raise asyncio.IncompleteReadError(result, n)
        self.position += n
        return result


@pytest.mark.asyncio
async def test_parse_simple_string():
    """测试简单字符串解析"""
    parser = RESPParser()
    reader = MockStreamReader(b"+OK\r\n")
    result = await parser.parse_stream(reader)
    assert result == "OK"


@pytest.mark.asyncio
async def test_parse_integer():
    """测试整数解析"""
    parser = RESPParser()
    reader = MockStreamReader(b":1000\r\n")
    result = await parser.parse_stream(reader)
    assert result == 1000


@pytest.mark.asyncio
async def test_parse_bulk_string():
    """测试批量字符串解析"""
    parser = RESPParser()
    reader = MockStreamReader(b"$6\r\nfoobar\r\n")
    result = await parser.parse_stream(reader)
    assert result == b"foobar"


@pytest.mark.asyncio
async def test_parse_null_bulk_string():
    """测试 NULL 批量字符串"""
    parser = RESPParser()
    reader = MockStreamReader(b"$-1\r\n")
    result = await parser.parse_stream(reader)
    assert result is None


@pytest.mark.asyncio
async def test_parse_array():
    """测试数组解析"""
    parser = RESPParser()
    # *2\r\n$3\r\nfoo\r\n$3\r\nbar\r\n
    reader = MockStreamReader(b"*2\r\n$3\r\nfoo\r\n$3\r\nbar\r\n")
    result = await parser.parse_stream(reader)
    assert result == [b"foo", b"bar"]


def test_encode_simple_string():
    """测试简单字符串编码"""
    result = RESPEncoder.encode("OK")
    assert result == b"+OK\r\n"


def test_encode_integer():
    """测试整数编码"""
    result = RESPEncoder.encode(1000)
    assert result == b":1000\r\n"


def test_encode_bulk_string():
    """测试批量字符串编码"""
    result = RESPEncoder.encode(b"foobar")
    assert result == b"$6\r\nfoobar\r\n"


def test_encode_null():
    """测试 NULL 编码"""
    result = RESPEncoder.encode(None)
    assert result == b"$-1\r\n"


def test_encode_array():
    """测试数组编码"""
    result = RESPEncoder.encode([b"foo", b"bar"])
    assert result == b"*2\r\n$3\r\nfoo\r\n$3\r\nbar\r\n"


def test_encode_error():
    """测试错误编码"""
    result = RESPEncoder.encode(Exception("Error message"))
    assert result == b"-Error message\r\n"

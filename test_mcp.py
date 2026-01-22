#!/usr/bin/env python3
"""手动测试MCP服务器"""
import asyncio
import json
import subprocess
import sys

async def test_mcp():
    """测试MCP服务器"""
    # 启动服务器
    proc = subprocess.Popen(
        ["/app/auto-mcp-upload/data/1354/.venv/bin/python", "-m", "iceberg_mcp_server.server"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env={"MCP_TEST_MODE": "true"},
        cwd="/app/auto-mcp-upload/data/1354"
    )

    # 等待服务器启动
    await asyncio.sleep(2)

    # 发送初始化请求
    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "test-client", "version": "1.0.0"}
        }
    }

    print("发送初始化请求...")
    proc.stdin.write((json.dumps(init_request) + "\n").encode())
    proc.stdin.flush()

    # 读取响应
    response_line = proc.stdout.readline()
    print(f"初始化响应: {response_line.decode()}")

    # 发送工具列表请求（不带params）
    tools_request = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list"
    }

    print("\n发送工具列表请求...")
    proc.stdin.write((json.dumps(tools_request) + "\n").encode())
    proc.stdin.flush()

    # 读取响应
    response_line = proc.stdout.readline()
    print(f"工具列表响应: {response_line.decode()}")

    # 尝试调用工具
    call_request = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {
            "name": "get_schema",
            "arguments": {}
        }
    }

    print("\n发送get_schema工具调用请求...")
    proc.stdin.write((json.dumps(call_request) + "\n").encode())
    proc.stdin.flush()

    # 读取响应
    response_line = proc.stdout.readline()
    print(f"get_schema响应: {response_line.decode()}")

    # 关闭服务器
    proc.terminate()
    proc.wait()

if __name__ == "__main__":
    asyncio.run(test_mcp())
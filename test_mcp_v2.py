#!/usr/bin/env python3
"""测试FastMCP服务器"""
import asyncio
import json
import subprocess
import sys

async def test_fastmcp():
    """测试FastMCP服务器"""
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

    # 读取响应，跳过非JSON行
    for _ in range(10):
        response_line = proc.stdout.readline()
        if not response_line:
            break
        line = response_line.decode().strip()
        if line.startswith("{"):
            print(f"初始化响应: {line}")
            break

    # 发送initialized通知
    initialized = {
        "jsonrpc": "2.0",
        "method": "notifications/initialized"
    }

    print("\n发送initialized通知...")
    proc.stdin.write((json.dumps(initialized) + "\n").encode())
    proc.stdin.flush()

    # 等待一下
    await asyncio.sleep(1)

    # 发送工具列表请求
    tools_request = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list"
    }

    print("\n发送工具列表请求...")
    proc.stdin.write((json.dumps(tools_request) + "\n").encode())
    proc.stdin.flush()

    # 读取响应
    for _ in range(10):
        response_line = proc.stdout.readline()
        if not response_line:
            break
        line = response_line.decode().strip()
        if line.startswith("{"):
            print(f"工具列表响应: {line}")
            response = json.loads(line)
            if "result" in response and "tools" in response["result"]:
                tools = response["result"]["tools"]
                print(f"\n✅ 成功获取到 {len(tools)} 个工具:")
                for i, tool in enumerate(tools, 1):
                    print(f"   {i}. {tool.get('name')}: {tool.get('description')}")
            break

    # 关闭服务器
    proc.terminate()
    proc.wait()

if __name__ == "__main__":
    asyncio.run(test_fastmcp())
# client.py
import asyncio
from mcp.client.stdio import stdio_client
from mcp import ClientSession, StdioServerParameters

async def main():
    server_params = StdioServerParameters(
        command="python3",
        args=["./server.py"]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            # Check available tools (optional, for debugging)
            tools = await session.list_tools()
            print("Available tools:", tools)

            # Call your repo creation tool
            response = await session.call_tool("create_repo", {
                "repo_name": "my-mcp-test",
                "description": "Repo created via MCP + Playwright",
                "private": False
            })

            print("Response:", response)

asyncio.run(main())

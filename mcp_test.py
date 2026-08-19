import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

MCP_URL = "http://localhost:3001/mcp"

async def main():
    async with streamable_http_client(MCP_URL) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("Connected! Listing tools...\n")

            tools = await session.list_tools()
            for t in tools.tools:
                print(f"- {t.name}")

            print("\nCalling whoami...\n")
            result = await session.call_tool("whoami", {})
            for content in result.content:
                print(content.text)

asyncio.run(main())
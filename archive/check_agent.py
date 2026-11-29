"""Проверка: агентский транспорт MCP -> сервер -> cce_auto."""

import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    params = StdioServerParameters(
        command="python",
        args=["-m", "mcp_server.server"],
        cwd=".",
    )

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 1. Список инструментов — сервер точно жив?
            tools = await session.list_tools()
            names = [t.name for t in tools.tools]
            print("Инструменты:", names)

            # 2. Вызов нашего расчёта
            result = await session.call_tool(
                "cce_auto",
                {
                    "model_path": r"C:\Temp\Example1_Oil_Sample.pvi",
                    "min_temp": 103,
                    "max_temp": 203,
                    "num_temps": 3,
                    "min_press": 100,
                    "max_press": 10000,
                    "num_press": 4,
                },
            )
            print("Результат:")
            print(result.content[0].text[:500])


asyncio.run(main())

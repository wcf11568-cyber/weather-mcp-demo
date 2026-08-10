import json
import requests
from mcp.server import Server, NotificationOptions
from mcp.server.models import InitializationOptions
import mcp.server.stdio
import mcp.types as types

# 创建 MCP Server 实例
server = Server("weather-server")

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """定义这个 MCP Server 提供哪些工具"""
    return [
        types.Tool(
            name="get_weather",
            description="获取指定城市的天气信息",
            inputSchema={
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "城市名称，如 New York"}
                },
                "required": ["city"]
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(
    name: str, 
    arguments: dict | None
) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    """实际执行工具调用的逻辑"""
    if name != "get_weather":
        raise ValueError(f"Unknown tool: {name}")
    
    city = arguments.get("city", "New York")
    
    # 用 wttr.in 免费天气 API
    url = f"https://wttr.in/{city}?format=j1"
    response = requests.get(url)
    data = response.json()
    
    current = data.get("current_condition", [{}])[0]
    temp_f = current.get("temp_F", "N/A")
    weather_desc = current.get("weatherDesc", [{}])[0].get("value", "N/A")
    wind_speed = current.get("windspeedKmph", "N/A")
    humidity = current.get("humidity", "N/A")
    
    result = f"""城市: {city}
温度: {temp_f}°F
天气: {weather_desc}
风速: {wind_speed} km/h
湿度: {humidity}%"""
    
    return [types.TextContent(type="text", text=result.strip())]

async def main():
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="weather-server",
                server_version="0.1.0"
            )
        )

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
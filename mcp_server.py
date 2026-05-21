"""
MCP Server for Arrivia Travel Recommendations
Exposes tools that AI agents can discover and invoke
"""
import asyncio
import json
from mcp.server import Server
from mcp.types import Tool, TextContent
import httpx

# MCP Server instance
server = Server("arrivia-travel-recommendations")

# Base URL for the FastAPI backend
API_BASE_URL = "http://localhost:8000"


@server.list_tools()
async def list_tools() -> list[Tool]:
    """
    List available tools for AI agents
    
    These tools allow AI agents to:
    1. Get member profiles
    2. Get partner configurations
    3. Generate personalized recommendations
    """
    return [
        Tool(
            name="get_member_profile",
            description=(
                "Retrieve a member's profile including loyalty tier and travel history. "
                "Use this to understand the member's preferences before generating recommendations."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "The unique identifier for the member"
                    }
                },
                "required": ["member_id"]
            }
        ),
        Tool(
            name="get_partner_config",
            description=(
                "Retrieve partner-specific configuration including recommendation caps, "
                "category exclusions, and loyalty policies. Use this to understand "
                "what rules will be applied to recommendations."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "partner_id": {
                        "type": "string",
                        "description": "The unique identifier for the partner"
                    }
                },
                "required": ["partner_id"]
            }
        ),
        Tool(
            name="get_recommendations",
            description=(
                "Generate personalized travel recommendations for a member. "
                "This automatically enforces partner-specific rules including "
                "recommendation caps, category exclusions, and loyalty discounts. "
                "Returns filtered recommendations with explanations of which rules were applied."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "description": "The unique identifier for the member"
                    },
                    "partner_id": {
                        "type": "string",
                        "description": "The unique identifier for the partner"
                    }
                },
                "required": ["member_id", "partner_id"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """
    Handle tool invocations from AI agents
    
    This is where the AI agent's requests are processed and
    routed to the appropriate FastAPI endpoint.
    """
    async with httpx.AsyncClient() as client:
        try:
            if name == "get_member_profile":
                member_id = arguments.get("member_id")
                if not member_id:
                    return [TextContent(
                        type="text",
                        text=json.dumps({"error": "member_id is required"})
                    )]
                
                response = await client.get(f"{API_BASE_URL}/member/{member_id}")
                response.raise_for_status()
                
                return [TextContent(
                    type="text",
                    text=json.dumps(response.json(), indent=2)
                )]
            
            elif name == "get_partner_config":
                partner_id = arguments.get("partner_id")
                if not partner_id:
                    return [TextContent(
                        type="text",
                        text=json.dumps({"error": "partner_id is required"})
                    )]
                
                response = await client.get(f"{API_BASE_URL}/partner/{partner_id}/config")
                response.raise_for_status()
                
                return [TextContent(
                    type="text",
                    text=json.dumps(response.json(), indent=2)
                )]
            
            elif name == "get_recommendations":
                member_id = arguments.get("member_id")
                partner_id = arguments.get("partner_id")
                
                if not member_id or not partner_id:
                    return [TextContent(
                        type="text",
                        text=json.dumps({
                            "error": "Both member_id and partner_id are required"
                        })
                    )]
                
                response = await client.post(
                    f"{API_BASE_URL}/recommendations",
                    json={
                        "member_id": member_id,
                        "partner_id": partner_id
                    }
                )
                response.raise_for_status()
                
                return [TextContent(
                    type="text",
                    text=json.dumps(response.json(), indent=2)
                )]
            
            else:
                return [TextContent(
                    type="text",
                    text=json.dumps({"error": f"Unknown tool: {name}"})
                )]
        
        except httpx.HTTPStatusError as e:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "error": f"HTTP {e.response.status_code}: {e.response.text}"
                })
            )]
        
        except Exception as e:
            return [TextContent(
                type="text",
                text=json.dumps({"error": str(e)})
            )]


async def main():
    """Run the MCP server"""
    from mcp.server.stdio import stdio_server
    
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())

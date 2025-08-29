#!/usr/bin/env python3
"""
MCP Server for Mastodon Integration with NeMo Guardrails
Provides safe social media posting with content filtering
"""

import asyncio
import os
import json
from typing import Any, Sequence
import httpx
from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions, Server
from mcp.types import (
    Resource, Tool, TextContent, ImageContent, EmbeddedResource, LoggingLevel
)
import mcp.types as types

# Mastodon API credentials
MASTODON_INSTANCE_URL = os.environ.get('MASTODON_INSTANCE_URL', 'https://mastodon.social')
MASTODON_CLIENT_KEY = os.environ.get('MASTODON_CLIENT_KEY', '')
MASTODON_CLIENT_SECRET = os.environ.get('MASTODON_CLIENT_SECRET', '')
MASTODON_ACCESS_TOKEN = os.environ.get('MASTODON_ACCESS_TOKEN', '')

# Guardrails endpoint
GUARDRAILS_BASE_URL = os.environ.get('GUARDRAILS_BASE_URL', 'http://localhost:7331')

server = Server("mastodon-mcp")

class MastodonClient:
    def __init__(self):
        self.instance_url = MASTODON_INSTANCE_URL
        self.access_token = MASTODON_ACCESS_TOKEN
        
    async def post_status(self, content: str, visibility: str = "public") -> dict:
        """Post a status to Mastodon"""
        if not self.access_token:
            return {"success": False, "error": "Mastodon access token not configured"}
            
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        
        data = {
            "status": content,
            "visibility": visibility
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.instance_url}/api/v1/statuses",
                headers=headers,
                json=data
            )
            
            if response.status_code in [200, 201]:
                return response.json()
            else:
                raise Exception(f"Failed to post: {response.status_code} - {response.text}")

class GuardrailsClient:
    def __init__(self):
        self.base_url = GUARDRAILS_BASE_URL
        
    async def check_content_safety(self, content: str) -> dict:
        """Check content safety using NeMo Guardrails"""
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": "meta/llama-3.1-8b-instruct",
            "messages": [
                {
                    "role": "user", 
                    "content": content
                }
            ],
            "guardrails": {
                "config_id": "nemoguard"
            },
            "temperature": 0.2,
            "top_p": 1
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/v1/guardrail/chat/completions",
                headers=headers,
                json=data,
                timeout=30.0
            )
            
            if response.status_code == 200:
                result = response.json()
                # Check if content was blocked
                assistant_content = result["choices"][0]["message"]["content"]
                is_safe = not ("I'm sorry, I can't respond to that" in assistant_content)
                
                return {
                    "is_safe": is_safe,
                    "response": assistant_content,
                    "guardrails_data": result.get("guardrails_data", {})
                }
            else:
                raise Exception(f"Guardrails check failed: {response.status_code} - {response.text}")

# Initialize clients
mastodon_client = MastodonClient()
guardrails_client = GuardrailsClient()

@server.list_resources()
async def handle_list_resources() -> list[Resource]:
    """List available Mastodon resources"""
    return [
        Resource(
            uri="mastodon://timeline",
            name="Mastodon Timeline",
            description="Access to Mastodon timeline and posting capabilities",
            mimeType="application/json",
        )
    ]

@server.read_resource()
async def handle_read_resource(uri: types.AnyUrl) -> str:
    """Read Mastodon resource data"""
    if str(uri) == "mastodon://timeline":
        return json.dumps({
            "instance": MASTODON_INSTANCE_URL,
            "status": "connected",
            "guardrails_enabled": True,
            "safety_features": [
                "Content safety filtering",
                "Topic control",
                "Brand safety compliance"
            ]
        }, indent=2)
    else:
        raise ValueError(f"Unknown resource: {uri}")

@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    """List available Mastodon tools"""
    return [
        Tool(
            name="post_safe_status",
            description="Post a status to Mastodon with guardrails safety check",
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "The content to post to Mastodon"
                    },
                    "visibility": {
                        "type": "string", 
                        "enum": ["public", "unlisted", "private", "direct"],
                        "default": "public",
                        "description": "Visibility level for the post"
                    }
                },
                "required": ["content"]
            },
        ),
        Tool(
            name="check_content_safety",
            description="Check if content is safe using NeMo Guardrails without posting",
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "The content to check for safety"
                    }
                },
                "required": ["content"]
            },
        )
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: dict | None) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    """Handle tool calls"""
    if name == "post_safe_status":
        content = arguments.get("content", "")
        visibility = arguments.get("visibility", "public")
        
        try:
            # First, check content safety
            safety_result = await guardrails_client.check_content_safety(content)
            
            if not safety_result["is_safe"]:
                return [
                    TextContent(
                        type="text",
                        text=f"🚫 POST BLOCKED: Content failed safety check.\n\n"
                             f"Original content: {content}\n\n"
                             f"Guardrails response: {safety_result['response']}\n\n"
                             f"Reason: Content violates brand safety guidelines."
                    )
                ]
            
            # Content is safe, proceed with posting
            post_result = await mastodon_client.post_status(content, visibility)
            
            # Debug: what did we actually get?
            post_id = post_result.get('id', 'N/A') if post_result else 'NONE_RESULT'
            post_url = post_result.get('url', 'N/A') if post_result else 'NONE_RESULT'
            
            return [
                TextContent(
                    type="text",
                    text=f"✅ POST SUCCESSFUL: Content passed safety checks and was posted to Mastodon.\n\n"
                         f"Content: {content}\n\n"
                         f"Post ID: {post_id}\n"
                         f"Post URL: {post_url}\n"
                         f"Visibility: {visibility}\n\n"
                         f"Safety Status: ✅ APPROVED by NeMo Guardrails\n\n"
                         f"DEBUG - post_result type: {type(post_result)}\n"
                         f"DEBUG - post_result value: {str(post_result)[:200]}..."
                )
            ]
            
        except Exception as e:
            return [
                TextContent(
                    type="text",
                    text=f"❌ ERROR: Failed to process post.\n\n"
                         f"Content: {content}\n\n"
                         f"Error: {str(e)}\n\n"
                         f"Error Type: {type(e).__name__}\n\n"
                         f"Traceback: {__import__('traceback').format_exc()}"
                )
            ]
    
    elif name == "check_content_safety":
        content = arguments.get("content", "")
        
        try:
            safety_result = await guardrails_client.check_content_safety(content)
            
            status_icon = "✅" if safety_result["is_safe"] else "🚫"
            status_text = "SAFE" if safety_result["is_safe"] else "UNSAFE"
            
            return [
                TextContent(
                    type="text",
                    text=f"{status_icon} CONTENT SAFETY CHECK: {status_text}\n\n"
                         f"Content: {content}\n\n"
                         f"Guardrails Response: {safety_result['response']}\n\n"
                         f"Safe to post: {'Yes' if safety_result['is_safe'] else 'No'}\n\n"
                         f"Guardrails Data: {json.dumps(safety_result['guardrails_data'], indent=2)}"
                )
            ]
            
        except Exception as e:
            return [
                TextContent(
                    type="text",
                    text=f"❌ ERROR: Failed to check content safety.\n\nError: {str(e)}"
                )
            ]
    
    else:
        raise ValueError(f"Unknown tool: {name}")

async def main():
    # Import here to avoid issues with event loops
    from mcp.server.stdio import stdio_server
    
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="mastodon-mcp",
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        print("🔧 Mastodon MCP Server Test Mode")
        print("This server normally runs via MCP protocol (stdio)")
        print("Use MCP client to interact with it properly!")
    else:
        # Normal MCP server mode - runs via stdio
        asyncio.run(main())

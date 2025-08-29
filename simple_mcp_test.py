#!/usr/bin/env python3
"""
Simple REAL MCP Test - Debug response format
"""

import asyncio
import json
import os

# Set environment variables
os.environ['MASTODON_INSTANCE_URL'] = 'https://mastodon.social'
os.environ['MASTODON_CLIENT_KEY'] = os.getenv('MASTODON_CLIENT_KEY', 'YOUR_MASTODON_CLIENT_KEY_HERE')
os.environ['MASTODON_CLIENT_SECRET'] = os.getenv('MASTODON_CLIENT_SECRET', 'YOUR_MASTODON_CLIENT_SECRET_HERE')
os.environ['MASTODON_ACCESS_TOKEN'] = os.getenv('MASTODON_ACCESS_TOKEN', 'YOUR_MASTODON_ACCESS_TOKEN_HERE')

try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
except ImportError:
    print("❌ MCP package not found")
    exit(1)

async def simple_mcp_test():
    """Simple test to debug MCP response format"""
    
    print("🔧 SIMPLE REAL MCP TEST")
    print("=" * 40)
    
    try:
        server_params = StdioServerParameters(
            command="python3",
            args=["mastodon_mcp_server.py"]
        )
        
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                
                print("✅ MCP session initialized")
                
                # Test safety check
                print("\n🛡️ Testing content safety check...")
                safety_result = await session.call_tool(
                    "check_content_safety",
                    {"content": "Hello world test"}
                )
                
                print(f"📊 Raw MCP response type: {type(safety_result)}")
                print(f"📊 Response hasattr isError: {hasattr(safety_result, 'isError')}")
                
                if hasattr(safety_result, 'content') and safety_result.content:
                    print(f"📊 Content count: {len(safety_result.content)}")
                    for i, content in enumerate(safety_result.content):
                        print(f"📊 Content {i} type: {type(content)}")
                        print(f"📊 Content {i} hasattr text: {hasattr(content, 'text')}")
                        if hasattr(content, 'text'):
                            print(f"📊 Content {i} text: '{content.text}'")
                            print(f"📊 Content {i} text type: {type(content.text)}")
                        else:
                            print(f"📊 Content {i} raw: {content}")
                
                print(f"📊 Full response: {safety_result}")
                
    except Exception as e:
        print(f"❌ Test error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(simple_mcp_test())


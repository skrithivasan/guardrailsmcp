#!/usr/bin/env python3
"""
REAL MCP Client Demo: Direct connection to actual MCP server
Shows true MCP protocol communication
"""

import asyncio
import json
import os
import time
from typing import Dict, Any

# Set environment variables
os.environ['MASTODON_INSTANCE_URL'] = 'https://mastodon.social'
os.environ['MASTODON_CLIENT_KEY'] = os.getenv('MASTODON_CLIENT_KEY', 'YOUR_MASTODON_CLIENT_KEY_HERE')
os.environ['MASTODON_CLIENT_SECRET'] = os.getenv('MASTODON_CLIENT_SECRET', 'YOUR_MASTODON_CLIENT_SECRET_HERE')
os.environ['MASTODON_ACCESS_TOKEN'] = os.getenv('MASTODON_ACCESS_TOKEN', 'YOUR_MASTODON_ACCESS_TOKEN_HERE')

try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
except ImportError:
    print("❌ MCP package not found. Please install: pip install mcp")
    exit(1)

async def demo_real_mcp_connection():
    """Demonstrate real MCP protocol connection to actual MCP server"""
    
    print("🚀 REAL MCP CLIENT DEMONSTRATION")
    print("=" * 50)
    print("Connecting to actual MCP server via MCP protocol...")
    print()
    
    try:
        # Connect to the actual running MCP server
        server_params = StdioServerParameters(
            command="python3",
            args=["mastodon_mcp_server.py"]
        )
        
        print("🔗 Establishing REAL MCP connection...")
        
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                print("✅ REAL MCP session established!")
                
                # Initialize the session
                init_result = await session.initialize()
                print(f"📡 MCP Session initialized: {init_result}")
                
                # List available tools from REAL MCP server
                print("\n🔧 Listing available MCP tools...")
                tools_response = await session.list_tools()
                
                print(f"📋 Available REAL MCP Tools:")
                for tool in tools_response.tools:
                    print(f"   • {tool.name}: {tool.description}")
                
                # Demonstrate REAL MCP tool call
                print(f"\n🛡️ REAL MCP Tool Call 1: check_content_safety")
                safety_result = await session.call_tool(
                    "check_content_safety",
                    {"content": "Hello world! This is a test from REAL MCP."}
                )
                
                print(f"✅ REAL MCP Safety Check Result:")
                if safety_result.content:
                    for content in safety_result.content:
                        if hasattr(content, 'text'):
                            safety_data = json.loads(content.text)
                            print(f"   Safety Status: {'✅ SAFE' if safety_data.get('is_safe') else '❌ UNSAFE'}")
                            print(f"   Confidence: {safety_data.get('confidence', 0):.2%}")
                
                # Second REAL MCP tool call
                print(f"\n📱 REAL MCP Tool Call 2: post_safe_status")
                post_result = await session.call_tool(
                    "post_safe_status",
                    {
                        "content": "🚀 Posted via REAL MCP protocol! Testing actual MCP tool calling. #RealMCP #Testing",
                        "visibility": "public"
                    }
                )
                
                print(f"🎉 REAL MCP Post Result:")
                if post_result.content:
                    for content in post_result.content:
                        if hasattr(content, 'text'):
                            post_data = json.loads(content.text)
                            if post_data.get('success'):
                                print(f"   ✅ Successfully posted via REAL MCP!")
                                print(f"   Post ID: {post_data.get('post_id')}")
                                print(f"   URL: {post_data.get('url')}")
                            else:
                                print(f"   ❌ Post failed: {post_data.get('error')}")
                
                print(f"\n🎯 REAL MCP DEMONSTRATION COMPLETE!")
                print(f"   • Used actual MCP wire protocol")
                print(f"   • Connected to real MCP server process")
                print(f"   • Made genuine MCP tool calls")
                print(f"   • Received structured MCP responses")
                
    except Exception as e:
        print(f"❌ REAL MCP Connection Error: {e}")
        import traceback
        traceback.print_exc()

async def demo_mcp_workflow():
    """Demonstrate full REAL MCP workflow"""
    
    print("\n" + "="*60)
    print("🤖 REAL MCP AI WORKFLOW DEMONSTRATION")
    print("="*60)
    
    # Define workflow tasks
    tasks = [
        "Announce our new REAL MCP integration",
        "Share exciting news about protocol improvements"
    ]
    
    for i, task in enumerate(tasks, 1):
        print(f"\n📋 REAL MCP Workflow {i}: {task}")
        print("-" * 50)
        
        try:
            # Connect for each workflow to ensure clean state
            server_params = StdioServerParameters(
                command="python3", 
                args=["mastodon_mcp_server.py"]
            )
            
            async with stdio_client(server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    
                    # AI generates content
                    content = f"🚀 Exciting update: {task}! We're thrilled to demonstrate REAL MCP protocol in action. #RealMCP #Innovation"
                    
                    print(f"✍️  Generated content: '{content}'")
                    
                    # REAL MCP safety check
                    print(f"🛡️  REAL MCP safety validation...")
                    safety_result = await session.call_tool(
                        "check_content_safety",
                        {"content": content}
                    )
                    
                    is_safe = False
                    if safety_result.content:
                        for content_item in safety_result.content:
                            if hasattr(content_item, 'text'):
                                safety_data = json.loads(content_item.text)
                                is_safe = safety_data.get('is_safe', False)
                    
                    if is_safe:
                        print(f"   ✅ Content approved by REAL MCP guardrails")
                        
                        # REAL MCP posting
                        print(f"📱 Publishing via REAL MCP...")
                        post_result = await session.call_tool(
                            "post_safe_status",
                            {"content": content, "visibility": "public"}
                        )
                        
                        if post_result.content:
                            for content_item in post_result.content:
                                if hasattr(content_item, 'text'):
                                    post_data = json.loads(content_item.text)
                                    if post_data.get('success'):
                                        print(f"   🎉 REAL MCP workflow successful!")
                                        print(f"   📝 Post: {post_data.get('url')}")
                                    else:
                                        print(f"   ❌ Publishing failed: {post_data.get('error')}")
                    else:
                        print(f"   🚫 Content blocked by REAL MCP guardrails")
                        
        except Exception as e:
            print(f"❌ REAL MCP Workflow Error: {e}")
        
        # Delay between workflows
        await asyncio.sleep(2)

async def main():
    """Main demo"""
    await demo_real_mcp_connection()
    await demo_mcp_workflow()

if __name__ == "__main__":
    asyncio.run(main())


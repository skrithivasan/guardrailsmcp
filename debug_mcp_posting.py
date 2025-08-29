#!/usr/bin/env python3
"""
Debug REAL MCP posting issue
"""

import asyncio
import json
import os
import re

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

async def debug_mcp_posting():
    """Debug why MCP says success but posts don't appear"""
    
    print("🔍 DEBUG: REAL MCP Posting Issue")
    print("=" * 50)
    print("Testing what happens when MCP server tries to post...")
    print()
    
    test_content = "🔍 DEBUG: Testing REAL MCP posting mechanism"
    
    try:
        server_params = StdioServerParameters(
            command="python3",
            args=["mastodon_mcp_server.py"]
        )
        
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                print("🔗 REAL MCP session established")
                
                # First test safety check
                print(f"\n🛡️ Testing safety check for: '{test_content}'")
                safety_result = await session.call_tool(
                    "check_content_safety",
                    {"content": test_content}
                )
                
                safety_text = safety_result.content[0].text
                print(f"Safety result: {safety_text[:200]}...")
                
                # Now test posting and examine the full response
                print(f"\n📱 Testing posting with full response examination...")
                post_result = await session.call_tool(
                    "post_safe_status",
                    {"content": test_content, "visibility": "public"}
                )
                
                print(f"\n📊 FULL MCP POST RESPONSE:")
                print(f"Type: {type(post_result)}")
                print(f"Has content: {hasattr(post_result, 'content')}")
                
                if hasattr(post_result, 'content') and post_result.content:
                    full_response = post_result.content[0].text
                    print(f"Full response text:")
                    print("-" * 40)
                    print(full_response)
                    print("-" * 40)
                    
                    # Look for specific patterns
                    if "✅ POST SUCCESSFUL" in full_response:
                        print(f"✅ MCP says POST SUCCESSFUL")
                        
                        # Extract post details
                        url_match = re.search(r'Post URL: (https?://[^\s]+)', full_response)
                        id_match = re.search(r'Post ID: (\d+)', full_response)
                        
                        if url_match:
                            post_url = url_match.group(1)
                            print(f"📝 Extracted URL: {post_url}")
                            
                            # Test if URL works
                            import httpx
                            async with httpx.AsyncClient() as client:
                                try:
                                    check_response = await client.get(post_url)
                                    print(f"🔗 URL check: {check_response.status_code}")
                                    if check_response.status_code == 200:
                                        print(f"✅ Post URL is accessible!")
                                    else:
                                        print(f"❌ Post URL returns {check_response.status_code}")
                                except Exception as e:
                                    print(f"❌ Error checking URL: {e}")
                        else:
                            print(f"❌ No Post URL found in response")
                            
                        if id_match:
                            post_id = id_match.group(1)
                            print(f"📝 Extracted ID: {post_id}")
                        else:
                            print(f"❌ No Post ID found in response")
                            
                    elif "🚫 POST BLOCKED" in full_response:
                        print(f"🚫 MCP says POST BLOCKED")
                        reason_match = re.search(r'Reason: (.+?)(?:\n|$)', full_response)
                        if reason_match:
                            print(f"Reason: {reason_match.group(1)}")
                    elif "❌ ERROR" in full_response:
                        print(f"❌ MCP reports ERROR")
                        print(f"Error details in response above")
                    else:
                        print(f"🤔 Unexpected response format")
                
    except Exception as e:
        print(f"❌ Debug error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(debug_mcp_posting())


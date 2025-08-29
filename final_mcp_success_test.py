#!/usr/bin/env python3
"""
FINAL MCP SUCCESS TEST - Now with working Mastodon posting!
"""

import asyncio
import json
import os
import re
import time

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

def parse_mcp_response(mcp_result):
    """Parse MCP response for post details"""
    if not mcp_result.content:
        return {"success": False, "error": "No content"}
    
    text_content = mcp_result.content[0].text
    
    # Check for success
    success = "✅ POST SUCCESSFUL" in text_content
    
    if success:
        # Extract post details
        url_match = re.search(r'Post URL: (https?://[^\s]+)', text_content)
        id_match = re.search(r'Post ID: (\d+)', text_content)
        
        return {
            "success": True,
            "post_id": id_match.group(1) if id_match else None,
            "url": url_match.group(1) if url_match else None,
            "full_text": text_content
        }
    else:
        return {
            "success": False,
            "error": text_content,
            "full_text": text_content
        }

async def final_real_mcp_test():
    """Final test of REAL MCP with working Mastodon integration"""
    
    print("🎉 FINAL REAL MCP SUCCESS TEST")
    print("=" * 60)
    print("Testing REAL MCP with FIXED Mastodon posting!")
    print()
    
    test_content = "🎉 REAL MCP SUCCESS! This post was created through actual Model Context Protocol with working guardrails and Mastodon integration! #RealMCP #Success"
    
    try:
        # Small delay to ensure server is ready
        await asyncio.sleep(2)
        
        server_params = StdioServerParameters(
            command="python3",
            args=["mastodon_mcp_server.py"]
        )
        
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                print("🔗 REAL MCP session established")
                
                # Step 1: Safety check through REAL MCP
                print(f"\n🛡️ REAL MCP Safety Check...")
                print(f"Content: '{test_content}'")
                
                start_time = time.time()
                safety_result = await session.call_tool(
                    "check_content_safety",
                    {"content": test_content}
                )
                safety_time = time.time() - start_time
                
                safety_text = safety_result.content[0].text
                is_safe = "✅" in safety_text and "SAFE" in safety_text
                
                print(f"   🔧 Protocol: REAL MCP ({safety_time:.2f}s)")
                print(f"   📊 Status: {'✅ SAFE' if is_safe else '❌ UNSAFE'}")
                
                if is_safe:
                    # Step 2: Post through REAL MCP (with fixed Mastodon integration)
                    print(f"\n📱 REAL MCP Posting...")
                    
                    start_time = time.time()
                    post_result = await session.call_tool(
                        "post_safe_status",
                        {"content": test_content, "visibility": "public"}
                    )
                    post_time = time.time() - start_time
                    
                    print(f"   🔧 Protocol: REAL MCP ({post_time:.2f}s)")
                    
                    # Parse the result
                    parsed_result = parse_mcp_response(post_result)
                    
                    if parsed_result["success"]:
                        post_id = parsed_result.get("post_id")
                        post_url = parsed_result.get("url")
                        
                        print(f"   🎉 SUCCESS: Post created through REAL MCP!")
                        print(f"   📝 Post ID: {post_id}")
                        print(f"   🔗 Post URL: {post_url}")
                        
                        print(f"\n✅ COMPLETE REAL MCP WORKFLOW SUCCESS!")
                        print(f"   • Protocol: Model Context Protocol (REAL)")
                        print(f"   • Safety: ✅ Validated by NeMo Guardrails")
                        print(f"   • Posting: ✅ Successfully posted to Mastodon")
                        print(f"   • Transparency: Full tool calling audit trail")
                        print(f"   • Performance: {safety_time + post_time:.2f}s total")
                        
                        if post_url:
                            print(f"\n🎯 VIEW YOUR REAL MCP POST:")
                            print(f"   {post_url}")
                        
                        return True
                    else:
                        print(f"   ❌ Post failed: {parsed_result.get('error', 'Unknown error')}")
                        print(f"\n📊 Full MCP response:")
                        print(parsed_result.get('full_text', 'No response text')[:300])
                else:
                    print(f"   🚫 Content blocked by REAL MCP guardrails")
                
    except Exception as e:
        print(f"❌ REAL MCP Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return False

if __name__ == "__main__":
    asyncio.run(final_real_mcp_test())


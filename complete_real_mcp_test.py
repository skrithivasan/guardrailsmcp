#!/usr/bin/env python3
"""
Complete REAL MCP Test - Environment variables and full workflow
"""

import asyncio
import json
import os
import re
import time
import subprocess
import signal
import sys

# FIRST: Set environment variables in this process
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

async def test_complete_real_mcp():
    """Complete test with proper environment variable handling"""
    
    print("🎉 COMPLETE REAL MCP TEST")
    print("=" * 60)
    print("Testing REAL MCP with proper environment setup")
    print()
    
    # Verify environment variables are set
    print("🔧 Environment Variables Check:")
    for key in ['MASTODON_INSTANCE_URL', 'MASTODON_ACCESS_TOKEN', 'MASTODON_CLIENT_KEY', 'MASTODON_CLIENT_SECRET']:
        value = os.environ.get(key, 'NOT_SET')
        display_value = f"{value[:10]}...{value[-10:]}" if len(value) > 20 else value
        print(f"   {key}: {display_value}")
    print()
    
    test_content = "🎉 FINAL REAL MCP TEST! This demonstrates actual Model Context Protocol with working environment variables and Mastodon posting! #RealMCP #FinalSuccess"
    
    try:
        # Create MCP server parameters that will inherit our environment
        server_params = StdioServerParameters(
            command="python3",
            args=["mastodon_mcp_server.py"],
            env=dict(os.environ)  # Pass our environment to the MCP server
        )
        
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                print("🔗 REAL MCP session established (with environment)")
                
                # Step 1: Safety check
                print(f"\n🛡️ REAL MCP Safety Check...")
                print(f"Content: '{test_content[:80]}...'")
                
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
                    # Step 2: Post with environment variables
                    print(f"\n📱 REAL MCP Posting (with environment)...")
                    
                    start_time = time.time()
                    post_result = await session.call_tool(
                        "post_safe_status",
                        {"content": test_content, "visibility": "public"}
                    )
                    post_time = time.time() - start_time
                    
                    print(f"   🔧 Protocol: REAL MCP ({post_time:.2f}s)")
                    
                    # Show full response for debugging
                    if post_result.content:
                        full_response = post_result.content[0].text
                        print(f"\n📊 FULL MCP RESPONSE:")
                        print("-" * 50)
                        print(full_response)
                        print("-" * 50)
                        
                        # Parse the result
                        parsed_result = parse_mcp_response(post_result)
                        
                        if parsed_result["success"]:
                            post_id = parsed_result.get("post_id")
                            post_url = parsed_result.get("url")
                            
                            if post_id and post_url and post_id != "N/A":
                                print(f"\n🎉 ULTIMATE SUCCESS!")
                                print(f"   ✅ REAL MCP Protocol: Working")
                                print(f"   ✅ Environment Variables: Configured")
                                print(f"   ✅ Safety Validation: Passed")
                                print(f"   ✅ Mastodon Posting: SUCCESS")
                                print(f"   📝 Post ID: {post_id}")
                                print(f"   🔗 Post URL: {post_url}")
                                print(f"   ⏱️ Total Time: {safety_time + post_time:.2f}s")
                                
                                print(f"\n🎯 YOUR REAL MCP POST IS LIVE:")
                                print(f"   {post_url}")
                                
                                return True
                            else:
                                print(f"\n⚠️ POST CREATED BUT IDs MISSING")
                                print(f"   Post ID: {post_id}")
                                print(f"   Post URL: {post_url}")
                        else:
                            print(f"\n❌ POST FAILED")
                            print(f"   Error: {parsed_result.get('error', 'Unknown')}")
                else:
                    print(f"   🚫 Content blocked by REAL MCP guardrails")
                
    except Exception as e:
        print(f"❌ REAL MCP Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return False

if __name__ == "__main__":
    success = asyncio.run(test_complete_real_mcp())
    if success:
        print(f"\n🏆 REAL MCP IMPLEMENTATION COMPLETE!")
        print(f"You now have a working REAL Model Context Protocol server!")
    else:
        print(f"\n🔧 Still debugging REAL MCP setup...")


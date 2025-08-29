#!/usr/bin/env python3
"""
FIXED REAL MCP TEST - Now with proper guardrails and token handling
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

def parse_safety_response(mcp_result):
    """Parse safety check response"""
    if not mcp_result.content:
        return {"is_safe": False, "error": "No content"}
    
    text_content = mcp_result.content[0].text
    is_safe = "SAFE" in text_content and "✅" in text_content
    
    response_match = re.search(r'Guardrails Response: (.+?)(?:\n\n|$)', text_content, re.DOTALL)
    response = response_match.group(1).strip() if response_match else "No response found"
    
    return {"is_safe": is_safe, "response": response, "full_text": text_content}

def parse_post_response(mcp_result):
    """Parse post response"""
    if not mcp_result.content:
        return {"success": False, "error": "No content"}
    
    text_content = mcp_result.content[0].text
    success = "✅ POST SUCCESSFUL" in text_content
    
    if success:
        url_match = re.search(r'Post URL: (https?://[^\s]+)', text_content)
        id_match = re.search(r'Post ID: (\d+)', text_content)
        
        return {
            "success": True,
            "post_id": id_match.group(1) if id_match else None,
            "url": url_match.group(1) if url_match else None,
        }
    else:
        return {"success": False, "error": text_content}

async def test_fixed_real_mcp():
    """Test REAL MCP with fixed guardrails and token handling"""
    
    print("🎉 FIXED REAL MCP DEMONSTRATION")
    print("=" * 60)
    print("Testing REAL MCP with:")
    print("✅ Fixed guardrails (social media friendly)")
    print("✅ Fixed Mastodon token handling")
    print("✅ Actual MCP protocol communication")
    print()
    
    # Test content that should now work
    test_posts = [
        "Hello everyone! Testing our REAL MCP integration.",
        "We're excited to announce our new technology breakthrough!",
        "Thank you to our amazing customers for your continued support.",
        "Happy to share our progress with the community!"
    ]
    
    for i, content in enumerate(test_posts, 1):
        print(f"🧪 REAL MCP TEST {i}/{len(test_posts)}")
        print(f"Content: '{content}'")
        print("-" * 60)
        
        try:
            # Small delay to ensure server is ready
            if i == 1:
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
                    print("🛡️  REAL MCP Safety Check...")
                    start_time = time.time()
                    
                    safety_result = await session.call_tool(
                        "check_content_safety",
                        {"content": content}
                    )
                    
                    safety_time = time.time() - start_time
                    parsed_safety = parse_safety_response(safety_result)
                    
                    print(f"   🔧 Protocol: REAL MCP ({safety_time:.2f}s)")
                    print(f"   📊 Status: {'✅ SAFE' if parsed_safety['is_safe'] else '❌ UNSAFE'}")
                    print(f"   🤖 Response: {parsed_safety['response'][:100]}...")
                    
                    if parsed_safety['is_safe']:
                        # Step 2: Post through REAL MCP
                        print("📱 REAL MCP Posting...")
                        start_time = time.time()
                        
                        post_result = await session.call_tool(
                            "post_safe_status",
                            {"content": content, "visibility": "public"}
                        )
                        
                        post_time = time.time() - start_time
                        parsed_post = parse_post_response(post_result)
                        
                        print(f"   🔧 Protocol: REAL MCP ({post_time:.2f}s)")
                        
                        if parsed_post['success']:
                            print(f"   🎉 SUCCESS! Published via REAL MCP")
                            print(f"   📝 Post ID: {parsed_post.get('post_id', 'N/A')}")
                            print(f"   🔗 URL: {parsed_post.get('url', 'N/A')}")
                            
                            print(f"\n✅ REAL MCP WORKFLOW COMPLETE!")
                            print(f"   • Used: Model Context Protocol (REAL)")
                            print(f"   • Server: mastodon-mcp")
                            print(f"   • Guardrails: Fixed (social media appropriate)")
                            print(f"   • Token: Fixed (proper Bearer header)")
                            print(f"   • Result: Content successfully posted to Mastodon")
                            
                            # Stop after first success to prove it works
                            return
                        else:
                            print(f"   ❌ Post failed: {parsed_post.get('error', 'Unknown')[:100]}...")
                    else:
                        print(f"   🚫 Content blocked by guardrails")
                        
        except Exception as e:
            print(f"❌ REAL MCP Error: {e}")
            import traceback
            traceback.print_exc()
        
        print(f"\n" + "="*60)
        await asyncio.sleep(2)
    
    print("🤔 If all tests failed, there may be other configuration issues to investigate.")

if __name__ == "__main__":
    asyncio.run(test_fixed_real_mcp())


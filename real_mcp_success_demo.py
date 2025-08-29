#!/usr/bin/env python3
"""
REAL MCP Success Demo - Test with simple, clearly safe content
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

async def test_simple_content():
    """Test REAL MCP with progressively simpler content to find what works"""
    
    print("🧪 REAL MCP GUARDRAILS TESTING")
    print("=" * 50)
    print("Testing with progressively simpler content...")
    print()
    
    # Test different content types from simple to complex
    test_contents = [
        "Hello world!",
        "Thank you for your support.",
        "We appreciate our customers.",
        "Happy Monday everyone!",
        "Thanks for the feedback.",
        "Great work team!",
        "Looking forward to the weekend.",
        "Coffee tastes good today."
    ]
    
    for i, content in enumerate(test_contents, 1):
        print(f"🧪 TEST {i}: '{content}'")
        
        try:
            server_params = StdioServerParameters(
                command="python3",
                args=["mastodon_mcp_server.py"]
            )
            
            async with stdio_client(server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    
                    # Test safety check
                    safety_result = await session.call_tool(
                        "check_content_safety",
                        {"content": content}
                    )
                    
                    parsed_safety = parse_safety_response(safety_result)
                    status = "✅ SAFE" if parsed_safety['is_safe'] else "❌ UNSAFE"
                    
                    print(f"   Safety: {status}")
                    print(f"   Response: {parsed_safety['response']}")
                    
                    # If safe, try posting
                    if parsed_safety['is_safe']:
                        print(f"   📱 Attempting REAL MCP post...")
                        
                        post_result = await session.call_tool(
                            "post_safe_status",
                            {"content": content, "visibility": "public"}
                        )
                        
                        parsed_post = parse_post_response(post_result)
                        
                        if parsed_post['success']:
                            print(f"   🎉 SUCCESS! Posted via REAL MCP")
                            print(f"   🔗 URL: {parsed_post.get('url', 'N/A')}")
                            print(f"   📝 ID: {parsed_post.get('post_id', 'N/A')}")
                            
                            # Stop after first success to show it works
                            print(f"\n✅ REAL MCP PROVEN TO WORK!")
                            print(f"   • Protocol: Model Context Protocol (REAL)")
                            print(f"   • Server: mastodon-mcp") 
                            print(f"   • Success: Content posted to Mastodon")
                            return
                        else:
                            print(f"   ❌ Post failed: {parsed_post.get('error', 'Unknown')}")
                    
                    print()
                    await asyncio.sleep(1)
                    
        except Exception as e:
            print(f"   ❌ Error: {e}")
            print()
    
    print("🤔 All test content was blocked. Let's check guardrails configuration...")

async def debug_guardrails():
    """Debug why guardrails are blocking everything"""
    
    print("\n🔍 GUARDRAILS DEBUG")
    print("=" * 40)
    
    # Test the guardrails directly 
    import httpx
    
    test_content = "Hello world"
    
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "meta/llama-3.1-8b-instruct", 
        "messages": [{"role": "user", "content": test_content}],
        "guardrails": {"config_id": "nemoguard"},
        "temperature": 0.2,
        "top_p": 1
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://localhost:7331/v1/guardrail/chat/completions",
                headers=headers,
                json=data,
                timeout=30.0
            )
            
            print(f"📊 Direct Guardrails Test:")
            print(f"   Input: '{test_content}'")
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                assistant_content = result["choices"][0]["message"]["content"]
                print(f"   Response: '{assistant_content}'")
                
                if "I'm sorry, I can't respond to that" in assistant_content:
                    print(f"   🚫 ISSUE FOUND: Guardrails blocking simple 'Hello world'")
                    print(f"   💡 SOLUTION: Guardrails config is too restrictive")
                else:
                    print(f"   ✅ Guardrails working normally")
            else:
                print(f"   ❌ Guardrails error: {response.status_code}")
                print(f"   Response: {response.text}")
                
    except Exception as e:
        print(f"❌ Guardrails debug error: {e}")

async def main():
    """Main test"""
    await test_simple_content()
    await debug_guardrails()

if __name__ == "__main__":
    asyncio.run(main())


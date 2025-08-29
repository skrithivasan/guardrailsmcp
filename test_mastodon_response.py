#!/usr/bin/env python3
"""
Test what the actual Mastodon response looks like
"""

import asyncio
import httpx
import json
import os

os.environ['MASTODON_INSTANCE_URL'] = 'https://mastodon.social'
os.environ['MASTODON_ACCESS_TOKEN'] = os.getenv('MASTODON_ACCESS_TOKEN', 'YOUR_MASTODON_ACCESS_TOKEN_HERE')

async def test_mastodon_response_format():
    """Test the exact format of Mastodon API response"""
    
    print("🔍 MASTODON RESPONSE FORMAT TEST")
    print("=" * 50)
    
    headers = {
        "Authorization": f"Bearer {os.environ['MASTODON_ACCESS_TOKEN']}",
        "Content-Type": "application/json"
    }
    
    data = {
        "status": "🔍 Testing Mastodon response format for MCP debugging",
        "visibility": "public"
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{os.environ['MASTODON_INSTANCE_URL']}/api/v1/statuses",
                headers=headers,
                json=data
            )
            
            print(f"📊 Response Details:")
            print(f"   Status Code: {response.status_code}")
            print(f"   Headers: {dict(response.headers)}")
            
            if response.status_code in [200, 201]:
                response_data = response.json()
                
                print(f"\n📝 Response JSON Keys:")
                for key in response_data.keys():
                    print(f"   • {key}: {type(response_data[key])}")
                
                print(f"\n🔍 Key Fields:")
                print(f"   ID: {response_data.get('id')} (type: {type(response_data.get('id'))})")
                print(f"   URL: {response_data.get('url')} (type: {type(response_data.get('url'))})")
                print(f"   URI: {response_data.get('uri')} (type: {type(response_data.get('uri'))})")
                print(f"   Created: {response_data.get('created_at')}")
                
                print(f"\n📋 Full Response (formatted):")
                print(json.dumps(response_data, indent=2)[:800])
                print("..." if len(json.dumps(response_data)) > 800 else "")
                
                # Test what our MCP server code would extract
                post_id = response_data.get("id", "N/A")
                post_url = response_data.get("url", "N/A") 
                
                print(f"\n🎯 What MCP server would extract:")
                print(f"   post_result.get('id'): {post_id}")
                print(f"   post_result.get('url'): {post_url}")
                
                if post_id != "N/A" and post_url != "N/A":
                    print(f"✅ Response parsing should work!")
                else:
                    print(f"❌ Response parsing would fail!")
                    
            else:
                print(f"❌ Request failed: {response.status_code}")
                print(f"   Error: {response.text}")
                
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_mastodon_response_format())


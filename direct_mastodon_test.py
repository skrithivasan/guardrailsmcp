#!/usr/bin/env python3
"""
Direct Mastodon API test - bypass MCP to isolate the issue
"""

import asyncio
import httpx
import os

# Set environment variables
os.environ['MASTODON_INSTANCE_URL'] = 'https://mastodon.social'
os.environ['MASTODON_ACCESS_TOKEN'] = os.getenv('MASTODON_ACCESS_TOKEN', 'YOUR_MASTODON_ACCESS_TOKEN_HERE')

async def test_direct_mastodon():
    """Test direct Mastodon API calls to isolate the posting issue"""
    
    print("🔍 DIRECT MASTODON API TEST")
    print("=" * 40)
    print("Testing Mastodon API directly (no MCP)")
    print()
    
    instance_url = os.environ['MASTODON_INSTANCE_URL']
    access_token = os.environ['MASTODON_ACCESS_TOKEN']
    
    print(f"Instance: {instance_url}")
    print(f"Token: {access_token[:10]}...{access_token[-10:]}")
    print()
    
    # Test 1: Verify credentials
    print("🔐 Test 1: Verify credentials...")
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{instance_url}/api/v1/accounts/verify_credentials",
                headers=headers
            )
            
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                account_data = response.json()
                print(f"✅ Credentials valid! Account: @{account_data['username']}")
                print(f"   Posts count: {account_data['statuses_count']}")
            else:
                print(f"❌ Credentials failed: {response.text}")
                return
            
    except Exception as e:
        print(f"❌ Credentials error: {e}")
        return
    
    # Test 2: Post status
    print(f"\n📱 Test 2: Post status...")
    test_content = "🔍 Direct API test - does this show up on Mastodon? #DirectAPITest"
    
    data = {
        "status": test_content,
        "visibility": "public"
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{instance_url}/api/v1/statuses",
                headers=headers,
                json=data
            )
            
            print(f"Status: {response.status_code}")
            print(f"Response text (first 200 chars): {response.text[:200]}...")
            
            if response.status_code == 200:
                post_data = response.json()
                print(f"✅ POST SUCCESSFUL!")
                print(f"   Post ID: {post_data.get('id')}")
                print(f"   Post URL: {post_data.get('url')}")
                print(f"   Content: {post_data.get('content')}")
                print(f"   Created: {post_data.get('created_at')}")
                
                print(f"\n🎉 SUCCESS! You should see this post at:")
                print(f"   {post_data.get('url')}")
                
            elif response.status_code == 201:
                post_data = response.json()
                print(f"✅ POST CREATED!")
                print(f"   Post ID: {post_data.get('id')}")
                print(f"   Post URL: {post_data.get('url')}")
                
            else:
                print(f"❌ POST FAILED!")
                print(f"   Status: {response.status_code}")
                print(f"   Error: {response.text}")
                
    except Exception as e:
        print(f"❌ Post error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_direct_mastodon())


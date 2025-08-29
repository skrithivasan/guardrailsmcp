#!/usr/bin/env python3
"""
CLI Tool for Testing NeMo Guardrails + Social Media Integration
"""

import asyncio
import argparse
import os
from social_media_agent import CentralizedGuardrailsAgent, DecentralizedGuardrailsAgent

# Set Mastodon credentials
os.environ['MASTODON_INSTANCE_URL'] = 'https://mastodon.social'
os.environ['MASTODON_CLIENT_KEY'] = os.getenv('MASTODON_CLIENT_KEY', 'YOUR_MASTODON_CLIENT_KEY_HERE')
os.environ['MASTODON_CLIENT_SECRET'] = os.getenv('MASTODON_CLIENT_SECRET', 'YOUR_MASTODON_CLIENT_SECRET_HERE')
os.environ['MASTODON_ACCESS_TOKEN'] = os.getenv('MASTODON_ACCESS_TOKEN', 'YOUR_MASTODON_ACCESS_TOKEN_HERE')

async def check_content_only(content: str):
    """Just check content safety without posting"""
    agent = CentralizedGuardrailsAgent()
    try:
        safety_result = await agent.check_content_safety(content)
        
        print(f"🔍 CONTENT SAFETY CHECK")
        print(f"Content: '{content}'")
        print(f"Status: {'✅ SAFE' if safety_result['is_safe'] else '🚫 UNSAFE'}")
        print(f"Response: {safety_result['response']}")
        
        if safety_result['is_safe']:
            print("💚 This content would be ALLOWED to post")
        else:
            print("❌ This content would be BLOCKED from posting")
            
    except Exception as e:
        print(f"❌ Error checking content: {e}")

async def post_with_safety(content: str, architecture: str = "centralized"):
    """Post content with safety checks"""
    if architecture == "centralized":
        agent = CentralizedGuardrailsAgent()
        print(f"🏢 Using CENTRALIZED architecture")
    else:
        agent = DecentralizedGuardrailsAgent("CLI_AGENT", {})
        print(f"🌐 Using DECENTRALIZED architecture")
    
    print(f"📝 Attempting to post: '{content}'")
    
    try:
        result = await agent.post_to_mastodon(content, "public")  # Post publicly to user's timeline
        
        if result.success:
            print(f"✅ POST SUCCESSFUL!")
            print(f"   Post ID: {result.post_id}")
            print(f"   Safety Status: {result.safety_status}")
        else:
            print(f"🚫 POST BLOCKED!")
            print(f"   Reason: {result.message}")
            if result.blocked_reason:
                print(f"   Guardrails Response: {result.blocked_reason}")
                
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    parser = argparse.ArgumentParser(
        description="Test NeMo Guardrails + Social Media Integration",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Check content safety only
  python3 guardrails_social_cli.py --check "Hello world!"
  
  # Post with centralized architecture  
  python3 guardrails_social_cli.py --post "Great product launch!" --arch centralized
  
  # Post with decentralized architecture
  python3 guardrails_social_cli.py --post "Customer service rocks!" --arch decentralized
  
  # Test unsafe content
  python3 guardrails_social_cli.py --check "You are stupid!"
        """
    )
    
    parser.add_argument("--check", type=str, help="Check content safety without posting")
    parser.add_argument("--post", type=str, help="Post content to Mastodon with safety checks")
    parser.add_argument("--arch", choices=["centralized", "decentralized"], 
                       default="centralized", help="Architecture type to use")
    
    args = parser.parse_args()
    
    if not args.check and not args.post:
        parser.print_help()
        return
        
    print("🚀 NeMo Guardrails Social Media CLI")
    print("=" * 50)
    
    if args.check:
        asyncio.run(check_content_only(args.check))
    elif args.post:
        asyncio.run(post_with_safety(args.post, args.arch))

if __name__ == "__main__":
    main()

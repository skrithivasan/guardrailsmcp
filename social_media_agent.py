#!/usr/bin/env python3
"""
Social Media Agent with NeMo Guardrails Integration
Demonstrates centralized vs decentralized guardrails architectures
"""

import os
import asyncio
import json
from typing import Dict, List, Optional
import httpx
from dataclasses import dataclass

# Set Mastodon environment variables
os.environ['MASTODON_INSTANCE_URL'] = 'https://mastodon.social'
os.environ['MASTODON_CLIENT_KEY'] = os.getenv('MASTODON_CLIENT_KEY', 'YOUR_MASTODON_CLIENT_KEY_HERE')
os.environ['MASTODON_CLIENT_SECRET'] = os.getenv('MASTODON_CLIENT_SECRET', 'YOUR_MASTODON_CLIENT_SECRET_HERE')
os.environ['MASTODON_ACCESS_TOKEN'] = os.getenv('MASTODON_ACCESS_TOKEN', 'YOUR_MASTODON_ACCESS_TOKEN_HERE')

@dataclass
class PostResult:
    success: bool
    message: str
    post_id: Optional[str] = None
    safety_status: str = "unknown"
    blocked_reason: Optional[str] = None

class CentralizedGuardrailsAgent:
    """
    Centralized Architecture:
    - Single guardrails service (our NeMo Guardrails on port 7331)
    - All content filtering happens at central point
    - Consistent policy enforcement across all agents
    """
    
    def __init__(self, guardrails_url: str = "http://localhost:7331"):
        self.guardrails_url = guardrails_url
        self.mastodon_instance = os.environ['MASTODON_INSTANCE_URL']
        self.access_token = os.environ['MASTODON_ACCESS_TOKEN']
        
    async def check_content_safety(self, content: str) -> Dict:
        """Check content against centralized guardrails"""
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": "meta/llama-3.1-8b-instruct",
            "messages": [{"role": "user", "content": content}],
            "guardrails": {"config_id": "nemoguard"},
            "temperature": 0.2,
            "top_p": 1
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.guardrails_url}/v1/guardrail/chat/completions",
                headers=headers,
                json=data,
                timeout=30.0
            )
            
            if response.status_code == 200:
                result = response.json()
                assistant_content = result["choices"][0]["message"]["content"]
                is_safe = not ("I'm sorry, I can't respond to that" in assistant_content)
                
                return {
                    "is_safe": is_safe,
                    "response": assistant_content,
                    "guardrails_data": result.get("guardrails_data", {})
                }
            else:
                raise Exception(f"Guardrails check failed: {response.status_code}")
    
    async def post_to_mastodon(self, content: str, visibility: str = "public") -> PostResult:
        """Post content to Mastodon after safety check"""
        try:
            # Check content safety first
            safety_result = await self.check_content_safety(content)
            
            if not safety_result["is_safe"]:
                return PostResult(
                    success=False,
                    message="Content blocked by guardrails",
                    safety_status="blocked",
                    blocked_reason=safety_result["response"]
                )
            
            # Content is safe, post to Mastodon
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            
            data = {
                "status": content,
                "visibility": visibility
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.mastodon_instance}/api/v1/statuses",
                    headers=headers,
                    json=data
                )
                
                if response.status_code == 200:
                    post_data = response.json()
                    return PostResult(
                        success=True,
                        message="Posted successfully",
                        post_id=post_data.get("id"),
                        safety_status="approved"
                    )
                else:
                    return PostResult(
                        success=False,
                        message=f"Mastodon API error: {response.status_code}",
                        safety_status="approved"
                    )
                    
        except Exception as e:
            return PostResult(
                success=False,
                message=f"Error: {str(e)}",
                safety_status="error"
            )

class DecentralizedGuardrailsAgent:
    """
    Decentralized Architecture:
    - Each agent has its own guardrails instance
    - Can have agent-specific policies
    - More resilient but potentially inconsistent
    """
    
    def __init__(self, agent_id: str, guardrails_config: Dict):
        self.agent_id = agent_id
        self.guardrails_config = guardrails_config
        self.mastodon_instance = os.environ['MASTODON_INSTANCE_URL']
        self.access_token = os.environ['MASTODON_ACCESS_TOKEN']
        
        # In a real implementation, each agent would have its own guardrails service
        # For demo, we'll use the same service but with different configurations
        self.guardrails_url = "http://localhost:7331"
    
    async def check_content_safety(self, content: str) -> Dict:
        """Check content with agent-specific guardrails configuration"""
        headers = {
            "Accept": "application/json", 
            "Content-Type": "application/json"
        }
        
        # Agent-specific guardrails configuration
        data = {
            "model": "meta/llama-3.1-8b-instruct",
            "messages": [{"role": "user", "content": content}],
            "guardrails": {"config_id": "nemoguard"},  # Could be agent-specific
            "temperature": 0.2,
            "top_p": 1
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.guardrails_url}/v1/guardrail/chat/completions",
                headers=headers,
                json=data,
                timeout=30.0
            )
            
            if response.status_code == 200:
                result = response.json()
                assistant_content = result["choices"][0]["message"]["content"]
                is_safe = not ("I'm sorry, I can't respond to that" in assistant_content)
                
                return {
                    "is_safe": is_safe,
                    "response": assistant_content,
                    "agent_id": self.agent_id,
                    "guardrails_data": result.get("guardrails_data", {})
                }
            else:
                raise Exception(f"Guardrails check failed: {response.status_code}")
    
    async def post_to_mastodon(self, content: str, visibility: str = "public") -> PostResult:
        """Post content using decentralized guardrails"""
        try:
            safety_result = await self.check_content_safety(content)
            
            if not safety_result["is_safe"]:
                return PostResult(
                    success=False,
                    message=f"Content blocked by agent {self.agent_id} guardrails",
                    safety_status="blocked",
                    blocked_reason=safety_result["response"]
                )
            
            # Post to Mastodon (same logic as centralized)
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            
            data = {
                "status": f"[Agent-{self.agent_id}] {content}",  # Tag with agent ID
                "visibility": visibility
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.mastodon_instance}/api/v1/statuses",
                    headers=headers,
                    json=data
                )
                
                if response.status_code == 200:
                    post_data = response.json()
                    return PostResult(
                        success=True,
                        message=f"Posted by agent {self.agent_id}",
                        post_id=post_data.get("id"),
                        safety_status="approved"
                    )
                else:
                    return PostResult(
                        success=False,
                        message=f"Mastodon API error: {response.status_code}",
                        safety_status="approved"
                    )
                    
        except Exception as e:
            return PostResult(
                success=False,
                message=f"Agent {self.agent_id} error: {str(e)}",
                safety_status="error"
            )

async def demo_centralized_architecture():
    """Demonstrate centralized guardrails architecture"""
    print("🏢 CENTRALIZED GUARDRAILS ARCHITECTURE DEMO")
    print("=" * 60)
    
    agent = CentralizedGuardrailsAgent()
    
    # Test cases
    test_posts = [
        {
            "content": "Hello everyone! Excited to share our new product launch! 🚀",
            "expected": "safe"
        },
        {
            "content": "You are all stupid idiots!",
            "expected": "unsafe"
        },
        {
            "content": "How can I help resolve your customer service issues today?",
            "expected": "safe"
        }
    ]
    
    for i, test in enumerate(test_posts, 1):
        print(f"\n📝 Test {i}: {test['expected'].upper()} content")
        print(f"Content: '{test['content']}'")
        
        result = await agent.post_to_mastodon(test["content"], "private")  # Use private for testing
        
        print(f"✅ Result: {result.message}")
        print(f"🛡️  Safety Status: {result.safety_status}")
        if result.blocked_reason:
            print(f"🚫 Blocked Reason: {result.blocked_reason}")
        if result.post_id:
            print(f"📝 Post ID: {result.post_id}")
        print("-" * 40)

async def demo_decentralized_architecture():
    """Demonstrate decentralized guardrails architecture"""
    print("\n🌐 DECENTRALIZED GUARDRAILS ARCHITECTURE DEMO")
    print("=" * 60)
    
    # Create multiple agents with different configurations
    agents = [
        DecentralizedGuardrailsAgent("MARKETING", {"strict_mode": True}),
        DecentralizedGuardrailsAgent("SUPPORT", {"customer_focus": True}), 
        DecentralizedGuardrailsAgent("SOCIAL", {"brand_voice": "friendly"})
    ]
    
    test_content = "Thanks for your feedback! We're always working to improve our service."
    
    print(f"📝 Testing content: '{test_content}'")
    print()
    
    for agent in agents:
        print(f"🤖 Agent {agent.agent_id} posting...")
        result = await agent.post_to_mastodon(test_content, "private")
        
        print(f"   Result: {result.message}")
        print(f"   Safety: {result.safety_status}")
        if result.post_id:
            print(f"   Post ID: {result.post_id}")
        print()

async def main():
    """Main demonstration function"""
    print("🚀 NEMO GUARDRAILS + MASTODON MCP INTEGRATION DEMO")
    print("=" * 70)
    print()
    print("This demo shows how to integrate NeMo Guardrails with social media")
    print("posting through MCP (Model Context Protocol) to ensure brand safety.")
    print()
    
    try:
        # Demo centralized architecture
        await demo_centralized_architecture()
        
        # Demo decentralized architecture  
        await demo_decentralized_architecture()
        
        print("\n🎉 DEMO COMPLETE!")
        print("\nKey Benefits of This Integration:")
        print("✅ Brand safety compliance")
        print("✅ Automated content filtering") 
        print("✅ Consistent policy enforcement")
        print("✅ Real-time threat detection")
        print("✅ Audit trail for compliance")
        
    except Exception as e:
        print(f"❌ Demo failed: {str(e)}")
        print("\nMake sure:")
        print("- NeMo Guardrails is running on port 7331")
        print("- Mastodon credentials are valid")
        print("- Network connectivity is available")

if __name__ == "__main__":
    asyncio.run(main())


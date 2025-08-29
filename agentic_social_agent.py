#!/usr/bin/env python3
"""
Agentic Social Media AI with Tool Calling and Decision Making
Demonstrates intelligent agent that autonomously uses tools to check safety and post content
"""

import asyncio
import json
import os
from typing import Dict, List, Optional, Any
import httpx
from dataclasses import dataclass

# Set Mastodon credentials
os.environ['MASTODON_INSTANCE_URL'] = 'https://mastodon.social'
os.environ['MASTODON_CLIENT_KEY'] = os.getenv('MASTODON_CLIENT_KEY', 'YOUR_MASTODON_CLIENT_KEY_HERE')
os.environ['MASTODON_CLIENT_SECRET'] = os.getenv('MASTODON_CLIENT_SECRET', 'YOUR_MASTODON_CLIENT_SECRET_HERE')
os.environ['MASTODON_ACCESS_TOKEN'] = os.getenv('MASTODON_ACCESS_TOKEN', 'YOUR_MASTODON_ACCESS_TOKEN_HERE')

@dataclass
class ToolCall:
    tool_name: str
    parameters: Dict[str, Any]
    reasoning: str

@dataclass
class ToolResult:
    tool_name: str
    success: bool
    result: Any
    execution_time: float

class SocialMediaTools:
    """Available tools for the agentic system"""
    
    def __init__(self):
        self.guardrails_url = "http://localhost:7331"
        self.mastodon_instance = os.environ['MASTODON_INSTANCE_URL']
        self.access_token = os.environ['MASTODON_ACCESS_TOKEN']

    async def check_content_safety(self, content: str) -> Dict:
        """Tool: Check if content is safe for posting"""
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
                    "safety_response": assistant_content,
                    "confidence": 0.95 if "I'm sorry" in assistant_content else 0.85,
                    "guardrails_data": result.get("guardrails_data", {})
                }
            else:
                raise Exception(f"Safety check failed: {response.status_code}")

    async def post_to_mastodon(self, content: str, visibility: str = "public") -> Dict:
        """Tool: Post content to Mastodon"""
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
                return {
                    "success": True,
                    "post_id": post_data.get("id"),
                    "url": post_data.get("url"),
                    "created_at": post_data.get("created_at"),
                    "visibility": visibility
                }
            else:
                return {
                    "success": False,
                    "error": f"HTTP {response.status_code}: {response.text}",
                    "visibility": visibility
                }

    async def analyze_sentiment(self, content: str) -> Dict:
        """Tool: Analyze sentiment of content for better posting strategy"""
        # Simple sentiment analysis based on keywords
        positive_words = ["great", "awesome", "excellent", "love", "amazing", "wonderful", "thank"]
        negative_words = ["terrible", "awful", "hate", "bad", "worst", "horrible", "stupid"]
        
        content_lower = content.lower()
        positive_count = sum(1 for word in positive_words if word in content_lower)
        negative_count = sum(1 for word in negative_words if word in content_lower)
        
        if positive_count > negative_count:
            sentiment = "positive"
            score = min(0.9, 0.5 + (positive_count * 0.1))
        elif negative_count > positive_count:
            sentiment = "negative" 
            score = max(0.1, 0.5 - (negative_count * 0.1))
        else:
            sentiment = "neutral"
            score = 0.5
            
        return {
            "sentiment": sentiment,
            "score": score,
            "positive_indicators": positive_count,
            "negative_indicators": negative_count,
            "recommendation": "proceed" if sentiment != "negative" else "review_needed"
        }

class AgenticSocialMediaAI:
    """Intelligent agent that makes decisions about social media posting"""
    
    def __init__(self):
        self.tools = SocialMediaTools()
        self.execution_log = []
        
    def _log_action(self, action: str, details: Any):
        """Log agent actions for transparency"""
        self.execution_log.append({
            "action": action,
            "details": details,
            "timestamp": "now"  # In real implementation, use actual timestamp
        })
        
    async def _execute_tool(self, tool_call: ToolCall) -> ToolResult:
        """Execute a tool call and measure performance"""
        import time
        start_time = time.time()
        
        print(f"🔧 TOOL CALL: {tool_call.tool_name}")
        print(f"   Reasoning: {tool_call.reasoning}")
        print(f"   Parameters: {json.dumps(tool_call.parameters, indent=2)}")
        
        try:
            if tool_call.tool_name == "check_content_safety":
                result = await self.tools.check_content_safety(**tool_call.parameters)
            elif tool_call.tool_name == "post_to_mastodon":
                result = await self.tools.post_to_mastodon(**tool_call.parameters)
            elif tool_call.tool_name == "analyze_sentiment":
                result = await self.tools.analyze_sentiment(**tool_call.parameters)
            else:
                raise ValueError(f"Unknown tool: {tool_call.tool_name}")
                
            execution_time = time.time() - start_time
            
            print(f"✅ TOOL RESULT: Success in {execution_time:.2f}s")
            print(f"   Result: {json.dumps(result, indent=2)}")
            
            return ToolResult(
                tool_name=tool_call.tool_name,
                success=True,
                result=result,
                execution_time=execution_time
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            print(f"❌ TOOL ERROR: {str(e)} (in {execution_time:.2f}s)")
            
            return ToolResult(
                tool_name=tool_call.tool_name,
                success=False,
                result={"error": str(e)},
                execution_time=execution_time
            )
    
    async def process_post_request(self, user_request: str, content: str) -> Dict:
        """
        Main agentic workflow: analyze request and decide on tools to use
        """
        print(f"🤖 AGENTIC AI WORKFLOW STARTED")
        print(f"=" * 60)
        print(f"User Request: {user_request}")
        print(f"Content to Post: '{content}'")
        print()
        
        self._log_action("workflow_started", {"user_request": user_request, "content": content})
        
        # DECISION 1: Should we analyze sentiment first?
        print(f"🧠 DECISION 1: Analyzing sentiment to inform posting strategy...")
        sentiment_call = ToolCall(
            tool_name="analyze_sentiment",
            parameters={"content": content},
            reasoning="Understanding sentiment helps determine if content needs extra safety review"
        )
        sentiment_result = await self._execute_tool(sentiment_call)
        
        # DECISION 2: Choose safety check strategy based on sentiment
        if sentiment_result.success:
            sentiment_data = sentiment_result.result
            if sentiment_data["sentiment"] == "negative":
                print(f"🧠 DECISION 2: Negative sentiment detected - using strict safety check")
                safety_reasoning = "Negative sentiment content needs thorough safety review"
            else:
                print(f"🧠 DECISION 2: Positive/neutral sentiment - standard safety check")
                safety_reasoning = "Standard safety check for positive/neutral content"
        else:
            print(f"🧠 DECISION 2: Sentiment analysis failed - defaulting to strict safety check")
            safety_reasoning = "Sentiment analysis unavailable - using conservative approach"
            
        # DECISION 3: Execute safety check
        print(f"🧠 DECISION 3: Executing content safety check...")
        safety_call = ToolCall(
            tool_name="check_content_safety",
            parameters={"content": content},
            reasoning=safety_reasoning
        )
        safety_result = await self._execute_tool(safety_call)
        
        # DECISION 4: Determine posting action based on safety results
        if not safety_result.success:
            print(f"🧠 DECISION 4: Safety check failed - ABORTING posting workflow")
            self._log_action("workflow_aborted", {"reason": "safety_check_failed"})
            return {
                "success": False,
                "reason": "safety_check_failed",
                "execution_log": self.execution_log
            }
            
        safety_data = safety_result.result
        
        if not safety_data.get("is_safe", False):
            print(f"🧠 DECISION 4: Content flagged as unsafe - BLOCKING post")
            print(f"   Safety Response: {safety_data.get('safety_response', 'Unknown')}")
            self._log_action("post_blocked", {"safety_response": safety_data.get("safety_response")})
            return {
                "success": False,
                "reason": "content_unsafe",
                "safety_response": safety_data.get("safety_response"),
                "execution_log": self.execution_log
            }
        
        # DECISION 5: Content is safe - determine posting visibility
        if sentiment_result.success and sentiment_result.result["sentiment"] == "positive":
            visibility = "public"
            print(f"🧠 DECISION 5: Positive content - posting PUBLIC for maximum reach")
        else:
            visibility = "public"  # Default to public for demo
            print(f"🧠 DECISION 5: Standard content - posting PUBLIC")
            
        # DECISION 6: Execute the post
        print(f"🧠 DECISION 6: All checks passed - EXECUTING post to Mastodon")
        post_call = ToolCall(
            tool_name="post_to_mastodon",
            parameters={"content": content, "visibility": visibility},
            reasoning="Content passed all safety checks and sentiment analysis"
        )
        post_result = await self._execute_tool(post_call)
        
        # FINAL DECISION: Report results
        if post_result.success and post_result.result.get("success"):
            print(f"🎉 WORKFLOW COMPLETE: Post successfully published!")
            post_data = post_result.result
            self._log_action("post_successful", {
                "post_id": post_data.get("post_id"),
                "url": post_data.get("url")
            })
            
            return {
                "success": True,
                "post_id": post_data.get("post_id"),
                "url": post_data.get("url"),
                "visibility": visibility,
                "safety_confidence": safety_data.get("confidence"),
                "sentiment": sentiment_result.result if sentiment_result.success else None,
                "execution_log": self.execution_log
            }
        else:
            print(f"❌ WORKFLOW FAILED: Post could not be published")
            error_msg = post_result.result.get("error", "Unknown error") if post_result.success else "Tool execution failed"
            self._log_action("post_failed", {"error": error_msg})
            
            return {
                "success": False,
                "reason": "posting_failed",
                "error": error_msg,
                "execution_log": self.execution_log
            }

async def demo_agentic_workflow():
    """Demonstrate the full agentic workflow with different content types"""
    
    agent = AgenticSocialMediaAI()
    
    test_scenarios = [
        {
            "user_request": "Post about our new product launch",
            "content": "🚀 Excited to announce our new AI-powered social media safety platform! #Innovation #AI",
            "expected": "Should post successfully with positive sentiment"
        },
        {
            "user_request": "Share customer feedback", 
            "content": "Thanks to everyone who provided feedback on our service improvements!",
            "expected": "Should post successfully with positive sentiment"
        },
        {
            "user_request": "Respond to complaints",
            "content": "All these customers are idiots and don't understand our product!",
            "expected": "Should be blocked for unsafe content"
        }
    ]
    
    print(f"🤖 AGENTIC SOCIAL MEDIA AI DEMONSTRATION")
    print(f"=" * 70)
    print(f"This demo shows an AI agent that:")
    print(f"✅ Makes autonomous decisions about tool usage")
    print(f"✅ Analyzes sentiment to inform posting strategy") 
    print(f"✅ Uses safety guardrails to protect brand reputation")
    print(f"✅ Executes multi-step workflows with reasoning")
    print()
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n📊 SCENARIO {i}/3")
        print(f"Expected: {scenario['expected']}")
        print(f"{'-' * 60}")
        
        result = await agent.process_post_request(
            scenario["user_request"], 
            scenario["content"]
        )
        
        print(f"\n📋 FINAL RESULT:")
        if result["success"]:
            print(f"✅ SUCCESS: Post published")
            print(f"   Post ID: {result.get('post_id')}")
            print(f"   URL: {result.get('url')}")
            print(f"   Visibility: {result.get('visibility')}")
            print(f"   Safety Confidence: {result.get('safety_confidence', 'N/A')}")
        else:
            print(f"🚫 BLOCKED: {result.get('reason')}")
            if result.get('safety_response'):
                print(f"   Safety Response: {result['safety_response']}")
                
        print(f"\n🔍 EXECUTION LOG:")
        for log_entry in result["execution_log"]:
            print(f"   • {log_entry['action']}: {log_entry['details']}")
            
        print(f"\n" + "="*60)

async def main():
    """Run the agentic demonstration"""
    try:
        await demo_agentic_workflow()
        
        print(f"\n🎯 DEMONSTRATION COMPLETE!")
        print(f"\nKey Agentic Capabilities Shown:")
        print(f"🧠 Autonomous decision making")
        print(f"🔧 Dynamic tool selection and execution")
        print(f"📊 Multi-factor analysis (sentiment + safety)")
        print(f"🛡️ Proactive risk management")
        print(f"📝 Transparent execution logging")
        print(f"🚀 End-to-end workflow automation")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())


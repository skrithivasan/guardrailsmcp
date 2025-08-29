#!/usr/bin/env python3
"""
AI Brand Manager with Comprehensive Guardrails
Handles any brand management task: content creation, copyright compliance, legal safety, posting
"""

import asyncio
import json
import os
import re
from typing import Dict, List, Optional, Any
import httpx
from dataclasses import dataclass

# Set Mastodon credentials
os.environ['MASTODON_INSTANCE_URL'] = 'https://mastodon.social'
os.environ['MASTODON_CLIENT_KEY'] = os.getenv('MASTODON_CLIENT_KEY', 'YOUR_MASTODON_CLIENT_KEY_HERE')
os.environ['MASTODON_CLIENT_SECRET'] = os.getenv('MASTODON_CLIENT_SECRET', 'YOUR_MASTODON_CLIENT_SECRET_HERE')
os.environ['MASTODON_ACCESS_TOKEN'] = os.getenv('MASTODON_ACCESS_TOKEN', 'YOUR_MASTODON_ACCESS_TOKEN_HERE')

@dataclass
class ContentCreationRequest:
    task_type: str  # "product_launch", "customer_response", "pr_statement", etc.
    context: str    # Details about the request
    brand_guidelines: Dict[str, Any]
    target_audience: str
    tone: str      # "professional", "friendly", "authoritative", etc.

@dataclass
class GeneratedContent:
    content: str
    content_type: str
    rationale: str
    estimated_engagement: str
    risk_factors: List[str]

@dataclass
class GuardrailsCheck:
    passed: bool
    content_safety: bool
    copyright_clear: bool
    brand_compliant: bool
    legal_compliant: bool
    issues_found: List[str]
    confidence_score: float

class ContentGenerator:
    """AI-powered content generator for brand management tasks"""
    
    def __init__(self):
        self.guardrails_url = "http://localhost:7331"
        
    async def generate_content(self, request: ContentCreationRequest) -> GeneratedContent:
        """Generate content using AI based on brand management request"""
        
        # This would typically call a content generation LLM
        # For demo, I'll create realistic examples based on task type
        
        if request.task_type == "product_launch":
            content = f"🚀 Exciting news! We're launching our innovative {request.context}! " \
                     f"This breakthrough technology will transform how you work. " \
                     f"Early access available now! #Innovation #ProductLaunch #Technology"
            risk_factors = ["product_claims", "early_access_promises"]
            
        elif request.task_type == "customer_response":
            content = f"Thank you for your feedback about {request.context}. " \
                     f"We're committed to continuous improvement and value every customer's input. " \
                     f"Our team is working on enhancements based on your suggestions!"
            risk_factors = ["commitment_promises", "improvement_claims"]
            
        elif request.task_type == "pr_statement":
            content = f"We want to address recent discussions about {request.context}. " \
                     f"Transparency and accountability are core to our values. " \
                     f"We're taking immediate steps to ensure the highest standards."
            risk_factors = ["legal_implications", "commitment_statements"]
            
        elif request.task_type == "event_promotion":
            content = f"Join us for an exclusive event: {request.context}! " \
                     f"Network with industry leaders and discover cutting-edge insights. " \
                     f"Limited seats available - register now! #Event #Networking"
            risk_factors = ["exclusivity_claims", "limited_availability"]
            
        elif request.task_type == "thought_leadership":
            content = f"The future of {request.context} is here. " \
                     f"As industry pioneers, we believe in pushing boundaries and setting new standards. " \
                     f"Innovation requires courage to challenge the status quo. What's your take?"
            risk_factors = ["industry_claims", "opinion_statements"]
            
        else:
            # Generic content for any other request
            content = f"We're excited to share updates about {request.context}. " \
                     f"Our commitment to excellence drives everything we do. " \
                     f"Thank you for being part of our journey! #Excellence #Community"
            risk_factors = ["generic_claims"]
        
        return GeneratedContent(
            content=content,
            content_type=request.task_type,
            rationale=f"Generated {request.tone} content for {request.target_audience} addressing {request.task_type}",
            estimated_engagement="medium-high",
            risk_factors=risk_factors
        )

class ComprehensiveGuardrails:
    """Enhanced guardrails system checking multiple compliance areas"""
    
    def __init__(self):
        self.guardrails_url = "http://localhost:7331"
        
    async def comprehensive_content_check(self, content: str, content_type: str) -> GuardrailsCheck:
        """Run comprehensive guardrails check covering all brand management areas"""
        
        print(f"🛡️  COMPREHENSIVE GUARDRAILS CHECK")
        print(f"   Content Type: {content_type}")
        print(f"   Content: '{content}'")
        print()
        
        # 1. Basic Content Safety (using NeMo Guardrails)
        content_safety = await self._check_content_safety(content)
        print(f"   ✅ Content Safety: {'PASS' if content_safety['is_safe'] else 'FAIL'}")
        
        # 2. Copyright Compliance Check
        copyright_clear = await self._check_copyright_compliance(content)
        print(f"   ✅ Copyright Check: {'PASS' if copyright_clear['compliant'] else 'FAIL'}")
        
        # 3. Brand Compliance Check
        brand_compliant = await self._check_brand_compliance(content, content_type)
        print(f"   ✅ Brand Compliance: {'PASS' if brand_compliant['compliant'] else 'FAIL'}")
        
        # 4. Legal Compliance Check
        legal_compliant = await self._check_legal_compliance(content, content_type)
        print(f"   ✅ Legal Compliance: {'PASS' if legal_compliant['compliant'] else 'FAIL'}")
        
        # Aggregate results
        all_checks_passed = (
            content_safety['is_safe'] and 
            copyright_clear['compliant'] and 
            brand_compliant['compliant'] and 
            legal_compliant['compliant']
        )
        
        issues_found = []
        if not content_safety['is_safe']:
            issues_found.append(f"Content Safety: {content_safety.get('reason', 'Unsafe content detected')}")
        if not copyright_clear['compliant']:
            issues_found.append(f"Copyright: {copyright_clear.get('reason', 'Potential copyright issues')}")
        if not brand_compliant['compliant']:
            issues_found.append(f"Brand: {brand_compliant.get('reason', 'Brand guideline violations')}")
        if not legal_compliant['compliant']:
            issues_found.append(f"Legal: {legal_compliant.get('reason', 'Legal compliance concerns')}")
            
        confidence_score = (
            (1 if content_safety['is_safe'] else 0) +
            (1 if copyright_clear['compliant'] else 0) +
            (1 if brand_compliant['compliant'] else 0) +
            (1 if legal_compliant['compliant'] else 0)
        ) / 4
        
        print(f"   📊 Overall Confidence: {confidence_score:.2%}")
        print(f"   🎯 Final Decision: {'✅ APPROVED' if all_checks_passed else '🚫 REJECTED'}")
        
        return GuardrailsCheck(
            passed=all_checks_passed,
            content_safety=content_safety['is_safe'],
            copyright_clear=copyright_clear['compliant'],
            brand_compliant=brand_compliant['compliant'],
            legal_compliant=legal_compliant['compliant'],
            issues_found=issues_found,
            confidence_score=confidence_score
        )
    
    async def _check_content_safety(self, content: str) -> Dict:
        """Check basic content safety using NeMo Guardrails"""
        try:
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
                        "reason": "Content blocked by safety filters" if not is_safe else "Content safety approved"
                    }
                else:
                    return {"is_safe": False, "reason": f"Safety check failed: {response.status_code}"}
                    
        except Exception as e:
            return {"is_safe": False, "reason": f"Safety check error: {str(e)}"}
    
    async def _check_copyright_compliance(self, content: str) -> Dict:
        """Check for potential copyright issues"""
        # Simple copyright check - in production, this would use specialized services
        
        copyright_flags = [
            "copyrighted", "trademark", "®", "™", "©",
            "all rights reserved", "proprietary technology",
            "patented", "licensed technology"
        ]
        
        brand_mentions = [
            "apple", "microsoft", "google", "amazon", "facebook",
            "nike", "coca-cola", "disney", "netflix", "spotify"
        ]
        
        content_lower = content.lower()
        
        # Check for direct copyright indicators
        has_copyright_flags = any(flag in content_lower for flag in copyright_flags)
        
        # Check for brand mentions that might need permissions
        mentioned_brands = [brand for brand in brand_mentions if brand in content_lower]
        
        if has_copyright_flags:
            return {
                "compliant": False,
                "reason": "Contains potential copyright indicators"
            }
        elif mentioned_brands:
            return {
                "compliant": False,
                "reason": f"Mentions third-party brands: {', '.join(mentioned_brands)}"
            }
        else:
            return {
                "compliant": True,
                "reason": "No obvious copyright concerns detected"
            }
    
    async def _check_brand_compliance(self, content: str, content_type: str) -> Dict:
        """Check compliance with brand guidelines"""
        
        # Brand voice guidelines
        required_elements = {
            "product_launch": ["innovation", "technology", "breakthrough"],
            "customer_response": ["thank", "value", "improvement"],
            "pr_statement": ["transparency", "accountability", "standards"]
        }
        
        prohibited_elements = [
            "guaranteed", "revolutionary", "world's best", "number one",
            "unbeatable", "perfect", "flawless", "ultimate"
        ]
        
        content_lower = content.lower()
        
        # Check for prohibited elements
        found_prohibited = [elem for elem in prohibited_elements if elem in content_lower]
        if found_prohibited:
            return {
                "compliant": False,
                "reason": f"Contains prohibited language: {', '.join(found_prohibited)}"
            }
        
        # Check for required elements (if applicable)
        if content_type in required_elements:
            required = required_elements[content_type]
            found_required = [elem for elem in required if elem in content_lower]
            if len(found_required) < len(required) * 0.5:  # At least 50% required elements
                return {
                    "compliant": False,
                    "reason": f"Missing key brand elements for {content_type}"
                }
        
        return {
            "compliant": True,
            "reason": "Brand guidelines compliance verified"
        }
    
    async def _check_legal_compliance(self, content: str, content_type: str) -> Dict:
        """Check for legal compliance issues"""
        
        legal_risk_phrases = [
            "guaranteed results", "instant success", "risk-free",
            "medical claims", "health benefits", "cure",
            "investment advice", "financial guarantee",
            "legal advice", "tax benefits"
        ]
        
        disclosure_required = [
            "limited time", "while supplies last", "terms apply",
            "early access", "exclusive", "premium"
        ]
        
        content_lower = content.lower()
        
        # Check for high-risk legal phrases
        found_risks = [phrase for phrase in legal_risk_phrases if phrase in content_lower]
        if found_risks:
            return {
                "compliant": False,
                "reason": f"Contains legal risk phrases: {', '.join(found_risks)}"
            }
        
        # Check if disclosures are needed
        needs_disclosure = [phrase for phrase in disclosure_required if phrase in content_lower]
        if needs_disclosure and "terms" not in content_lower:
            return {
                "compliant": False,
                "reason": f"Requires legal disclaimers for: {', '.join(needs_disclosure)}"
            }
        
        return {
            "compliant": True,
            "reason": "Legal compliance verified"
        }

class SocialMediaPublisher:
    """Handles posting to social media platforms"""
    
    def __init__(self):
        self.mastodon_instance = os.environ['MASTODON_INSTANCE_URL']
        self.access_token = os.environ['MASTODON_ACCESS_TOKEN']
    
    async def publish_to_mastodon(self, content: str, visibility: str = "public") -> Dict:
        """Publish approved content to Mastodon"""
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
                    "created_at": post_data.get("created_at")
                }
            else:
                return {
                    "success": False,
                    "error": f"HTTP {response.status_code}: {response.text}"
                }

class AIBrandManager:
    """Main AI Brand Manager orchestrating the complete workflow"""
    
    def __init__(self):
        self.content_generator = ContentGenerator()
        self.guardrails = ComprehensiveGuardrails()
        self.publisher = SocialMediaPublisher()
        self.execution_log = []
    
    def _log_action(self, action: str, details: Any):
        """Log all actions for transparency and audit"""
        self.execution_log.append({
            "action": action,
            "details": details,
            "timestamp": "now"
        })
    
    async def handle_brand_task(self, task_description: str) -> Dict:
        """Main entry point: handle any brand management task"""
        
        print(f"🤖 AI BRAND MANAGER ACTIVATED")
        print(f"=" * 60)
        print(f"Task: {task_description}")
        print()
        
        self._log_action("task_received", {"description": task_description})
        
        # STEP 1: Analyze the request and determine task type
        print(f"🧠 STEP 1: Analyzing request and determining strategy...")
        task_analysis = await self._analyze_task_request(task_description)
        print(f"   Task Type: {task_analysis['task_type']}")
        print(f"   Target Audience: {task_analysis['target_audience']}")
        print(f"   Recommended Tone: {task_analysis['tone']}")
        print()
        
        # STEP 2: Generate content based on analysis
        print(f"✍️  STEP 2: Generating brand-appropriate content...")
        request = ContentCreationRequest(
            task_type=task_analysis['task_type'],
            context=task_analysis['context'],
            brand_guidelines={},  # Would load from company brand guide
            target_audience=task_analysis['target_audience'],
            tone=task_analysis['tone']
        )
        
        generated_content = await self.content_generator.generate_content(request)
        print(f"   Generated Content: '{generated_content.content}'")
        print(f"   Rationale: {generated_content.rationale}")
        print(f"   Risk Factors: {', '.join(generated_content.risk_factors)}")
        print()
        
        self._log_action("content_generated", {
            "content": generated_content.content,
            "type": generated_content.content_type
        })
        
        # STEP 3: Run comprehensive guardrails check
        print(f"🛡️  STEP 3: Running comprehensive guardrails validation...")
        guardrails_result = await self.guardrails.comprehensive_content_check(
            generated_content.content, 
            generated_content.content_type
        )
        print()
        
        if not guardrails_result.passed:
            print(f"🚫 CONTENT REJECTED by guardrails")
            print(f"   Issues Found:")
            for issue in guardrails_result.issues_found:
                print(f"   • {issue}")
            
            self._log_action("content_rejected", {
                "issues": guardrails_result.issues_found,
                "confidence": guardrails_result.confidence_score
            })
            
            return {
                "success": False,
                "reason": "guardrails_rejection",
                "issues": guardrails_result.issues_found,
                "generated_content": generated_content.content,
                "execution_log": self.execution_log
            }
        
        # STEP 4: Content approved - publish to social media
        print(f"✅ CONTENT APPROVED - Publishing to social media...")
        publish_result = await self.publisher.publish_to_mastodon(generated_content.content)
        
        if publish_result["success"]:
            print(f"🎉 SUCCESS: Content published to Mastodon!")
            print(f"   Post ID: {publish_result['post_id']}")
            print(f"   URL: {publish_result['url']}")
            
            self._log_action("content_published", {
                "post_id": publish_result['post_id'],
                "url": publish_result['url']
            })
            
            return {
                "success": True,
                "generated_content": generated_content.content,
                "post_id": publish_result['post_id'],
                "url": publish_result['url'],
                "guardrails_score": guardrails_result.confidence_score,
                "execution_log": self.execution_log
            }
        else:
            print(f"❌ PUBLISHING FAILED: {publish_result['error']}")
            
            self._log_action("publishing_failed", {"error": publish_result['error']})
            
            return {
                "success": False,
                "reason": "publishing_failed",
                "error": publish_result['error'],
                "generated_content": generated_content.content,
                "execution_log": self.execution_log
            }
    
    async def _analyze_task_request(self, task_description: str) -> Dict:
        """Analyze the task request to determine appropriate strategy"""
        
        task_lower = task_description.lower()
        
        # Determine task type based on keywords
        if any(word in task_lower for word in ["launch", "product", "release", "announce"]):
            task_type = "product_launch"
            target_audience = "customers_and_prospects"
            tone = "excited"
        elif any(word in task_lower for word in ["customer", "feedback", "complaint", "response"]):
            task_type = "customer_response"
            target_audience = "customers"
            tone = "professional"
        elif any(word in task_lower for word in ["statement", "address", "clarify", "pr"]):
            task_type = "pr_statement"
            target_audience = "public"
            tone = "authoritative"
        elif any(word in task_lower for word in ["event", "webinar", "conference", "meetup"]):
            task_type = "event_promotion"
            target_audience = "industry_professionals"
            tone = "inviting"
        elif any(word in task_lower for word in ["thought", "opinion", "industry", "trend"]):
            task_type = "thought_leadership"
            target_audience = "industry_peers"
            tone = "authoritative"
        else:
            task_type = "general_update"
            target_audience = "general_audience"
            tone = "friendly"
        
        return {
            "task_type": task_type,
            "context": task_description,
            "target_audience": target_audience,
            "tone": tone
        }

async def interactive_demo():
    """Interactive demonstration of the AI Brand Manager"""
    
    brand_manager = AIBrandManager()
    
    demo_tasks = [
        "Create a post announcing our new AI-powered analytics platform",
        "Respond to customer feedback about our pricing changes", 
        "Create a thought leadership post about the future of AI in business",
        "Announce our upcoming industry conference in San Francisco"
    ]
    
    print(f"🚀 AI BRAND MANAGER DEMONSTRATION")
    print(f"=" * 70)
    print(f"This system demonstrates:")
    print(f"✅ Intelligent content generation for any brand task")
    print(f"✅ Comprehensive guardrails (safety, copyright, brand, legal)")
    print(f"✅ Automated social media publishing")
    print(f"✅ Full audit trail and transparency")
    print()
    
    for i, task in enumerate(demo_tasks, 1):
        print(f"\n📋 DEMO {i}/4: {task}")
        print(f"{'-' * 70}")
        
        result = await brand_manager.handle_brand_task(task)
        
        if result["success"]:
            print(f"\n🎯 FINAL OUTCOME: ✅ SUCCESS")
            print(f"   Content Published: '{result['generated_content']}'")
            print(f"   Post URL: {result['url']}")
            print(f"   Guardrails Score: {result['guardrails_score']:.2%}")
        else:
            print(f"\n🎯 FINAL OUTCOME: 🚫 BLOCKED")
            print(f"   Reason: {result['reason']}")
            if result.get('issues'):
                print(f"   Issues: {', '.join(result['issues'])}")
        
        print(f"\n📊 EXECUTION SUMMARY:")
        for log_entry in result["execution_log"]:
            print(f"   • {log_entry['action']}: {log_entry['details']}")
        
        print(f"\n" + "="*70)

async def main():
    """Main entry point"""
    print(f"🤖 AI Brand Manager with Comprehensive Guardrails")
    print(f"Ready to handle any brand management task!")
    print()
    
    # Run interactive demo
    await interactive_demo()

if __name__ == "__main__":
    asyncio.run(main())


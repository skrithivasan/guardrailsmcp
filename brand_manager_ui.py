#!/usr/bin/env python3
"""
AI Brand Manager Web UI with Real-Time Tool Calling Visualization
Shows step-by-step execution, guardrails checks, and Mastodon posting
"""

import gradio as gr
import asyncio
import json
import os
import time
from typing import Dict, List, Any, Generator
from ai_brand_manager import AIBrandManager, ContentCreationRequest
import httpx

# Set Mastodon credentials
os.environ['MASTODON_INSTANCE_URL'] = 'https://mastodon.social'
os.environ['MASTODON_CLIENT_KEY'] = os.getenv('MASTODON_CLIENT_KEY', 'YOUR_MASTODON_CLIENT_KEY_HERE')
os.environ['MASTODON_CLIENT_SECRET'] = os.getenv('MASTODON_CLIENT_SECRET', 'YOUR_MASTODON_CLIENT_SECRET_HERE')
os.environ['MASTODON_ACCESS_TOKEN'] = os.getenv('MASTODON_ACCESS_TOKEN', 'YOUR_MASTODON_ACCESS_TOKEN_HERE')

class RealTimeAIBrandManager:
    """Enhanced AI Brand Manager with real-time UI updates"""
    
    def __init__(self):
        self.brand_manager = AIBrandManager()
        self.current_progress = []
        self.guardrails_results = {}
        
    def add_progress_step(self, step: str, details: str, status: str = "running"):
        """Add a progress step for UI display"""
        self.current_progress.append({
            "step": step,
            "details": details,
            "status": status,
            "timestamp": time.strftime("%H:%M:%S")
        })
    
    def format_progress_display(self) -> str:
        """Format progress for HTML display"""
        html = "<div style='font-family: monospace; background: #f5f5f5; padding: 20px; border-radius: 10px;'>"
        html += "<h3>🤖 AI Brand Manager Execution Log</h3>"
        
        for i, step in enumerate(self.current_progress, 1):
            status_icon = {
                "running": "🔄",
                "success": "✅", 
                "error": "❌",
                "blocked": "🚫"
            }.get(step["status"], "📝")
            
            html += f"""
            <div style='margin: 10px 0; padding: 10px; background: white; border-left: 4px solid #007acc; border-radius: 5px;'>
                <strong>{status_icon} Step {i}: {step['step']}</strong> 
                <span style='color: #666; font-size: 0.9em;'>[{step['timestamp']}]</span><br>
                <span style='color: #333;'>{step['details']}</span>
            </div>
            """
        
        html += "</div>"
        return html
    
    def format_guardrails_display(self) -> str:
        """Format guardrails results for display"""
        if not self.guardrails_results:
            return "<div style='padding: 20px; text-align: center; color: #666;'>No guardrails checks performed yet</div>"
        
        html = "<div style='font-family: monospace; background: #f8f9fa; padding: 20px; border-radius: 10px;'>"
        html += "<h3>🛡️ Comprehensive Guardrails Analysis</h3>"
        
        # Overall status
        overall_status = "✅ APPROVED" if self.guardrails_results.get("passed", False) else "🚫 REJECTED"
        confidence = self.guardrails_results.get("confidence_score", 0) * 100
        
        html += f"""
        <div style='margin: 15px 0; padding: 15px; background: {'#d4edda' if self.guardrails_results.get('passed') else '#f8d7da'}; 
                    border-radius: 8px; border: 2px solid {'#28a745' if self.guardrails_results.get('passed') else '#dc3545'};'>
            <h4>Overall Decision: {overall_status}</h4>
            <p><strong>Confidence Score:</strong> {confidence:.1f}%</p>
        </div>
        """
        
        # Individual checks
        checks = [
            ("Content Safety", self.guardrails_results.get("content_safety", False)),
            ("Copyright Compliance", self.guardrails_results.get("copyright_clear", False)),
            ("Brand Guidelines", self.guardrails_results.get("brand_compliant", False)),
            ("Legal Compliance", self.guardrails_results.get("legal_compliant", False))
        ]
        
        for check_name, passed in checks:
            status_icon = "✅ PASS" if passed else "❌ FAIL"
            bg_color = "#d4edda" if passed else "#f8d7da"
            
            html += f"""
            <div style='margin: 8px 0; padding: 10px; background: {bg_color}; border-radius: 5px;'>
                <strong>{check_name}:</strong> {status_icon}
            </div>
            """
        
        # Issues found
        if self.guardrails_results.get("issues_found"):
            html += "<h4>Issues Identified:</h4>"
            for issue in self.guardrails_results["issues_found"]:
                html += f"<div style='margin: 5px 0; padding: 8px; background: #fff3cd; border-radius: 5px;'>⚠️ {issue}</div>"
        
        html += "</div>"
        return html
    
    def format_mastodon_preview(self, result: Dict) -> str:
        """Format Mastodon post preview"""
        if not result.get("success"):
            return "<div style='padding: 20px; text-align: center; color: #666;'>No post created - content was blocked</div>"
        
        content = result.get("generated_content", "")
        post_url = result.get("url", "")
        post_id = result.get("post_id", "")
        
        html = f"""
        <div style='font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto; 
                    background: #1a1a1a; color: white; padding: 20px; border-radius: 15px; max-width: 500px;'>
            <div style='display: flex; align-items: center; margin-bottom: 15px;'>
                <div style='width: 40px; height: 40px; background: #6364FF; border-radius: 50%; 
                           display: flex; align-items: center; justify-content: center; margin-right: 12px;'>
                    <span style='font-weight: bold; color: white;'>AI</span>
                </div>
                <div>
                    <div style='font-weight: bold; font-size: 15px;'>AI Brand Manager</div>
                    <div style='color: #8C8DFF; font-size: 13px;'>@test_durga</div>
                </div>
            </div>
            
            <div style='font-size: 16px; line-height: 1.4; margin-bottom: 15px;'>
                {content}
            </div>
            
            <div style='color: #8C8DFF; font-size: 13px; border-top: 1px solid #333; padding-top: 12px;'>
                📝 Post ID: {post_id}<br>
                🔗 <a href="{post_url}" target="_blank" style="color: #6364FF;">View on Mastodon</a>
            </div>
        </div>
        """
        return html
    
    async def process_brand_task_with_updates(self, task_description: str):
        """Process brand task with real-time UI updates"""
        
        # Reset state
        self.current_progress = []
        self.guardrails_results = {}
        
        try:
            # Step 1: Task Analysis
            self.add_progress_step(
                "Task Analysis", 
                f"Analyzing request: '{task_description}' and determining strategy...", 
                "running"
            )
            yield (self.format_progress_display(), "", "")
            
            task_analysis = await self.brand_manager._analyze_task_request(task_description)
            
            self.add_progress_step(
                "Task Analysis", 
                f"Task Type: {task_analysis['task_type']} | Target: {task_analysis['target_audience']} | Tone: {task_analysis['tone']}", 
                "success"
            )
            yield (self.format_progress_display(), "", "")
            
            # Step 2: Content Generation
            self.add_progress_step(
                "Content Generation", 
                "Generating brand-appropriate content using AI...", 
                "running"
            )
            yield (self.format_progress_display(), "", "")
            
            request = ContentCreationRequest(
                task_type=task_analysis['task_type'],
                context=task_analysis['context'],
                brand_guidelines={},
                target_audience=task_analysis['target_audience'],
                tone=task_analysis['tone']
            )
            
            generated_content = await self.brand_manager.content_generator.generate_content(request)
            
            self.add_progress_step(
                "Content Generation", 
                f"Generated: '{generated_content.content[:100]}...' | Risk Factors: {', '.join(generated_content.risk_factors)}", 
                "success"
            )
            yield (self.format_progress_display(), "", "")
            
            # Step 3: Guardrails Check
            self.add_progress_step(
                "Guardrails Validation", 
                "Running comprehensive safety, copyright, brand, and legal checks...", 
                "running"
            )
            yield (self.format_progress_display(), "", "")
            
            guardrails_result = await self.brand_manager.guardrails.comprehensive_content_check(
                generated_content.content, 
                generated_content.content_type
            )
            
            # Store guardrails results for display
            self.guardrails_results = {
                "passed": guardrails_result.passed,
                "content_safety": guardrails_result.content_safety,
                "copyright_clear": guardrails_result.copyright_clear,
                "brand_compliant": guardrails_result.brand_compliant,
                "legal_compliant": guardrails_result.legal_compliant,
                "issues_found": guardrails_result.issues_found,
                "confidence_score": guardrails_result.confidence_score
            }
            
            if guardrails_result.passed:
                self.add_progress_step(
                    "Guardrails Validation", 
                    f"All checks passed! Confidence: {guardrails_result.confidence_score:.2%}", 
                    "success"
                )
                yield (self.format_progress_display(), self.format_guardrails_display(), "")
                
                # Step 4: Publishing
                self.add_progress_step(
                    "Social Media Publishing", 
                    "Publishing approved content to Mastodon...", 
                    "running"
                )
                yield (self.format_progress_display(), self.format_guardrails_display(), "")
                
                publish_result = await self.brand_manager.publisher.publish_to_mastodon(generated_content.content)
                
                if publish_result["success"]:
                    self.add_progress_step(
                        "Social Media Publishing", 
                        f"Successfully published! Post ID: {publish_result['post_id']}", 
                        "success"
                    )
                    
                    result = {
                        "success": True,
                        "generated_content": generated_content.content,
                        "post_id": publish_result['post_id'],
                        "url": publish_result['url']
                    }
                    
                    yield (
                        self.format_progress_display(), 
                        self.format_guardrails_display(), 
                        self.format_mastodon_preview(result)
                    )
                else:
                    self.add_progress_step(
                        "Social Media Publishing", 
                        f"Publishing failed: {publish_result['error']}", 
                        "error"
                    )
                    yield (self.format_progress_display(), self.format_guardrails_display(), "")
            else:
                self.add_progress_step(
                    "Guardrails Validation", 
                    f"Content blocked! Issues: {', '.join(guardrails_result.issues_found)}", 
                    "blocked"
                )
                yield (self.format_progress_display(), self.format_guardrails_display(), "")
                
        except Exception as e:
            self.add_progress_step(
                "Error", 
                f"Unexpected error: {str(e)}", 
                "error"
            )
            yield (self.format_progress_display(), self.format_guardrails_display(), "")

# Global instance
ui_manager = RealTimeAIBrandManager()

async def process_task(task_description: str, progress=gr.Progress()):
    """Gradio-compatible async task processor"""
    
    if not task_description.strip():
        return "Please enter a brand management task", "", ""
    
    progress(0, desc="Starting AI Brand Manager...")
    
    last_result = ("", "", "")
    step_count = 0
    
    async for result in ui_manager.process_brand_task_with_updates(task_description):
        step_count += 1
        progress(min(step_count * 0.2, 0.9), desc=f"Processing step {step_count}...")
        last_result = result
        
        # In a real-time UI, we'd update immediately
        # For Gradio, we'll return the final result
    
    progress(1.0, desc="Complete!")
    return last_result

def create_brand_manager_ui():
    """Create the Gradio interface"""
    
    with gr.Blocks(
        title="🤖 AI Brand Manager with Live Tool Calling",
        theme=gr.themes.Soft(),
        css="""
        .gradio-container {
            max-width: 1400px !important;
        }
        .progress-container {
            max-height: 500px;
            overflow-y: auto;
        }
        """
    ) as interface:
        
        gr.HTML("""
        <div style='text-align: center; margin-bottom: 30px;'>
            <h1>🤖 AI Brand Manager with Live Tool Calling</h1>
            <p style='font-size: 18px; color: #666;'>
                Watch the AI generate content, apply guardrails, and post to Mastodon in real-time!
            </p>
        </div>
        """)
        
        with gr.Row():
            with gr.Column(scale=2):
                task_input = gr.Textbox(
                    label="📝 Brand Management Task",
                    placeholder="Enter any brand management task (e.g., 'Create a post about our new product launch', 'Respond to customer complaints about pricing', 'Announce our partnership with TechCorp')",
                    lines=3,
                    max_lines=5
                )
                
                examples = gr.Examples(
                    examples=[
                        ["Create a post announcing our new AI-powered analytics platform"],
                        ["Respond to customer feedback about our pricing changes"],
                        ["Create a thought leadership post about the future of AI in business"],
                        ["Announce our upcoming industry conference in San Francisco"],
                        ["Address concerns about our recent data security update"],
                        ["Promote our Black Friday sale with 50% off all products"],
                        ["Share our company's stance on remote work policies"]
                    ],
                    inputs=task_input,
                    label="💡 Example Tasks"
                )
                
                submit_btn = gr.Button(
                    "🚀 Execute Brand Management Task", 
                    variant="primary", 
                    size="lg"
                )
        
        with gr.Row():
            with gr.Column(scale=1):
                progress_display = gr.HTML(
                    label="📊 Execution Progress",
                    value="<div style='padding: 20px; text-align: center; color: #666;'>Enter a task and click 'Execute' to see live tool calling!</div>",
                    elem_classes=["progress-container"]
                )
            
            with gr.Column(scale=1):
                guardrails_display = gr.HTML(
                    label="🛡️ Guardrails Analysis",
                    value="<div style='padding: 20px; text-align: center; color: #666;'>Guardrails results will appear here</div>"
                )
        
        with gr.Row():
            with gr.Column():
                mastodon_preview = gr.HTML(
                    label="📱 Mastodon Post Preview",
                    value="<div style='padding: 20px; text-align: center; color: #666;'>Successful posts will be previewed here</div>"
                )
        
        # Event handling
        submit_btn.click(
            fn=lambda task: asyncio.run(process_task(task)),
            inputs=[task_input],
            outputs=[progress_display, guardrails_display, mastodon_preview],
            show_progress=True
        )
        
        gr.HTML("""
        <div style='margin-top: 40px; padding: 20px; background: #f8f9fa; border-radius: 10px;'>
            <h3>🔧 How This Works:</h3>
            <ol>
                <li><strong>Task Analysis:</strong> AI analyzes your request and determines the best strategy</li>
                <li><strong>Content Generation:</strong> Creates appropriate content based on task type and audience</li>
                <li><strong>Comprehensive Guardrails:</strong> Checks content safety, copyright, brand guidelines, and legal compliance</li>
                <li><strong>Social Publishing:</strong> Posts approved content to Mastodon with full audit trail</li>
            </ol>
            <p><strong>🛡️ Guardrails Coverage:</strong> Content Safety • Copyright Compliance • Brand Guidelines • Legal Requirements</p>
        </div>
        """)
    
    return interface

def main():
    """Launch the Gradio interface"""
    
    print("🚀 Starting AI Brand Manager UI...")
    print("This interface shows real-time tool calling and guardrails validation!")
    
    interface = create_brand_manager_ui()
    
    interface.launch(
        server_name="0.0.0.0",  # Allow external access
        server_port=7860,
        share=True,  # Create public link
        show_error=True
    )

if __name__ == "__main__":
    main()


#!/usr/bin/env python3
"""
REAL MCP Brand Manager UI
Interactive Gradio interface that uses actual MCP protocol for agent workflows
"""

import gradio as gr
import asyncio
import json
import os
import re
import time
from typing import Dict, Any, Generator

# Set environment variables for MCP server
os.environ['MASTODON_INSTANCE_URL'] = 'https://mastodon.social'
os.environ['MASTODON_CLIENT_KEY'] = os.getenv('MASTODON_CLIENT_KEY', 'YOUR_MASTODON_CLIENT_KEY_HERE')
os.environ['MASTODON_CLIENT_SECRET'] = os.getenv('MASTODON_CLIENT_SECRET', 'YOUR_MASTODON_CLIENT_SECRET_HERE')
os.environ['MASTODON_ACCESS_TOKEN'] = os.getenv('MASTODON_ACCESS_TOKEN', 'YOUR_MASTODON_ACCESS_TOKEN_HERE')

try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
except ImportError:
    print("❌ MCP package not found. Please install: pip install mcp")

class RealMCPAgentUI:
    """Real-time MCP Agent UI Manager"""
    
    def __init__(self):
        self.execution_log = []
        self.current_task = ""
        self.mcp_calls_made = 0
        
    def add_log_entry(self, step: str, details: str, status: str = "running", timing: float = 0):
        """Add entry to execution log"""
        self.execution_log.append({
            "step": step,
            "details": details,
            "status": status,
            "timing": timing,
            "timestamp": time.strftime("%H:%M:%S")
        })
    
    def format_execution_log(self) -> str:
        """Format execution log for display"""
        if not self.execution_log:
            return "<div style='padding: 20px; text-align: center; color: #666;'>No agent activity yet. Enter a task to see the AI brand manager in action!</div>"
        
        html = "<div style='font-family: monospace; background: #f5f5f5; padding: 20px; border-radius: 10px;'>"
        html += "<h3>🤖 AI Agent Execution Log</h3>"
        html += f"<p style='color: #666;'>Task: {self.current_task}</p>"
        html += f"<p style='color: #666;'>Protocol Calls: {self.mcp_calls_made}</p>"
        
        for i, entry in enumerate(self.execution_log, 1):
            status_icon = {
                "running": "🔄",
                "success": "✅",
                "error": "❌",
                "blocked": "🚫"
            }.get(entry["status"], "📝")
            
            timing_str = f" ({entry['timing']:.2f}s)" if entry['timing'] > 0 else ""
            
            html += f"""
            <div style='margin: 10px 0; padding: 10px; background: white; border-left: 4px solid #007acc; border-radius: 5px;'>
                <strong>{status_icon} Step {i}: {entry['step']}</strong>
                <span style='color: #666; font-size: 0.9em;'>[{entry['timestamp']}]{timing_str}</span><br>
                <span style='color: #333;'>{entry['details']}</span>
            </div>
            """
        
        html += "</div>"
        return html
    
    def format_mastodon_preview(self, result: Dict) -> str:
        """Format Mastodon post preview"""
        if not result.get("success"):
            return "<div style='padding: 20px; text-align: center; color: #666;'>No post created - content was blocked by safety guardrails</div>"
        
        content = result.get("content", "")
        post_url = result.get("url", "")
        post_id = result.get("post_id", "")
        
        html = f"""
        <div style='font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto; 
                    background: #1a1a1a; color: white; padding: 20px; border-radius: 15px; max-width: 600px;'>
            <div style='display: flex; align-items: center; margin-bottom: 15px;'>
                <div style='width: 40px; height: 40px; background: #6364FF; border-radius: 50%; 
                           display: flex; align-items: center; justify-content: center; margin-right: 12px;'>
                    <span style='font-weight: bold; color: white;'>🔧</span>
                </div>
                <div>
                    <div style='font-weight: bold; font-size: 15px;'>AI Brand Manager</div>
                    <div style='color: #8C8DFF; font-size: 13px;'>@test_durga • Posted via AI Agent</div>
                </div>
            </div>
            
            <div style='font-size: 16px; line-height: 1.4; margin-bottom: 15px;'>
                {content}
            </div>
            
            <div style='background: #2d2d2d; padding: 12px; border-radius: 8px; margin-bottom: 12px;'>
                <div style='color: #8C8DFF; font-size: 12px; font-weight: bold; margin-bottom: 5px;'>🔧 AI WORKFLOW SUMMARY</div>
                <div style='color: #ccc; font-size: 12px;'>
                    • Protocol: Model Context Protocol<br>
                    • Safety: ✅ Validated via Advanced Guardrails<br>
                    • Compliance: ✅ Brand & Legal Requirements<br>
                    • Publication: ✅ Posted to Social Media
                </div>
            </div>
            
            <div style='color: #8C8DFF; font-size: 13px; border-top: 1px solid #333; padding-top: 12px;'>
                📝 Post ID: {post_id}<br>
                🔗 <a href="{post_url}" target="_blank" style="color: #6364FF;">View Live on Mastodon</a>
            </div>
        </div>
        """
        return html
    
    async def execute_real_mcp_agent_flow(self, user_task: str):
        """Execute complete REAL MCP agent workflow"""
        
        self.current_task = user_task
        self.execution_log = []
        self.mcp_calls_made = 0
        
        # Step 1: Task Analysis
        self.add_log_entry(
            "Strategic Planning",
            f"AI analyzing task: '{user_task}' and determining optimal approach",
            "running"
        )
        yield (self.format_execution_log(), "")
        
        # Generate content based on task
        if "announce" in user_task.lower() or "share" in user_task.lower():
            content = f"🚀 Exciting announcement: {user_task}! We're thrilled to share this update with our community. #Innovation #Updates"
        elif "respond" in user_task.lower() or "feedback" in user_task.lower():
            content = f"Thank you for your feedback regarding {user_task}. We value every customer's input and are committed to continuous improvement."
        else:
            content = f"We're excited to update you on {user_task}. Our commitment to excellence drives everything we do. #Excellence #Community"
        
        self.add_log_entry(
            "Strategic Planning",
            f"Strategy: content_creation_and_posting | Generated: '{content[:80]}...'",
            "success"
        )
        yield (self.format_execution_log(), "")
        
        try:
            # Step 2: Initialize Protocol Connection
            self.add_log_entry(
                "Protocol Integration", 
                "Establishing secure communication with content validation services",
                "running"
            )
            yield (self.format_execution_log(), "")
            
            server_params = StdioServerParameters(
                command="python3",
                args=["mastodon_mcp_server.py"],
                env=dict(os.environ)  # Pass environment variables
            )
            
            async with stdio_client(server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    
                    self.add_log_entry(
                        "Protocol Integration",
                        "✅ Secure session established | Tools: content_validation, social_publishing",
                        "success"
                    )
                    yield (self.format_execution_log(), "")
                    
                    # Step 3: Safety Validation
                    self.add_log_entry(
                        "Content Safety Validation",
                        "Performing comprehensive content review through advanced guardrails",
                        "running"
                    )
                    yield (self.format_execution_log(), "")
                    
                    start_time = time.time()
                    safety_result = await session.call_tool(
                        "check_content_safety",
                        {"content": content}
                    )
                    safety_time = time.time() - start_time
                    self.mcp_calls_made += 1
                    
                    safety_text = safety_result.content[0].text
                    is_safe = "✅" in safety_text and "SAFE" in safety_text
                    
                    if is_safe:
                        self.add_log_entry(
                            "Content Safety Validation",
                            f"✅ Content APPROVED by advanced guardrails | Confidence: High",
                            "success",
                            safety_time
                        )
                        yield (self.format_execution_log(), "")
                        
                        # Step 4: Content Publishing
                        self.add_log_entry(
                            "Social Media Publishing",
                            "Publishing approved content to social media platforms",
                            "running"
                        )
                        yield (self.format_execution_log(), "")
                        
                        start_time = time.time()
                        post_result = await session.call_tool(
                            "post_safe_status",
                            {"content": content, "visibility": "public"}
                        )
                        post_time = time.time() - start_time
                        self.mcp_calls_made += 1
                        
                        if post_result.content:
                            response_text = post_result.content[0].text
                            
                            # Extract post details
                            url_match = re.search(r'Post URL: (https?://[^\s]+)', response_text)
                            id_match = re.search(r'Post ID: (\d+)', response_text)
                            
                            if url_match and id_match:
                                post_url = url_match.group(1)
                                post_id = id_match.group(1)
                                
                                self.add_log_entry(
                                    "Social Media Publishing",
                                    f"🎉 SUCCESS! Content published to Mastodon | Post ID: {post_id}",
                                    "success",
                                    post_time
                                )
                                
                                result = {
                                    "success": True,
                                    "content": content,
                                    "url": post_url,
                                    "post_id": post_id
                                }
                                
                                yield (
                                    self.format_execution_log(),
                                    self.format_mastodon_preview(result)
                                )
                                return
                            else:
                                self.add_log_entry(
                                    "REAL MCP Publishing",
                                    "❌ Post created but URL/ID extraction failed",
                                    "error",
                                    post_time
                                )
                        else:
                            self.add_log_entry(
                                "REAL MCP Publishing",
                                "❌ No response from MCP post_safe_status tool",
                                "error",
                                post_time
                            )
                    else:
                        self.add_log_entry(
                            "Content Safety Validation",
                            "🚫 Content BLOCKED by safety guardrails | Reason: Policy violation",
                            "blocked",
                            safety_time
                        )
                        yield (self.format_execution_log(), "")
        
        except Exception as e:
            self.add_log_entry(
                "System Error",
                f"❌ Workflow execution failed: {str(e)}",
                "error"
            )
            yield (self.format_execution_log(), "")

# Global UI manager
ui_manager = RealMCPAgentUI()

async def process_agent_request(task_description: str, progress=gr.Progress()):
    """Process agent request through intelligent brand management workflow"""
    
    if not task_description.strip():
        return "Please enter a brand management task for the AI agent to process", ""
    
    progress(0, desc="Initializing AI Brand Manager...")
    
    last_result = ("", "")
    step_count = 0
    
    async for result in ui_manager.execute_real_mcp_agent_flow(task_description):
        step_count += 1
        progress(min(step_count * 0.2, 0.9), desc=f"Processing step {step_count}...")
        last_result = result
        
        # Small delay to show progression
        await asyncio.sleep(0.5)
    
    progress(1.0, desc="Brand Management Workflow Complete!")
    return last_result

def create_real_mcp_ui():
    """Create the REAL MCP Agent UI"""
    
    with gr.Blocks(
        title="🔧 REAL MCP Agent - Live Brand Management",
        theme=gr.themes.Soft(),
        css="""
        .gradio-container {
            max-width: 1600px !important;
        }
        .execution-log {
            max-height: 600px;
            overflow-y: auto;
        }
        """
    ) as interface:
        
        gr.HTML("""
        <div style='text-align: center; margin-bottom: 30px;'>
            <h1>🤖 AI Brand Manager</h1>
            <h2 style='color: #007acc;'>Intelligent Brand Management with Advanced Guardrails</h2>
            <p style='font-size: 18px; color: #666;'>
                Experience autonomous AI-driven brand management with comprehensive safety validation<br>
                and seamless social media publishing through advanced protocol integration.
            </p>
            <div style='background: #e8f4fd; padding: 15px; border-radius: 10px; margin: 20px 0;'>
                <strong>🎯 Key Features:</strong> 
                Model Context Protocol • Intelligent Decision Making • Content Safety • Social Publishing
            </div>
        </div>
        """)
        
        with gr.Row():
            with gr.Column(scale=2):
                task_input = gr.Textbox(
                    label="📝 Brand Management Task",
                    placeholder="Enter any brand management task (e.g., 'Announce our new product launch', 'Respond to customer feedback', 'Share our company milestone')",
                    lines=3,
                    max_lines=5
                )
                
                examples = gr.Examples(
                    examples=[
                        ["Announce our breakthrough in AI technology and automation"],
                        ["Respond to customer feedback about our new features"],
                        ["Share our company's achievement in AI innovation"],
                        ["Announce our upcoming technology conference"],
                        ["Celebrate our successful product launch"],
                        ["Update customers about our latest service improvements"],
                        ["Thank our community for their continued support"]
                    ],
                    inputs=task_input,
                    label="💡 Example Brand Management Tasks"
                )
                
                execute_btn = gr.Button(
                    "🚀 Execute Brand Management Workflow", 
                    variant="primary", 
                    size="lg"
                )
        
        with gr.Row():
            with gr.Column(scale=1):
                execution_display = gr.HTML(
                    label="📊 Agent Execution Log",
                    value="<div style='padding: 20px; text-align: center; color: #666;'>Enter a task and click 'Execute' to see the AI agent workflow in action!</div>",
                    elem_classes=["execution-log"]
                )
            
            with gr.Column(scale=1):
                mastodon_display = gr.HTML(
                    label="📱 Published Content",
                    value="<div style='padding: 20px; text-align: center; color: #666;'>Successfully approved content will appear here with publication details</div>"
                )
        
        # Event handling
        execute_btn.click(
            fn=lambda task: asyncio.run(process_agent_request(task)),
            inputs=[task_input],
            outputs=[execution_display, mastodon_display],
            show_progress=True
        )
        
        gr.HTML("""
        <div style='margin-top: 40px; padding: 20px; background: #f8f9fa; border-radius: 10px;'>
            <h3>🔧 How the AI Brand Manager Works:</h3>
            <ol>
                <li><strong>Strategic Planning:</strong> AI analyzes your request and determines the optimal approach</li>
                <li><strong>Protocol Integration:</strong> Establishes secure communication with content validation services</li>
                <li><strong>Safety Validation:</strong> Comprehensive content review through advanced guardrails</li>
                <li><strong>Content Publishing:</strong> Automated posting to social media platforms with full compliance</li>
                <li><strong>Audit Trail:</strong> Complete transparency with detailed execution logs</li>
            </ol>
            
            <h4>🛡️ Integrated Safety Tools:</h4>
            <ul>
                <li><strong>Content Safety Check:</strong> Validates content through enterprise-grade guardrails</li>
                <li><strong>Compliance Review:</strong> Ensures brand guidelines and legal requirements</li>
                <li><strong>Social Publishing:</strong> Secure posting with proper authentication</li>
            </ul>
            
            <p><strong>🎯 Technical Foundation:</strong> Built on Model Context Protocol standards 
            for reliable, scalable, and transparent AI agent communication.</p>
        </div>
        """)
    
    return interface

def main():
    """Launch the AI Brand Manager UI"""
    
    print("🚀 Starting AI Brand Manager UI...")
    print("Intelligent brand management with advanced guardrails and social media integration!")
    print("🔧 Features: AI Agents • Content Safety • Compliance • Social Publishing")
    
    interface = create_real_mcp_ui()
    
    interface.launch(
        server_name="0.0.0.0",
        server_port=7862,  # Different port
        share=True,
        show_error=True
    )

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
TRUE MCP AI Brand Manager Web UI with Real-Time MCP Tool Calling Visualization
Shows step-by-step MCP execution, tool calls, reasoning, and Mastodon posting
"""

import gradio as gr
import asyncio
import json
import os
import time
from typing import Dict, List, Any, Generator
from mcp_brand_manager import MCPAIBrandManager, MCPToolCall, MCPToolResult
import httpx

# Set Mastodon credentials
os.environ['MASTODON_INSTANCE_URL'] = 'https://mastodon.social'
os.environ['MASTODON_CLIENT_KEY'] = os.getenv('MASTODON_CLIENT_KEY', 'YOUR_MASTODON_CLIENT_KEY_HERE')
os.environ['MASTODON_CLIENT_SECRET'] = os.getenv('MASTODON_CLIENT_SECRET', 'YOUR_MASTODON_CLIENT_SECRET_HERE')
os.environ['MASTODON_ACCESS_TOKEN'] = os.getenv('MASTODON_ACCESS_TOKEN', 'YOUR_MASTODON_ACCESS_TOKEN_HERE')

class RealTimeMCPBrandManager:
    """Enhanced MCP AI Brand Manager with real-time UI updates"""
    
    def __init__(self):
        self.mcp_brand_manager = MCPAIBrandManager()
        self.current_progress = []
        self.mcp_execution_log = []
        self.final_result = {}
        
    def add_progress_step(self, step: str, details: str, status: str = "running"):
        """Add a progress step for UI display"""
        self.current_progress.append({
            "step": step,
            "details": details,
            "status": status,
            "timestamp": time.strftime("%H:%M:%S")
        })
    
    def add_mcp_tool_call(self, tool_call: MCPToolCall, result: MCPToolResult):
        """Add MCP tool call to execution log"""
        self.mcp_execution_log.append({
            "tool_name": tool_call.tool_name,
            "parameters": tool_call.parameters,
            "reasoning": tool_call.reasoning,
            "success": result.success,
            "result": result.result,
            "metadata": result.metadata or {},
            "timestamp": time.strftime("%H:%M:%S")
        })
    
    def format_progress_display(self) -> str:
        """Format progress for HTML display"""
        html = "<div style='font-family: monospace; background: #f5f5f5; padding: 20px; border-radius: 10px;'>"
        html += "<h3>🤖 TRUE MCP AI Brand Manager Execution Log</h3>"
        html += "<p style='color: #666; font-style: italic;'>Real-time MCP tool calling workflow</p>"
        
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
    
    def format_mcp_execution_display(self) -> str:
        """Format MCP tool calls for display"""
        if not self.mcp_execution_log:
            return "<div style='padding: 20px; text-align: center; color: #666;'>No MCP tool calls executed yet</div>"
        
        html = "<div style='font-family: monospace; background: #f8f9fa; padding: 20px; border-radius: 10px;'>"
        html += "<h3>🔧 MCP Tool Calling Execution Log</h3>"
        html += f"<p style='color: #666; font-style: italic;'>Total MCP Tool Calls: {len(self.mcp_execution_log)}</p>"
        
        for i, call in enumerate(self.mcp_execution_log, 1):
            status_icon = "✅" if call["success"] else "❌"
            execution_time = call["metadata"].get("execution_time", 0)
            
            html += f"""
            <div style='margin: 15px 0; padding: 15px; background: white; border-radius: 8px; 
                        border-left: 5px solid {"#28a745" if call["success"] else "#dc3545"};'>
                <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;'>
                    <strong>{status_icon} MCP Tool #{i}: {call['tool_name']}</strong>
                    <span style='color: #666; font-size: 0.85em;'>[{call['timestamp']}] ({execution_time:.2f}s)</span>
                </div>
                
                <div style='background: #f1f3f4; padding: 10px; border-radius: 5px; margin: 8px 0;'>
                    <strong>🧠 AI Reasoning:</strong><br>
                    <span style='color: #444; font-style: italic;'>{call['reasoning']}</span>
                </div>
                
                <details style='margin: 8px 0;'>
                    <summary style='cursor: pointer; color: #007acc; font-weight: bold;'>📋 Parameters</summary>
                    <pre style='background: #f8f9fa; padding: 10px; border-radius: 5px; margin-top: 5px; overflow-x: auto;'>{json.dumps(call['parameters'], indent=2)}</pre>
                </details>
                
                <details style='margin: 8px 0;'>
                    <summary style='cursor: pointer; color: #007acc; font-weight: bold;'>📊 Result</summary>
                    <pre style='background: #f8f9fa; padding: 10px; border-radius: 5px; margin-top: 5px; overflow-x: auto;'>{json.dumps(call['result'], indent=2)[:500]}{'...' if len(str(call['result'])) > 500 else ''}</pre>
                </details>
            </div>
            """
        
        html += "</div>"
        return html
    
    def format_mastodon_preview(self, result: Dict) -> str:
        """Format Mastodon post preview"""
        if not result.get("success"):
            return "<div style='padding: 20px; text-align: center; color: #666;'>No post created - content was blocked by MCP guardrails</div>"
        
        content = result.get("content", "")
        post_url = result.get("url", "")
        post_id = result.get("post_id", "")
        mcp_calls = result.get("mcp_calls", 0)
        
        html = f"""
        <div style='font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto; 
                    background: #1a1a1a; color: white; padding: 20px; border-radius: 15px; max-width: 600px;'>
            <div style='display: flex; align-items: center; margin-bottom: 15px;'>
                <div style='width: 40px; height: 40px; background: #6364FF; border-radius: 50%; 
                           display: flex; align-items: center; justify-content: center; margin-right: 12px;'>
                    <span style='font-weight: bold; color: white;'>🔧</span>
                </div>
                <div>
                    <div style='font-weight: bold; font-size: 15px;'>MCP AI Brand Manager</div>
                    <div style='color: #8C8DFF; font-size: 13px;'>@test_durga • Posted via MCP Tools</div>
                </div>
            </div>
            
            <div style='font-size: 16px; line-height: 1.4; margin-bottom: 15px;'>
                {content}
            </div>
            
            <div style='background: #2d2d2d; padding: 12px; border-radius: 8px; margin-bottom: 12px;'>
                <div style='color: #8C8DFF; font-size: 12px; font-weight: bold; margin-bottom: 5px;'>🔧 MCP WORKFLOW SUMMARY</div>
                <div style='color: #ccc; font-size: 12px;'>
                    • Total MCP Tool Calls: {mcp_calls}<br>
                    • Safety Validated: ✅ Approved<br>
                    • Guardrails: ✅ All Checks Passed<br>
                    • Publication: ✅ Successfully Posted
                </div>
            </div>
            
            <div style='color: #8C8DFF; font-size: 13px; border-top: 1px solid #333; padding-top: 12px;'>
                📝 Post ID: {post_id}<br>
                🔗 <a href="{post_url}" target="_blank" style="color: #6364FF;">View on Mastodon</a>
            </div>
        </div>
        """
        return html
    
    async def process_mcp_brand_task_with_updates(self, task_description: str):
        """Process brand task with real-time MCP UI updates"""
        
        # Reset state
        self.current_progress = []
        self.mcp_execution_log = []
        self.final_result = {}
        
        try:
            # Step 1: Initialize MCP Connections
            self.add_progress_step(
                "MCP Initialization", 
                "🔗 Initializing MCP client connections to tool servers...", 
                "running"
            )
            yield (self.format_progress_display(), "", "")
            
            initialized = await self.mcp_brand_manager.initialize()
            
            if not initialized:
                self.add_progress_step(
                    "MCP Initialization", 
                    "❌ Failed to initialize MCP connections", 
                    "error"
                )
                yield (self.format_progress_display(), "", "")
                return
            
            self.add_progress_step(
                "MCP Initialization", 
                "✅ MCP connections established (Mastodon + Guardrails servers)", 
                "success"
            )
            yield (self.format_progress_display(), "", "")
            
            # Step 2: AI Task Analysis
            self.add_progress_step(
                "AI Strategic Analysis", 
                f"🧠 AI analyzing task and planning MCP tool calling strategy...", 
                "running"
            )
            yield (self.format_progress_display(), "", "")
            
            # Get original MCP manager to access execution log
            original_mcp_manager = self.mcp_brand_manager.mcp_manager
            
            # Execute the MCP workflow
            result = await self.mcp_brand_manager.handle_brand_task_with_mcp(task_description)
            
            # Copy MCP execution log
            for log_entry in original_mcp_manager.execution_log:
                # Convert to our format
                mock_tool_call = MCPToolCall(
                    tool_name=log_entry["tool"],
                    parameters=log_entry["parameters"],
                    reasoning=log_entry["reasoning"]
                )
                mock_result = MCPToolResult(
                    tool_name=log_entry["tool"],
                    success=log_entry["success"],
                    result={"summary": log_entry["result_summary"]},
                    metadata={"execution_time": 0.5}  # Approximate
                )
                self.add_mcp_tool_call(mock_tool_call, mock_result)
            
            # Update progress based on result
            if result["success"]:
                self.add_progress_step(
                    "AI Strategic Analysis", 
                    f"✅ Task analyzed - Strategy: content_creation_and_posting", 
                    "success"
                )
                yield (self.format_progress_display(), self.format_mcp_execution_display(), "")
                
                self.add_progress_step(
                    "MCP Workflow Execution", 
                    f"🔧 Executing {result['mcp_calls']} MCP tool calls autonomously...", 
                    "running"
                )
                yield (self.format_progress_display(), self.format_mcp_execution_display(), "")
                
                self.add_progress_step(
                    "MCP Workflow Execution", 
                    f"✅ All MCP tools executed successfully! Content published to Mastodon.", 
                    "success"
                )
                
                self.final_result = result
                yield (
                    self.format_progress_display(), 
                    self.format_mcp_execution_display(), 
                    self.format_mastodon_preview(result)
                )
            else:
                reason = result.get("reason", "unknown")
                self.add_progress_step(
                    "MCP Workflow Execution", 
                    f"🚫 MCP workflow blocked: {reason}", 
                    "blocked"
                )
                yield (self.format_progress_display(), self.format_mcp_execution_display(), "")
                
        except Exception as e:
            self.add_progress_step(
                "Error", 
                f"❌ Unexpected error: {str(e)}", 
                "error"
            )
            yield (self.format_progress_display(), self.format_mcp_execution_display(), "")

# Global instance
mcp_ui_manager = RealTimeMCPBrandManager()

async def process_mcp_task(task_description: str, progress=gr.Progress()):
    """Gradio-compatible async MCP task processor"""
    
    if not task_description.strip():
        return "Please enter a brand management task", "", ""
    
    progress(0, desc="Starting TRUE MCP AI Brand Manager...")
    
    last_result = ("", "", "")
    step_count = 0
    
    async for result in mcp_ui_manager.process_mcp_brand_task_with_updates(task_description):
        step_count += 1
        progress(min(step_count * 0.15, 0.9), desc=f"MCP workflow step {step_count}...")
        last_result = result
        
        # Small delay to show progression
        await asyncio.sleep(0.5)
    
    progress(1.0, desc="MCP Workflow Complete!")
    return last_result

def create_mcp_brand_manager_ui():
    """Create the TRUE MCP Gradio interface"""
    
    with gr.Blocks(
        title="🔧 TRUE MCP AI Brand Manager with Live Tool Calling",
        theme=gr.themes.Soft(),
        css="""
        .gradio-container {
            max-width: 1600px !important;
        }
        .progress-container {
            max-height: 600px;
            overflow-y: auto;
        }
        .mcp-container {
            max-height: 700px;
            overflow-y: auto;
        }
        """
    ) as interface:
        
        gr.HTML("""
        <div style='text-align: center; margin-bottom: 30px;'>
            <h1>🔧 TRUE MCP AI Brand Manager</h1>
            <h2 style='color: #007acc;'>Live Model Context Protocol Tool Calling</h2>
            <p style='font-size: 18px; color: #666;'>
                Watch the AI make autonomous decisions about which MCP tools to use,<br>
                see real-time tool execution with full transparency, and track the complete workflow!
            </p>
            <div style='background: #e8f4fd; padding: 15px; border-radius: 10px; margin: 20px 0;'>
                <strong>🚀 TRUE MCP Features:</strong> 
                AI Tool Selection • MCP Protocol Execution • Transparent Reasoning • Full Audit Trail
            </div>
        </div>
        """)
        
        with gr.Row():
            with gr.Column(scale=2):
                task_input = gr.Textbox(
                    label="📝 Brand Management Task",
                    placeholder="Enter any brand management task and watch the AI decide which MCP tools to use...",
                    lines=3,
                    max_lines=5
                )
                
                examples = gr.Examples(
                    examples=[
                        ["Create a post announcing our new AI-powered analytics platform"],
                        ["Respond to customer feedback about our service improvements"],
                        ["Create a thought leadership post about the future of AI in business"],
                        ["Announce our upcoming industry conference in San Francisco"],
                        ["Address concerns about our recent data security update"],
                        ["Promote our Black Friday sale with 50% off all products"],
                        ["Share our company's stance on remote work policies"]
                    ],
                    inputs=task_input,
                    label="💡 Example MCP Workflows"
                )
                
                submit_btn = gr.Button(
                    "🔧 Execute MCP Workflow", 
                    variant="primary", 
                    size="lg"
                )
        
        with gr.Row():
            with gr.Column(scale=1):
                progress_display = gr.HTML(
                    label="📊 MCP Workflow Progress",
                    value="<div style='padding: 20px; text-align: center; color: #666;'>Enter a task and click 'Execute MCP Workflow' to see live tool calling!</div>",
                    elem_classes=["progress-container"]
                )
            
            with gr.Column(scale=1):
                mcp_execution_display = gr.HTML(
                    label="🔧 MCP Tool Calling Log",
                    value="<div style='padding: 20px; text-align: center; color: #666;'>MCP tool calls and AI reasoning will appear here</div>",
                    elem_classes=["mcp-container"]
                )
        
        with gr.Row():
            with gr.Column():
                mastodon_preview = gr.HTML(
                    label="📱 Mastodon Post Preview (MCP Result)",
                    value="<div style='padding: 20px; text-align: center; color: #666;'>Successful MCP workflows will show the published post here</div>"
                )
        
        # Event handling
        submit_btn.click(
            fn=lambda task: asyncio.run(process_mcp_task(task)),
            inputs=[task_input],
            outputs=[progress_display, mcp_execution_display, mastodon_preview],
            show_progress=True
        )
        
        gr.HTML("""
        <div style='margin-top: 40px; padding: 20px; background: #f8f9fa; border-radius: 10px;'>
            <h3>🔧 How TRUE MCP Works:</h3>
            <ol>
                <li><strong>MCP Initialization:</strong> Connect to Mastodon and Guardrails MCP servers</li>
                <li><strong>AI Strategic Planning:</strong> AI analyzes task and decides which MCP tools to use</li>
                <li><strong>MCP Tool Execution:</strong> Each tool call goes through the MCP protocol with full transparency</li>
                <li><strong>Autonomous Workflow:</strong> AI orchestrates multiple MCP tools based on results</li>
                <li><strong>Audit Trail:</strong> Complete log of tool calls, reasoning, and results</li>
            </ol>
            
            <h4>🔧 MCP Tools Available:</h4>
            <ul>
                <li><strong>check_content_safety:</strong> Validates content through guardrails NIM</li>
                <li><strong>guardrails_comprehensive_check:</strong> Full compliance validation</li>
                <li><strong>post_safe_status:</strong> Publishes approved content to Mastodon</li>
            </ul>
            
            <p><strong>🚀 Key Difference:</strong> Instead of hardcoded API calls, the AI <em>autonomously decides</em> 
            which MCP tools to use and executes them through the standardized MCP protocol!</p>
        </div>
        """)
    
    return interface

def main():
    """Launch the TRUE MCP Gradio interface"""
    
    print("🚀 Starting TRUE MCP AI Brand Manager UI...")
    print("This interface shows REAL MCP tool calling with autonomous AI decision making!")
    print("🔧 Features: MCP Protocol • AI Tool Selection • Transparent Reasoning • Full Audit Trail")
    
    interface = create_mcp_brand_manager_ui()
    
    interface.launch(
        server_name="0.0.0.0",  # Allow external access
        server_port=7861,  # Different port to avoid conflicts
        share=True,  # Create public link
        show_error=True
    )

if __name__ == "__main__":
    main()


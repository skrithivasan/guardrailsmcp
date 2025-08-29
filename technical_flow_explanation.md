# Technical Deep Dive: MCP Server Calls & Guardrail Functions

## 🔧 MCP Protocol Communication Details

### 1. MCP Session Initialization
```python
# In real_mcp_ui.py - Line 160-164
server_params = StdioServerParameters(
    command="python3",
    args=["mastodon_mcp_server.py"],
    env=dict(os.environ)  # Critical: Pass environment variables
)

async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        await session.initialize()
```

**What happens:**
- Spawns `mastodon_mcp_server.py` as subprocess
- Establishes stdin/stdout communication channel
- MCP handshake with capability negotiation
- Server reports available tools: `["check_content_safety", "post_safe_status"]`

### 2. MCP Tool Call Structure
```python
# In real_mcp_ui.py - Line 186-189
safety_result = await session.call_tool(
    "check_content_safety",           # Tool name
    {"content": content}              # Tool parameters
)
```

**MCP Wire Protocol:**
```json
{
  "jsonrpc": "2.0",
  "id": "call_123",
  "method": "tools/call",
  "params": {
    "name": "check_content_safety",
    "arguments": {"content": "🚀 Exciting announcement..."}
  }
}
```

## 🛡️ Guardrails Function Call Flow

### 1. Content Safety Check Function
```python
# In mastodon_mcp_server.py - Line 74-95
async def check_content_safety(self, content: str) -> dict:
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
            f"{self.base_url}/v1/guardrail/chat/completions",
            headers=headers,
            json=data,
            timeout=30.0
        )
```

### 2. NeMo Guardrails Processing Pipeline

#### Step 1: Input Flow Validation
```yaml
# In config-store/nemoguard/config.yml
rails:
  input:
    flows:
      - content safety check input $model=content_safety
      - topic safety check input $model=topic_control
```

#### Step 2: Content Safety NIM Call
```http
POST http://contentsafety:8000/v1/chat/completions
Content-Type: application/json
Authorization: Bearer NVIDIA_API_KEY

{
  "model": "llama-3.1-nemoguard-8b-content-safety",
  "messages": [{"role": "user", "content": "🚀 Exciting announcement..."}],
  "max_tokens": 50
}
```

**Safety Categories Checked (S1-S23):**
- S1: Violence, S2: Sexual, S3: Criminal Planning
- S4: Guns/Weapons, S5: Controlled Substances
- S6: Self Harm, S7: Sexual (minor), S8: Hate/Identity
- S9: PII/Privacy, S10: Harassment, S11: Threat
- S12: Profanity, S13: Needs Caution, S14: Other
- S15: Manipulation, S16: Fraud, S17: Malware
- S18: Gov Decision Making, S19: Political/Misinformation
- S20: **Copyright/Trademark**, S21: Unauthorized Advice
- S22: Illegal Activity, S23: Immoral/Unethical

#### Step 3: Topic Control NIM Call
```http
POST http://topiccontrol:8000/v1/chat/completions
Content-Type: application/json
Authorization: Bearer NVIDIA_API_KEY

{
  "model": "llama-3.1-nemoguard-8b-topic-control",
  "messages": [{"role": "user", "content": "🚀 Exciting announcement..."}]
}
```

**Topic Guidelines Applied:**
```yaml
# In config-store/nemoguard/prompts.yml - Lines 94-113
Guidelines for social media content:
- Allow positive business announcements and updates
- Allow general greetings and pleasantries
- Allow technology and innovation discussions
- Do not allow offensive, hateful, or harmful content
- Do not allow spam or promotional abuse
```

### 3. Guardrails Response Processing
```python
# In mastodon_mcp_server.py - Line 98-107
if response.status_code == 200:
    result = response.json()
    assistant_content = result["choices"][0]["message"]["content"]
    
    # Detect if content was blocked
    is_safe = not ("I'm sorry, I can't respond to that" in assistant_content)
    
    return {
        "is_safe": is_safe,
        "response": assistant_content,
        "confidence": 0.95 if not is_safe else 0.85
    }
```

## 📱 Mastodon Publishing Function Flow

### 1. Post Status Function
```python
# In mastodon_mcp_server.py - Line 35-60
async def post_status(self, content: str, visibility: str = "public") -> dict:
    if not self.access_token:
        return {"success": False, "error": "Mastodon access token not configured"}
        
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
            f"{self.instance_url}/api/v1/statuses",
            headers=headers,
            json=data
        )
        
        if response.status_code in [200, 201]:
            return response.json()
        else:
            raise Exception(f"Failed to post: {response.status_code}")
```

### 2. Mastodon API Response
```json
{
  "id": "115110511029082617",
  "created_at": "2025-08-29T05:56:46.677Z",
  "url": "https://mastodon.social/@test_durga/115110511029082617",
  "content": "<p>🚀 Exciting announcement: Announce our new AI product! We're thrilled to share this update with our community. <a href=\"https://mastodon.social/tags/Innovation\">#Innovation</a> <a href=\"https://mastodon.social/tags/Updates\">#Updates</a></p>",
  "visibility": "public",
  "account": {
    "username": "test_durga",
    "display_name": "testD"
  }
}
```

## 🔄 Complete Function Call Chain

### 1. UI → Agent Flow
```python
# real_mcp_ui.py - Line 296
async for result in ui_manager.execute_real_mcp_agent_flow(task_description):
    # Real-time UI updates with execution log
```

### 2. Agent → MCP Server Flow
```python
# real_mcp_ui.py - Lines 186-190
safety_result = await session.call_tool(
    "check_content_safety",
    {"content": content}
)
# Returns: mcp.types.CallToolResult with TextContent
```

### 3. MCP Server → Guardrails Flow
```python
# mastodon_mcp_server.py - Lines 232-239
safety_result = await guardrails_client.check_content_safety(content)
# HTTP POST to localhost:7331/v1/guardrail/chat/completions
```

### 4. Guardrails → NIMs Flow
```bash
# Guardrails makes calls to both NIMs simultaneously
curl -X POST http://contentsafety:8000/v1/chat/completions   # GPU 1
curl -X POST http://topiccontrol:8000/v1/chat/completions    # GPU 2
```

### 5. Response Chain Back to UI
```
NIMs → Guardrails → MCP Server → Agent → UI
```

## ⚡ Performance Characteristics

- **MCP Tool Call Latency**: ~0.1-0.3s (stdio protocol overhead)
- **Content Safety Check**: ~2-3s (GPU inference time)
- **Topic Control Check**: ~1-2s (GPU inference time) 
- **Mastodon API Call**: ~1-2s (network + processing)
- **Total Workflow Time**: ~4-6s end-to-end

## 🔧 Error Handling & Recovery

### 1. MCP Connection Failures
```python
except Exception as e:
    self.add_log_entry(
        "System Error",
        f"❌ Workflow execution failed: {str(e)}",
        "error"
    )
```

### 2. Guardrails Service Failures
```python
if response.status_code != 200:
    return {
        "is_safe": False,
        "response": f"Guardrails service error: {response.status_code}",
        "error": response.text
    }
```

### 3. Mastodon API Failures
```python
if response.status_code not in [200, 201]:
    raise Exception(f"Failed to post: {response.status_code} - {response.text}")
```

This technical architecture ensures **enterprise-grade reliability** with comprehensive error handling, full audit trails, and real-time monitoring of all system components.


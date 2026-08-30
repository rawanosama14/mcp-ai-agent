#!/usr/bin/env python3
"""
Minimal MCP AI Agent with embedded testing UI using Groq.
✅ FIXED: Updated to use openai/gpt-oss-120b (current active model)
"""

import json
import os
import subprocess
import sys
import psutil
from datetime import datetime
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uvicorn

# Ensure core dependencies are available
try:
    from langchain_groq import ChatGroq
    from langchain_core.tools import tool
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
except ImportError:
    print("Installing required packages...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "langchain-groq", "langchain-core", "psutil", "fastapi", "uvicorn", "-q"])
    from langchain_groq import ChatGroq
    from langchain_core.tools import tool
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    from langchain_core.messages import HumanMessage, AIMessage, ToolMessage


# ============================================================================
# Tools Definition
# ============================================================================

@tool
def analyze_text(text: str) -> dict:
    """Analyze text: word count, character count, and sentiment indicators."""
    words = text.split()
    word_count = len(words)
    char_count = len(text)
    
    positive_words = {"good", "great", "excellent", "amazing", "happy", "love", "like"}
    negative_words = {"bad", "terrible", "awful", "hate", "sad", "poor", "ugly"}
    
    positive_count = sum(1 for word in words if word.lower() in positive_words)
    negative_count = sum(1 for word in words if word.lower() in negative_words)
    
    return {
        "word_count": word_count,
        "char_count": char_count,
        "positive_words": positive_count,
        "negative_words": negative_count,
        "sentiment": "positive" if positive_count > negative_count else ("negative" if negative_count < positive_count else "neutral")
    }

@tool
def get_system_info() -> dict:
    """Get current system metrics: CPU, memory, uptime."""
    cpu_percent = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory()
    boot_time = datetime.fromtimestamp(psutil.boot_time())
    uptime = datetime.now() - boot_time
    
    return {
        "cpu_usage_percent": round(cpu_percent, 2),
        "memory_usage_percent": round(mem.percent, 2),
        "memory_available_gb": round(mem.available / (1024**3), 2),
        "uptime_hours": round(uptime.total_seconds() / 3600, 2),
        "timestamp": datetime.now().isoformat()
    }

TOOLS = [analyze_text, get_system_info]
TOOL_MAP = {t.name: t for t in TOOLS}


# ============================================================================
# Agent Runner (Groq Tool Calling)
# ============================================================================

class SimpleAgentRunner:
    def __init__(self):
        # تم تضمين مفتاح الـ API مباشرة هنا لضمان عمله بدون مشاكل
        api_key = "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"
        
        if not api_key:
            print("⚠️ Warning: GROQ_API_KEY is not set. Agent will not be functional.")
            self.llm = None
        else:
            self.llm = ChatGroq(
                model="openai/gpt-oss-120b",  # ✅ CURRENT ACTIVE MODEL
                temperature=0,
                api_key=api_key
            )
            self.llm_with_tools = self.llm.bind_tools(TOOLS)

    def run(self, query: str):
        if not self.llm:
            raise ValueError("Groq API key is not configured.")
        
        messages = [HumanMessage(content=query)]
        response = self.llm_with_tools.invoke(messages)
        messages.append(response)
        
        tool_calls_log = []
        
        while response.tool_calls:
            for tool_call in response.tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call["args"]
                tool_id = tool_call["id"]
                
                print(f"🔧 Executing tool: {tool_name} with args: {tool_args}")
                
                if tool_name in TOOL_MAP:
                    tool_result = TOOL_MAP[tool_name].invoke(tool_args)
                else:
                    tool_result = f"Error: Tool {tool_name} not found."
                
                tool_calls_log.append({
                    "tool": tool_name,
                    "input": tool_args,
                    "output": str(tool_result)
                })
                
                messages.append(ToolMessage(content=json.dumps(tool_result), tool_call_id=tool_id))
            
            response = self.llm_with_tools.invoke(messages)
            messages.append(response)
            
            if not response.tool_calls:
                break
                
        return {
            "output": response.content,
            "tool_calls": tool_calls_log
        }


# ============================================================================
# FastAPI App & UI
# ============================================================================

app = FastAPI(title="MCP AI Agent - Groq")
agent_runner = None

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    response: str
    tool_calls: list


@app.on_event("startup")
async def startup():
    global agent_runner
    agent_runner = SimpleAgentRunner()
    print("✅ MCP Agent (Groq - openai/gpt-oss-120b) initialized successfully")


@app.post("/api/query", response_model=QueryResponse)
async def handle_query(req: QueryRequest):
    if not agent_runner or not agent_runner.llm:
        raise HTTPException(
            status_code=503, 
            detail="Agent not initialized."
        )
    
    try:
        result = agent_runner.run(req.query)
        return QueryResponse(response=result["output"], tool_calls=result["tool_calls"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@app.get("/api/tools")
async def get_tools():
    return {
        "tools": [
            {
                "name": t.name,
                "description": t.description,
                "input_schema": t.args_schema.schema() if t.args_schema else {}
            } for t in TOOLS
        ]
    }


@app.get("/", response_class=HTMLResponse)
async def root():
    return HTML_TEMPLATE


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MCP AI Agent (Groq)</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        :root {
            --bg-primary: #0f1419; --bg-secondary: #161b22; --bg-tertiary: #1c2128;
            --text-primary: #e6edf3; --text-secondary: #8b949e; --accent: #f97316;
            --accent-dark: #c2410c; --border: #30363d; --success: #3fb950;
        }
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; background-color: var(--bg-primary); color: var(--text-primary); height: 100vh; overflow: hidden; }
        .container { display: flex; height: 100vh; }
        .sidebar { width: 280px; background-color: var(--bg-secondary); border-right: 1px solid var(--border); display: flex; flex-direction: column; overflow-y: auto; }
        .sidebar-header { padding: 16px; border-bottom: 1px solid var(--border); font-weight: 600; font-size: 14px; text-transform: uppercase; color: var(--text-secondary); }
        .sidebar-content { flex: 1; padding: 12px; }
        .tool-item { padding: 12px; margin-bottom: 8px; background-color: var(--bg-tertiary); border: 1px solid var(--border); border-radius: 6px; font-size: 13px; }
        .tool-name { font-weight: 600; color: var(--accent); margin-bottom: 4px; }
        .tool-description { color: var(--text-secondary); font-size: 12px; line-height: 1.4; }
        .status-badge { display: inline-block; padding: 2px 8px; background-color: var(--success); color: #fff; border-radius: 3px; font-size: 11px; font-weight: 600; margin-top: 8px; }
        .main { flex: 1; display: flex; flex-direction: column; }
        .header { padding: 16px 24px; border-bottom: 1px solid var(--border); background-color: var(--bg-secondary); }
        .header h1 { font-size: 18px; font-weight: 600; }
        .chat-area { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
        .messages { flex: 1; overflow-y: auto; padding: 16px; display: flex; flex-direction: column; gap: 12px; }
        .message { display: flex; gap: 8px; }
        .message.user { justify-content: flex-end; }
        .message-content { max-width: 70%; padding: 10px 14px; border-radius: 6px; font-size: 14px; line-height: 1.5; }
        .message.user .message-content { background-color: var(--accent-dark); color: #fff; }
        .message.assistant .message-content { background-color: var(--bg-tertiary); border: 1px solid var(--border); color: var(--text-primary); }
        .tool-call { background-color: var(--bg-tertiary); border-left: 3px solid var(--accent); padding: 10px 12px; margin: 8px 0; border-radius: 4px; font-size: 12px; }
        .tool-call-name { font-weight: 600; color: var(--accent); margin-bottom: 4px; }
        .tool-call-result { color: var(--text-secondary); font-family: monospace; white-space: pre-wrap; word-break: break-all; }
        .input-area { padding: 16px; border-top: 1px solid var(--border); background-color: var(--bg-secondary); }
        .input-wrapper { display: flex; gap: 8px; }
        input[type="text"] { flex: 1; background-color: var(--bg-tertiary); border: 1px solid var(--border); color: var(--text-primary); padding: 10px 12px; border-radius: 6px; font-size: 14px; }
        input[type="text"]:focus { outline: none; border-color: var(--accent); }
        button { background-color: var(--accent); color: #fff; border: none; padding: 10px 16px; border-radius: 6px; cursor: pointer; font-size: 14px; font-weight: 500; }
        button:hover { background-color: #c2410c; }
        button:disabled { opacity: 0.5; cursor: not-allowed; }
        .error { color: #f85149; background-color: rgba(248, 81, 73, 0.1); border: 1px solid rgba(248, 81, 73, 0.3); padding: 10px 14px; border-radius: 6px; }
        .model-info { font-size: 11px; color: var(--text-secondary); margin-top: 2px; font-weight: 500; }
    </style>
</head>
<body>
    <div class="container">
        <div class="sidebar">
            <div class="sidebar-header">Available Tools</div>
            <div class="sidebar-content" id="tools-list"><p style="color: var(--text-secondary); font-size: 12px;">Loading tools...</p></div>
        </div>
        <div class="main">
            <div class="header">
                <h1>⚡ MCP AI Agent (Groq)</h1>
                <p style="color: var(--text-secondary); font-size: 12px; margin-top: 4px;">Powered by GPT-OSS 120B via Groq</p>
                <p class="model-info">✅ Using openai/gpt-oss-120b</p>
            </div>
            <div class="chat-area">
                <div class="messages" id="messages"></div>
                <div class="input-area">
                    <div class="input-wrapper">
                        <input type="text" id="query-input" placeholder="Ask me something or test a tool..." autocomplete="off"/>
                        <button id="send-btn" onclick="sendQuery()">Send</button>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script>
        const messagesDiv = document.getElementById('messages');
        const queryInput = document.getElementById('query-input');
        const sendBtn = document.getElementById('send-btn');
        const toolsList = document.getElementById('tools-list');
        
        async function loadTools() {
            try {
                const res = await fetch('/api/tools');
                const data = await res.json();
                toolsList.innerHTML = data.tools.map(t => `
                    <div class="tool-item">
                        <div class="tool-name">${t.name}</div>
                        <div class="tool-description">${t.description}</div>
                        <div class="status-badge">Ready</div>
                    </div>
                `).join('');
            } catch (err) { toolsList.innerHTML = '<p style="color: #f85149; font-size: 12px;">Failed to load tools</p>'; }
        }
        
        async function sendQuery() {
            const query = queryInput.value.trim();
            if (!query) return;
            addMessage(query, 'user');
            queryInput.value = '';
            sendBtn.disabled = true;
            try {
                await useFetchQuery(query);
            } catch (err) {
                addMessage(`Error: ${err.message}`, 'error');
            } finally {
                sendBtn.disabled = false;
                queryInput.focus();
            }
        }

        async function useFetchQuery(query) {
            const res = await fetch('/api/query', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query })
            });
            if (!res.ok) {
                const error = await res.json();
                addMessage(`Error: ${error.detail}`, 'error');
                return;
            }
            const data = await res.json();
            if (data.tool_calls && data.tool_calls.length > 0) {
                data.tool_calls.forEach(call => {
                    const toolHtml = `
                        <div class="tool-call">
                            <div class="tool-call-name">🔧 ${call.tool}</div>
                            <div class="tool-call-result"><strong>Input:</strong> ${JSON.stringify(call.input, null, 2)}\n<strong>Output:</strong> ${call.output}</div>
                        </div>
                    `;
                    addMessage(toolHtml, 'assistant-html');
                });
            }
            addMessage(data.response, 'assistant');
        }
        
        function addMessage(text, type) {
            const msgDiv = document.createElement('div');
            msgDiv.className = `message ${type}`;
            if (type === 'assistant-html') {
                msgDiv.innerHTML = text;
            } else if (type === 'error') {
                msgDiv.innerHTML = `<div class="message-content error">${text}</div>`;
            } else {
                const contentDiv = document.createElement('div');
                contentDiv.className = 'message-content';
                contentDiv.textContent = text;
                msgDiv.appendChild(contentDiv);
            }
            messagesDiv.appendChild(msgDiv);
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
        }
        
        queryInput.addEventListener('keypress', (e) => { if (e.key === 'Enter') sendQuery(); });
        loadTools();
        queryInput.focus();
    </script>
</body>
</html>
"""

if __name__ == "__main__":
    print("🚀 Starting Groq MCP AI Agent...")
    print("📍 Open http://127.0.0.1:8000 in your browser")
    print("✅ Using: openai/gpt-oss-120b (current active model)\n")
    uvicorn.run(app, host="127.0.0.1", port=8000)
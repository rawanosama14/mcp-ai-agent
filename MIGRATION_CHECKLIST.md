# ⚡ Quick Migration Checklist (5 Minutes)

## The One-Line Fix

Change this:
```python
self.llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0, api_key=api_key)
```

To this:
```python
self.llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0, api_key=api_key)
```

---

## Checklist

### ✅ Step 1: Update Your Code (30 seconds)
- [ ] Open `server.py`
- [ ] Find the line with `model="llama-3.3-70b-versatile"`
- [ ] Replace with `model="openai/gpt-oss-120b"`
- [ ] Save file

### ✅ Step 2: Verify API Key (30 seconds)
- [ ] Get your key from https://console.groq.com/keys
- [ ] Set environment variable:
  ```bash
  export GROQ_API_KEY="gsk_..."
  ```

### ✅ Step 3: Run Updated Server (1 minute)
```bash
# Install dependencies if not already done
pip install langchain-groq langchain-core fastapi uvicorn psutil -q

# Run the fixed server
python server_fixed.py
```

### ✅ Step 4: Test It Works (2 minutes)
- [ ] Open http://localhost:8000
- [ ] Send message: `"Analyze this text: I love Python and AI!"`
- [ ] Check if tool call appears ✓
- [ ] Send message: `"Check system info"`
- [ ] Verify system metrics appear ✓

### ✅ Step 5: Verify in Logs
You should see:
```
✅ MCP Agent (Groq - openai/gpt-oss-120b) initialized successfully
```

---

## Model Comparison

**Choosing which model to use:**

### `openai/gpt-oss-120b` ⭐ Recommended
```
✅ Best performance
✅ Best for tool calling
✅ Handles complex reasoning
✅ 120B parameters
❌ Slightly higher cost
❌ Slightly slower
```

### `openai/gpt-oss-20b` Lightweight
```
✅ Lower cost (50% cheaper)
✅ Faster responses
✅ Still supports tools
✅ 20B parameters
❌ May miss complex patterns
```

**For MCP agents → use `openai/gpt-oss-120b`** ✅

---

## Quick Copy-Paste Fix

If you want to update your code immediately:

```python
# ❌ OLD CODE (Line ~40-45 in your server.py)
self.llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0, api_key=api_key)

# ✅ NEW CODE
self.llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0, api_key=api_key)
```

---

## What If It Still Doesn't Work?

1. **Check API key:**
   ```bash
   echo $GROQ_API_KEY
   ```
   Should show your key, not empty.

2. **Try lightweight model:**
   ```python
   model="openai/gpt-oss-20b"  # If 120b times out
   ```

3. **Lower temperature for tools:**
   ```python
   temperature=0  # Already set, good for tool calling
   ```

4. **Check internet connection:**
   ```bash
   ping api.groq.com
   ```

5. **Check Groq status:**
   Visit https://status.groq.com/

---

## Deprecated Models Timeline

- **June 17, 2026:** Groq deprecated `llama-3.3-70b-versatile` and `llama-3.1-8b-instant`
- **Recommended replacement:** `openai/gpt-oss-120b` or `openai/gpt-oss-20b`
- **Current date:** August 22, 2026
- **Old models status:** ❌ No longer available

---

## Files You Have

| File | Purpose |
|------|---------|
| `server_fixed.py` | ✅ Ready-to-run version with fix applied |
| `FIX_GUIDE.md` | 📖 Detailed explanation & troubleshooting |
| `MIGRATION_CHECKLIST.md` | 🚀 This file - quick reference |
| `README.md` | 📚 Original setup guide |

---

## Success Indicators

✅ When working correctly:
```
GET http://127.0.0.1:8000/ HTTP/1.1" 200 OK
POST http://127.0.0.1:8000/api/query HTTP/1.1" 200 OK
🔧 Executing tool: analyze_text with args: {'text': '...'}
Response: {"response": "...", "tool_calls": [...]}
```

❌ When NOT working:
```
"code": "model_not_found"  ← Old model error
"error": "API key is missing"  ← No GROQ_API_KEY set
"Connection refused"  ← Server not running
```

---

## Need Help?

- **Groq Docs:** https://console.groq.com/docs/
- **Deprecated Models:** https://console.groq.com/docs/deprecations
- **Community:** https://community.groq.com
- **FIX_GUIDE.md** in this folder has detailed troubleshooting

---

## Summary

```
OLD:  model="llama-3.3-70b-versatile"
NEW:  model="openai/gpt-oss-120b"
TIME: ~5 minutes to fix
RISK: ✅ Low - just a model name change
TEST: http://localhost:8000
```

**You're all set!** 🎉

# 🚀 Groq API Setup Guide

## Why Groq?

Groq gives you **FREE** access to:
- **Llama-3-70B** (better than Llama-3-8B!)
- **2-3 second response time** (vs 2-5 minutes on CPU)
- **14,400 requests/day FREE** (plenty for your app)
- **No credit card required**

---

## Step 1: Get Your Free API Key

1. **Visit:** https://console.groq.com/keys

2. **Sign up** (free, takes 1 minute)
   - Use Google/GitHub login
   - No credit card needed

3. **Create API Key:**
   - Click "Create API Key"
   - Name it: "Resume Changer"
   - Copy the key (starts with `gsk_...`)

---

## Step 2: Configure Your App

### Option A: Environment Variable (Recommended)

```bash
# Add to your shell profile (~/.bashrc or ~/.zshrc)
export GROQ_API_KEY='gsk_your_key_here'

# Or set temporarily
export GROQ_API_KEY='gsk_your_key_here'

# Restart server
cd /home/suregowtham/Documents/demo/resume-changer
./run.sh restart
```

### Option B: .env File

```bash
cd /home/suregowtham/Documents/demo/resume-changer

# Create .env file
echo "GROQ_API_KEY=gsk_your_key_here" > .env

# Install python-dotenv (if not already)
./venv/bin/pip install python-dotenv

# Restart server
./run.sh restart
```

---

## Step 3: Test It Works

```bash
# Test Groq API
python3 << 'EOF'
import os
os.environ['GROQ_API_KEY'] = 'gsk_your_key_here'
from groq_llm_integration import GroqLLMRewriter

rewriter = GroqLLMRewriter()
print(f"API Available: {rewriter.available}")
print(f"Testing connection: {rewriter.test_connection()}")
EOF
```

Expected output:
```
✅ Groq API ready (Llama-3-70B)
API Available: True
Testing connection: True
```

---

## Step 4: Use in Your App

Once configured, the app will automatically:
1. Use Groq API for LLM rewriting (fast, high quality)
2. Fall back to local template-based if API unavailable
3. Show which method was used in results

---

## Free Tier Limits

| Feature | Free Tier |
|---------|-----------|
| Requests/day | 14,400 |
| Requests/minute | 30 |
| Tokens/request | 6,000 |
| Models | Llama-3-70B, Mixtral-8x7B, Gemma-7B |

**For your use case:**
- 1 resume = 1 request
- ~500-1500 tokens per resume
- **You can process ~14,000 resumes/day FREE!**

---

## Alternative: Without Groq API

If you don't want to use Groq, the app will:
1. Use template-based optimization (already works well)
2. Try to load small local LLM (flan-t5-small, 300MB)
3. Still produce good results, just not as polished

---

## Troubleshooting

### "API key not set"
```bash
# Check if key is set
echo $GROQ_API_KEY

# If empty, set it
export GROQ_API_KEY='your-key-here'
```

### "API call failed"
- Check internet connection
- Verify API key is correct
- Check if you hit rate limit (30 requests/min)

### "Rate limit exceeded"
- Free tier: 30 requests/minute
- Wait 1 minute or upgrade to paid tier

---

## Cost Comparison

| Solution | Cost/Resume | Speed | Quality |
|----------|-------------|-------|---------|
| **Groq API (Free)** | $0 | 2-3s | Excellent |
| Local Llama-3-8B | $0 | 2-5 min | Good |
| OpenAI GPT-4 | $0.03 | 3-5s | Excellent |
| Template-based | $0 | 1s | Good |

**Winner:** Groq (free, fast, excellent quality!)

---

## Ready to Go!

After setting up:
1. Restart your server: `./run.sh restart`
2. Process a resume
3. See "Rewritten by: Groq (Llama-3-70B)" in results
4. Enjoy 2-3 second LLM rewrites! 🚀

---

## Get Your Key Now

👉 https://console.groq.com/keys

**Takes 1 minute, zero cost, massive performance boost!**

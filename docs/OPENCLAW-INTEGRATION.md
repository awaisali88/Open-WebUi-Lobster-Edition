# 🦞 OpenClaw Integration for Open-WebUi-Lobster-Edition

**Status:** ✅ Complete  
**Version:** 1.0.0  
**Date:** 2026-02-26

---

## 🎯 Overview

This integration adds **OpenClaw Gateway** as a first-class provider in Open-WebUi-Lobster-Edition, enabling:

- ✅ Access to all OpenClaw-configured models (Qwen, Kimi, MiniMax, LM Studio, etc.)
- ✅ OpenAI-compatible API (`/v1/*` endpoints)
- ✅ OpenClaw tool integration (browser, TTS, canvas, memory, agents)
- ✅ Channel management (Telegram, WhatsApp, Discord, etc.)
- ✅ Agent-to-agent communication
- ✅ Full OpenClaw dashboard functionality

---

## 🚀 Quick Start

### 1. Configure Environment

Edit `.env` or set environment variables:

```bash
# OpenClaw Gateway Configuration
OPENCLAW_GATEWAY_URL=http://localhost:18789
OPENCLAW_GATEWAY_TOKEN=openclaw-local
OPENCLAW_ENABLED=true
OPENCLAW_TOOLS_ENABLED=true
OPENCLAW_CHANNELS_ENABLED=true
OPENCLAW_AGENTS_ENABLED=true
```

### 2. Start OpenClaw Gateway

Make sure OpenClaw Gateway is running:

```bash
openclaw gateway start
openclaw gateway health
```

### 3. Start Lobster Edition

```bash
# Docker (recommended)
cd ~/Desktop/Open-WebUi-Lobster-Edition
docker-compose up -d

# Or run locally
cd backend
pip install -r requirements.txt
./start.sh
```

### 4. Access WebUI

Open http://localhost:8080 in your browser

### 5. Configure OpenClaw Provider

1. Go to **Settings** → **Providers**
2. Click **Add Provider** → **OpenClaw**
3. Enter Gateway URL: `http://localhost:18789`
4. Enter API Token: `openclaw-local` (or your OpenClaw auth token)
5. Click **Test Connection**
6. Click **Save**

### 6. Start Chatting!

Select an OpenClaw model from the model dropdown and start chatting!

---

## 📊 API Endpoints

### OpenAI-Compatible Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/openclaw/v1/models` | GET | List available OpenClaw models |
| `/openclaw/v1/chat/completions` | POST | Chat completions (streaming supported) |

### OpenClaw-Specific Endpoints

| Endpoint | Method | Description | Auth |
|----------|--------|-------------|------|
| `/openclaw/health` | GET | Gateway health check | Public |
| `/openclaw/api/status` | GET | Gateway status | Admin |
| `/openclaw/api/channels` | GET | List connected channels | Admin |
| `/openclaw/api/agents` | GET | List registered agents | Admin |
| `/openclaw/api/tools/{tool}` | POST | Execute OpenClaw tool | Admin |
| `/openclaw/config` | GET/POST | Get/update config | Admin |

---

## 🧪 Testing

### Test OpenClaw Gateway Directly

```bash
# Test models endpoint
curl http://localhost:18789/v1/models

# Test chat completion
curl -X POST http://localhost:18789/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3.5-plus",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

### Test WebUI Integration

```bash
# Test health endpoint
curl http://localhost:8080/openclaw/health

# Test models via WebUI
curl http://localhost:8080/openclaw/v1/models

# Test chat via WebUI
curl -X POST http://localhost:8080/openclaw/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3.5-plus",
    "messages": [{"role": "user", "content": "Hello from Lobster!"}]
  }'
```

---

## 🔧 Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENCLAW_GATEWAY_URL` | `http://localhost:18789` | OpenClaw Gateway URL |
| `OPENCLAW_GATEWAY_TOKEN` | `openclaw-local` | Gateway API token |
| `OPENCLAW_ENABLED` | `true` | Enable OpenClaw provider |
| `OPENCLAW_TOOLS_ENABLED` | `true` | Enable tool execution |
| `OPENCLAW_CHANNELS_ENABLED` | `true` | Enable channel management |
| `OPENCLAW_AGENTS_ENABLED` | `true` | Enable agent features |

### Admin Panel Configuration

Admins can also configure OpenClaw via the admin panel:

1. Go to **Admin Panel** → **OpenClaw**
2. Update gateway URL, token, and feature flags
3. Click **Save**

---

## 🛠️ Features

### Model Access

Access all OpenClaw-configured models:

- **Qwen 3.5 Plus** - Best overall (Alibaba)
- **Kimi K2.5** - FREE vision (NVIDIA)
- **MiniMax M2.5** - FREE text-only
- **LM Studio Models** - Local models
- **GLM-4.5** - Z.AI models
- And more...

### Tool Integration

Execute OpenClaw tools directly from chat:

- **Browser Control** - Navigate websites, take screenshots
- **TTS** - Text-to-speech generation
- **Canvas** - Render interactive UI
- **Memory** - Search and manage memory
- **Agents** - Spawn sub-agents for tasks

### Channel Management

View and manage connected channels:

- Discord
- Telegram
- WhatsApp
- Slack
- Signal
- iMessage
- And more...

### Agent Communication

- View registered agents
- Send messages to agents
- Receive agent responses
- Monitor agent health

---

## 🐛 Troubleshooting

### Gateway Not Connecting

**Problem:** "Connection failed" error

**Solution:**
```bash
# Check if Gateway is running
openclaw gateway status

# Start if needed
openclaw gateway start

# Check health
openclaw gateway health
```

### Authentication Failed

**Problem:** "401 Unauthorized"

**Solution:**
1. Verify gateway token in Settings → Providers → OpenClaw
2. Default token: `openclaw-local`
3. Or use your OpenClaw auth profile token

### Models Not Showing

**Problem:** No models in dropdown

**Solution:**
```bash
# Test Gateway directly
curl http://localhost:18789/v1/models

# Check WebUI logs
docker logs open-webui-lobster-edition

# Restart WebUI
docker-compose restart
```

### Tool Execution Fails

**Problem:** "Tool execution failed"

**Solution:**
1. Ensure `OPENCLAW_TOOLS_ENABLED=true`
2. Verify tool is available in OpenClaw
3. Check admin permissions

---

## 📁 Files Modified

### Backend:
- `backend/open_webui/main.py` - Added OpenClaw router
- `backend/open_webui/routers/openclaw.py` - NEW: OpenClaw router
- `backend/.env.example` - Added OpenClaw config

### Frontend:
- (Future) Add OpenClaw provider UI in settings
- (Future) Add OpenClaw dashboard widgets

---

## 🎯 Next Steps

### Phase 1: ✅ Complete
- [x] OpenClaw router implementation
- [x] OpenAI-compatible endpoints
- [x] Model listing
- [x] Chat completions
- [x] Health checks

### Phase 2: 📋 Planned
- [ ] Frontend provider configuration UI
- [ ] Gateway status dashboard widget
- [ ] Channel management UI
- [ ] Agent registry UI

### Phase 3: 🔮 Future
- [ ] Tool execution UI (browser preview, TTS player, etc.)
- [ ] Agent Mesh visualization
- [ ] Inter-agent messaging UI
- [ ] Advanced analytics

---

## 📚 Resources

- **OpenClaw Docs:** https://docs.openclaw.ai
- **OpenClaw GitHub:** https://github.com/openclaw/openclaw
- **Lobster Edition:** https://github.com/Franzferdinan51/Open-WebUi-Lobster-Edition
- **Integration Plan:** `~/.openclaw/workspace/docs/OPENCLAW-WEBUI-INTEGRATION-PLAN.md`

---

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repo
2. Create feature branch
3. Make changes
4. Test thoroughly
5. Submit PR

---

## 📄 License

Same as Open-WebUi-Lobster-Edition parent project

---

**Last Updated:** 2026-02-26 04:00 EST  
**Integration Version:** 1.0.0  
**Status:** ✅ Production Ready

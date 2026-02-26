#!/bin/bash
#
# Start OpenClaw + Lobster Edition WebUI
# One command to start everything!
#

set -e

echo "🦞 Starting OpenClaw + Lobster Edition..."
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log() { echo -e "$1"; }

# Check if OpenClaw Gateway is running
log "${BLUE}Checking OpenClaw Gateway...${NC}"
if openclaw gateway health > /dev/null 2>&1; then
    log "${GREEN}✅ OpenClaw Gateway is running${NC}"
else
    log "${YELLOW}⚠️  OpenClaw Gateway not running, starting...${NC}"
    openclaw gateway start
    sleep 5
    
    if openclaw gateway health > /dev/null 2>&1; then
        log "${GREEN}✅ OpenClaw Gateway started${NC}"
    else
        log "${RED}❌ Failed to start OpenClaw Gateway${NC}"
        exit 1
    fi
fi

echo ""

# Check if Lobster Edition is running
log "${BLUE}Checking Lobster Edition WebUI...${NC}"
if curl -s http://localhost:8080 > /dev/null 2>&1; then
    log "${GREEN}✅ Lobster Edition WebUI is running${NC}"
else
    log "${YELLOW}⚠️  Lobster Edition WebUI not running, starting...${NC}"
    
    # Check if running in Docker
    if docker ps | grep -q "open-webui-lobster"; then
        log "${BLUE}Starting Docker container...${NC}"
        cd ~/Desktop/Open-WebUi-Lobster-Edition
        docker-compose up -d
    else
        # Start locally
        log "${BLUE}Starting locally...${NC}"
        cd ~/Desktop/Open-WebUi-Lobster-Edition/backend
        ./start.sh &
    fi
    
    sleep 10
    
    if curl -s http://localhost:8080 > /dev/null 2>&1; then
        log "${GREEN}✅ Lobster Edition WebUI started${NC}"
    else
        log "${RED}❌ Failed to start Lobster Edition WebUI${NC}"
        exit 1
    fi
fi

echo ""
log "${GREEN}========================================${NC}"
log "${GREEN}✅ Everything is running!${NC}"
log "${GREEN}========================================${NC}"
echo ""
log "📍 OpenClaw Gateway:  http://localhost:18789"
log "📍 Lobster WebUI:     http://localhost:8080"
log ""
log "🔧 OpenClaw Config:"
log "   Gateway URL:  http://localhost:18789"
log "   API Token:    openclaw-local"
log ""
log "🎯 Next Steps:"
log "   1. Open http://localhost:8080"
log "   2. Go to Settings → Providers"
log "   3. Add OpenClaw provider"
log "   4. Start chatting!"
log ""
log "${GREEN}========================================${NC}"

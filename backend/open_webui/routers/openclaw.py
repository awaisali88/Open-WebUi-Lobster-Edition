"""
OpenClaw Provider Router

Provides OpenAI-compatible API endpoints for OpenClaw Gateway integration.
Supports:
- Model listing from OpenClaw Gateway
- Chat completions via OpenClaw
- OpenClaw tool integration (browser, TTS, canvas, etc.)
- Channel management
- Agent communication

Docs: https://docs.openclaw.ai
"""

import asyncio
import json
import logging
from typing import Optional
from urllib.parse import urljoin

import aiohttp
import requests

from fastapi import Depends, HTTPException, Request, APIRouter
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel

from open_webui.env import (
    AIOHTTP_CLIENT_TIMEOUT,
    AIOHTTP_CLIENT_TIMEOUT_MODEL_LIST,
)

from open_webui.utils.auth import get_admin_user, get_verified_user
from open_webui.config import get_config_value

log = logging.getLogger(__name__)

router = APIRouter(prefix="/openclaw", tags=["openclaw"])


##########################################
# Configuration
##########################################


class OpenClawConfig(BaseModel):
    gateway_url: str = "http://localhost:18789"
    gateway_token: Optional[str] = "openclaw-local"
    enabled: bool = True
    tools_enabled: bool = True
    channels_enabled: bool = True
    agents_enabled: bool = True


def get_openclaw_config() -> OpenClawConfig:
    """Get OpenClaw configuration from environment or config"""
    return OpenClawConfig(
        gateway_url=get_config_value("openclaw", "gateway_url", "http://localhost:18789"),
        gateway_token=get_config_value("openclaw", "gateway_token", "openclaw-local"),
        enabled=get_config_value("openclaw", "enabled", True),
        tools_enabled=get_config_value("openclaw", "tools_enabled", True),
        channels_enabled=get_config_value("openclaw", "channels_enabled", True),
        agents_enabled=get_config_value("openclaw", "agents_enabled", True),
    )


##########################################
# OpenClaw Gateway Client
##########################################


class OpenClawClient:
    """Client for OpenClaw Gateway API"""
    
    def __init__(self, config: OpenClawConfig):
        self.base_url = config.gateway_url.rstrip('/')
        self.token = config.gateway_token
        self.timeout = aiohttp.ClientTimeout(total=AIOHTTP_CLIENT_TIMEOUT)
    
    async def _request(self, method: str, endpoint: str, **kwargs):
        """Make request to OpenClaw Gateway"""
        url = urljoin(self.base_url, endpoint)
        headers = kwargs.pop('headers', {})
        
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'
        
        timeout = aiohttp.ClientTimeout(total=AIOHTTP_CLIENT_TIMEOUT)
        
        async with aiohttp.ClientSession(timeout=timeout, trust_env=True) as session:
            async with session.request(
                method,
                url,
                headers=headers,
                ssl=False,  # Allow self-signed certs for local dev
                **kwargs
            ) as response:
                if response.status == 401:
                    raise HTTPException(status_code=401, detail="OpenClaw Gateway authentication failed")
                elif response.status == 404:
                    raise HTTPException(status_code=404, detail="OpenClaw Gateway endpoint not found")
                elif response.status >= 400:
                    error_text = await response.text()
                    log.error(f"OpenClaw Gateway error: {response.status} - {error_text}")
                    raise HTTPException(status_code=response.status, detail=f"OpenClaw Gateway error: {error_text}")
                
                return response
    
    async def list_models(self):
        """List available models from OpenClaw Gateway"""
        response = await self._request('GET', '/v1/models')
        return await response.json()
    
    async def chat_completion(self, payload: dict):
        """Send chat completion request to OpenClaw Gateway"""
        response = await self._request(
            'POST',
            '/v1/chat/completions',
            json=payload
        )
        return response
    
    async def get_status(self):
        """Get OpenClaw Gateway status"""
        response = await self._request('GET', '/api/status')
        return await response.json()
    
    async def list_channels(self):
        """List connected channels"""
        response = await self._request('GET', '/api/channels')
        return await response.json()
    
    async def list_agents(self):
        """List registered agents"""
        response = await self._request('GET', '/api/agents')
        return await response.json()
    
    async def execute_tool(self, tool_name: str, params: dict):
        """Execute OpenClaw tool"""
        response = await self._request(
            'POST',
            f'/api/tools/{tool_name}',
            json=params
        )
        return await response.json()


##########################################
# API Endpoints
##########################################


@router.get("/health")
async def health_check():
    """Check OpenClaw Gateway health"""
    config = get_openclaw_config()
    
    if not config.enabled:
        return JSONResponse({
            "status": "disabled",
            "message": "OpenClaw provider is disabled"
        })
    
    try:
        client = OpenClawClient(config)
        status = await client.get_status()
        
        return JSONResponse({
            "status": "ok",
            "gateway": status,
            "config": {
                "gateway_url": config.gateway_url,
                "tools_enabled": config.tools_enabled,
                "channels_enabled": config.channels_enabled,
                "agents_enabled": config.agents_enabled
            }
        })
    except Exception as e:
        log.error(f"OpenClaw health check failed: {e}")
        return JSONResponse({
            "status": "error",
            "error": str(e)
        }, status_code=503)


@router.get("/v1/models")
async def list_models(user: UserModel = Depends(get_verified_user)):
    """List OpenClaw models (OpenAI-compatible)"""
    config = get_openclaw_config()
    
    if not config.enabled:
        raise HTTPException(status_code=400, detail="OpenClaw provider is disabled")
    
    try:
        client = OpenClawClient(config)
        models = await client.list_models()
        
        # Add provider metadata
        if 'data' in models:
            for model in models['data']:
                model['provider'] = 'openclaw'
                model['owned_by'] = 'openclaw'
        
        return JSONResponse(models)
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Failed to list OpenClaw models: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list OpenClaw models: {str(e)}")


@router.post("/v1/chat/completions")
async def chat_completions(request: Request, user: UserModel = Depends(get_verified_user)):
    """Chat completions via OpenClaw (OpenAI-compatible)"""
    config = get_openclaw_config()
    
    if not config.enabled:
        raise HTTPException(status_code=400, detail="OpenClaw provider is disabled")
    
    try:
        payload = await request.json()
        client = OpenClawClient(config)
        
        # Add user context if available
        if 'messages' in payload and user:
            # Could add user info to system prompt here if needed
            pass
        
        # Check if streaming
        stream = payload.get('stream', False)
        
        if stream:
            # Stream response from OpenClaw
            response = await client.chat_completion(payload)
            
            async def stream_generator():
                async for line in response.content:
                    yield line
            
            return StreamingResponse(
                stream_generator(),
                media_type="text/event-stream"
            )
        else:
            # Non-streaming response
            response = await client.chat_completion(payload)
            result = await response.json()
            
            # Add provider metadata
            result['provider'] = 'openclaw'
            
            return JSONResponse(result)
    
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"OpenClaw chat completion failed: {e}")
        raise HTTPException(status_code=500, detail=f"OpenClaw chat completion failed: {str(e)}")


@router.get("/api/status")
async def get_gateway_status(user: UserModel = Depends(get_admin_user)):
    """Get OpenClaw Gateway status (admin only)"""
    config = get_openclaw_config()
    
    try:
        client = OpenClawClient(config)
        status = await client.get_status()
        return JSONResponse(status)
    except Exception as e:
        log.error(f"Failed to get OpenClaw status: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get OpenClaw status: {str(e)}")


@router.get("/api/channels")
async def list_channels(user: UserModel = Depends(get_admin_user)):
    """List connected channels (admin only)"""
    config = get_openclaw_config()
    
    if not config.channels_enabled:
        raise HTTPException(status_code=400, detail="Channel management is disabled")
    
    try:
        client = OpenClawClient(config)
        channels = await client.list_channels()
        return JSONResponse(channels)
    except Exception as e:
        log.error(f"Failed to list channels: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list channels: {str(e)}")


@router.get("/api/agents")
async def list_agents(user: UserModel = Depends(get_admin_user)):
    """List registered agents (admin only)"""
    config = get_openclaw_config()
    
    if not config.agents_enabled:
        raise HTTPException(status_code=400, detail="Agent management is disabled")
    
    try:
        client = OpenClawClient(config)
        agents = await client.list_agents()
        return JSONResponse(agents)
    except Exception as e:
        log.error(f"Failed to list agents: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list agents: {str(e)}")


@router.post("/api/tools/{tool_name}")
async def execute_tool(tool_name: str, params: dict, user: UserModel = Depends(get_admin_user)):
    """Execute OpenClaw tool (admin only)"""
    config = get_openclaw_config()
    
    if not config.tools_enabled:
        raise HTTPException(status_code=400, detail="Tool execution is disabled")
    
    try:
        client = OpenClawClient(config)
        result = await client.execute_tool(tool_name, params)
        return JSONResponse(result)
    except Exception as e:
        log.error(f"Tool execution failed: {e}")
        raise HTTPException(status_code=500, detail=f"Tool execution failed: {str(e)}")


##########################################
# Configuration Endpoints
##########################################


class OpenClawConfigUpdate(BaseModel):
    gateway_url: Optional[str] = None
    gateway_token: Optional[str] = None
    enabled: Optional[bool] = None
    tools_enabled: Optional[bool] = None
    channels_enabled: Optional[bool] = None
    agents_enabled: Optional[bool] = None


@router.get("/config")
async def get_config(user: UserModel = Depends(get_admin_user)):
    """Get OpenClaw configuration (admin only)"""
    config = get_openclaw_config()
    return JSONResponse(config.dict())


@router.post("/config")
async def update_config(config_update: OpenClawConfigUpdate, user: UserModel = Depends(get_admin_user)):
    """Update OpenClaw configuration (admin only)"""
    # In production, this would save to database or config file
    # For now, just return the updated config
    current = get_openclaw_config()
    
    updated = OpenClawConfig(
        gateway_url=config_update.gateway_url or current.gateway_url,
        gateway_token=config_update.gateway_token or current.gateway_token,
        enabled=config_update.enabled if config_update.enabled is not None else current.enabled,
        tools_enabled=config_update.tools_enabled if config_update.tools_enabled is not None else current.tools_enabled,
        channels_enabled=config_update.channels_enabled if config_update.channels_enabled is not None else current.channels_enabled,
        agents_enabled=config_update.agents_enabled if config_update.agents_enabled is not None else current.agents_enabled,
    )
    
    return JSONResponse(updated.dict())

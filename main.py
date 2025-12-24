import asyncio
import json
import logging
import os
from datetime import datetime
from typing import Dict, List, Optional

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import httpx

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Ollama Web Interface", version="1.0.0")

# 静态文件和模板配置
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Ollama配置
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "llama3.1:latest")

class Message(BaseModel):
    """聊天消息模型"""
    role: str
    content: str
    timestamp: str
    status: str = "sent"

class ChatHistory(BaseModel):
    """聊天历史记录模型"""
    messages: List[Message]

class ChatRequest(BaseModel):
    """聊天请求模型"""
    message: str
    model: str = DEFAULT_MODEL
    chat_history: Optional[List[Message]] = None

@app.get("/")
async def index(request: Request):
    """主页路由"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/chat")
async def chat(request: ChatRequest):
    """同步聊天API"""
    try:
        async with httpx.AsyncClient() as client:
            # 准备聊天历史
            messages = []
            if request.chat_history:
                messages = [{"role": msg.role, "content": msg.content} for msg in request.chat_history]
            messages.append({"role": "user", "content": request.message})

            # 调用Ollama API
            response = await client.post(
                f"{OLLAMA_BASE_URL}/api/chat",
                json={
                    "model": request.model,
                    "messages": messages,
                    "stream": False
                },
                timeout=300.0
            )
            response.raise_for_status()
            data = response.json()

            return {
                "response": data["message"]["content"],
                "model": request.model,
                "timestamp": datetime.now().isoformat()
            }
    except httpx.HTTPError as e:
        logger.error(f"Ollama API error: {e}")
        return {"error": "Ollama service is unavailable. Please check if Ollama is running locally."}
    except Exception as e:
        logger.error(f"Chat error: {e}")
        return {"error": "An error occurred while processing your request."}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket聊天端点"""
    await websocket.accept()
    logger.info("WebSocket connection established")

    try:
        while True:
            # 接收客户端消息
            data = await websocket.receive_text()
            logger.info(f"Received message: {data}")
            
            try:
                # 解析请求
                request = ChatRequest(**json.loads(data))
                
                # 准备聊天历史
                messages = []
                if request.chat_history:
                    messages = [{"role": msg.role, "content": msg.content} for msg in request.chat_history]
                messages.append({"role": "user", "content": request.message})

                # 流式调用Ollama API
                async with httpx.AsyncClient() as client:
                    async with client.stream(
                        "POST",
                        f"{OLLAMA_BASE_URL}/api/chat",
                        json={
                            "model": request.model,
                            "messages": messages,
                            "stream": True
                        },
                        timeout=300.0
                    ) as response:
                        response.raise_for_status()
                        
                        # 处理流式响应
                        full_response = ""
                        async for line in response.aiter_lines():
                            if line:
                                try:
                                    chunk = json.loads(line)
                                    if "message" in chunk and "content" in chunk["message"]:
                                        full_response += chunk["message"]["content"]
                                        await websocket.send_text(json.dumps({
                                            "type": "chunk",
                                            "content": full_response,
                                            "done": chunk.get("done", False)
                                        }))
                                except json.JSONDecodeError:
                                    continue
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": str(e)
                }))
    except WebSocketDisconnect:
        logger.info("WebSocket connection closed")
    except Exception as e:
        logger.error(f"Unexpected WebSocket error: {e}")
    finally:
        if websocket.client_state == WebSocketState.CONNECTED:
            await websocket.close()

@app.get("/api/models")
async def get_models():
    """获取可用模型列表"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=10.0)
            response.raise_for_status()
            data = response.json()
            return {
                "models": [
                    {"name": model["name"], "model": model["model"]}
                    for model in data["models"]
                ]
            }
    except httpx.HTTPError as e:
        logger.error(f"Ollama API error: {e}")
        return {"error": "Ollama service is unavailable."}
    except Exception as e:
        logger.error(f"Model list error: {e}")
        return {"error": "An error occurred while fetching models."}

def main():
    """启动应用"""
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080, ws="websockets")

if __name__ == "__main__":
    main()

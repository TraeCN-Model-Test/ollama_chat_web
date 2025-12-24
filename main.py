from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import asyncio
import json
import httpx
import time
from typing import List, Dict, Optional

app = FastAPI()

# 配置静态文件和模板
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# 存储活动的WebSocket连接
active_connections: List[WebSocket] = []

# Ollama API配置
OLLAMA_API_URL = "http://localhost:11434/api/chat"
DEFAULT_MODEL = "llama3.1:latest"

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    model: str = DEFAULT_MODEL
    messages: List[Message]
    stream: bool = True

@app.get("/")
async def get(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            user_message = message.get("message", "")
            model = message.get("model", DEFAULT_MODEL)
            
            # 验证输入
            if not user_message.strip():
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "content": "消息内容不能为空"
                }))
                continue
            
            # 发送用户消息到前端
            await websocket.send_text(json.dumps({
                "type": "user",
                "content": user_message,
                "timestamp": time.time()
            }))
            
            # 调用Ollama API
            await call_ollama_api(websocket, model, user_message)
    except WebSocketDisconnect:
        active_connections.remove(websocket)
    except Exception as e:
        await websocket.send_text(json.dumps({
            "type": "error",
            "content": f"发生错误: {str(e)}"
        }))

async def call_ollama_api(websocket: WebSocket, model: str, user_message: str):
    try:
        async with httpx.AsyncClient() as client:
            request_data = {
                "model": model,
                "messages": [{"role": "user", "content": user_message}],
                "stream": True
            }
            
            response = await client.post(
                OLLAMA_API_URL,
                json=request_data,
                timeout=300.0,
                stream=True
            )
            
            response.raise_for_status()
            
            # 流式响应处理
            full_response = ""
            await websocket.send_text(json.dumps({
                "type": "assistant_start",
                "timestamp": time.time()
            }))
            
            async for line in response.aiter_lines():
                if line:
                    try:
                        data = json.loads(line)
                        if data.get("done"):
                            break
                        
                        content = data.get("message", {}).get("content", "")
                        full_response += content
                        
                        await websocket.send_text(json.dumps({
                            "type": "assistant_chunk",
                            "content": content
                        }))
                        await asyncio.sleep(0.05)  # 控制流速度
                    except json.JSONDecodeError:
                        continue
            
            await websocket.send_text(json.dumps({
                "type": "assistant_end",
                "content": full_response,
                "timestamp": time.time()
            }))
            
    except httpx.HTTPError as e:
        await websocket.send_text(json.dumps({
            "type": "error",
            "content": f"Ollama API调用失败: {str(e)}"
        }))
    except Exception as e:
        await websocket.send_text(json.dumps({
            "type": "error",
            "content": f"处理响应时出错: {str(e)}"
        }))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

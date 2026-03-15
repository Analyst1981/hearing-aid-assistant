"""
WebSocket 语音识别服务
供微信小程序连接，实时传输音频并返回识别结果
"""

import asyncio
import json
import logging
from pathlib import Path
from typing import Optional

import websockets
from websockets.server import WebSocketServerProtocol

from recognizer import SpeechRecognizer, SAMPLE_RATE

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# 服务配置
HOST = "0.0.0.0"
PORT = 8080

# 全局识别器实例（单例，避免重复加载模型）
recognizer: Optional[SpeechRecognizer] = None


async def handle_client(websocket: WebSocketServerProtocol):
    """处理单个客户端连接"""
    global recognizer
    
    client_id = id(websocket)
    logger.info(f"客户端连接：{client_id}")
    
    # 发送欢迎消息
    await websocket.send(json.dumps({
        "type": "connected",
        "message": "已连接到语音识别服务",
        "sample_rate": SAMPLE_RATE
    }))
    
    # 确保识别器已加载
    if recognizer is None:
        try:
            recognizer = SpeechRecognizer()
            logger.info("语音识别器已初始化")
        except FileNotFoundError as e:
            await websocket.send(json.dumps({
                "type": "error",
                "message": str(e)
            }))
            await websocket.close()
            return
    
    # 为每个客户端创建独立的识别器实例（避免串音）
    client_recognizer = SpeechRecognizer.__new__(SpeechRecognizer)
    client_recognizer.model = recognizer.model
    client_recognizer.recognizer = recognizer.recognizer.__class__(recognizer.model, SAMPLE_RATE)
    
    try:
        async for message in websocket:
            # 处理音频数据（二进制）
            if isinstance(message, bytes):
                result = client_recognizer.recognize_stream(message)
                
                # 发送识别结果
                response = {
                    "type": "recognition_result",
                    "text": result["text"],
                    "partial": result["partial"]
                }
                await websocket.send(json.dumps(response))
                
                # 如果是完整结果，重置识别器开始新的一句
                if result["text"] and not result["partial"]:
                    client_recognizer.recognizer = recognizer.recognizer.__class__(recognizer.model, SAMPLE_RATE)
            
            # 处理文本命令
            elif isinstance(message, str):
                try:
                    cmd = json.loads(message)
                    if cmd.get("action") == "reset":
                        client_recognizer.recognizer = recognizer.recognizer.__class__(recognizer.model, SAMPLE_RATE)
                        await websocket.send(json.dumps({
                            "type": "ack",
                            "action": "reset"
                        }))
                except json.JSONDecodeError:
                    pass
    
    except websockets.exceptions.ConnectionClosed:
        logger.info(f"客户端断开：{client_id}")
    except Exception as e:
        logger.error(f"处理客户端 {client_id} 时出错：{e}")


async def main():
    """启动 WebSocket 服务"""
    logger.info(f"正在启动 WebSocket 服务：ws://{HOST}:{PORT}")
    logger.info("按 Ctrl+C 停止服务")
    
    async with websockets.serve(handle_client, HOST, PORT):
        await asyncio.Future()  # 永久运行


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("服务已停止")

# 听障沟通助手 - Vosk 语音识别 Demo

## 项目结构

```
E:\听障沟通助手\
├── PRD.md                 # 产品需求文档
├── README.md              # 项目说明
├── requirements.txt       # Python 依赖
├── models\                # Vosk 语音模型
│   └── vosk-model-cn-0.22\
├── src\
│   ├── __init__.py
│   ├── recognizer.py      # 语音识别核心
│   └── websocket_server.py # WebSocket 服务
└── tests\
    └── test_recognizer.py # 测试脚本
```

## 快速开始

### 1. 安装依赖

```bash
cd "E:\听障沟通助手"
uv pip install -r requirements.txt
```

### 2. 下载语音模型

Vosk 中文模型（约 2GB）：
- 小型模型：https://alphacephei.com/vosk/models/vosk-model-cn-0.22.zip
- 大型模型：https://alphacephei.com/vosk/models/vosk-model-cn-large-lmzh.tar.gz

下载后解压到 `models\` 目录

### 3. 运行测试

```bash
python src\recognizer.py
```

### 4. 启动 WebSocket 服务

```bash
python src\websocket_server.py
```

## 微信小程序对接

小程序通过 WebSocket 连接后端：

```javascript
const socket = wx.connectSocket({
  url: 'ws://your-server:8080/ws'
})

// 发送音频数据
socket.send({ data: audioArrayBuffer })

// 接收识别结果
socket.onMessage((res) => {
  const result = JSON.parse(res.data)
  console.log(result.text)
})
```

## 技术说明

- **识别引擎**：Vosk（离线可用，支持流式识别）
- **音频格式**：16kHz 16bit 单声道 PCM
- **延迟目标**：<500ms
- **准确率**：>95%（安静环境）

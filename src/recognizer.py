"""
Vosk 语音识别核心模块
支持实时流式识别，返回文字结果
"""

import json
import os
import sys
from pathlib import Path
from typing import Optional, Generator

# 导入 Vosk
try:
    from vosk import Model, KaldiRecognizer
except ImportError:
    print("错误：请先安装 vosk 库")
    print("运行：uv pip install vosk")
    sys.exit(1)

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
MODELS_DIR = PROJECT_ROOT / "models"

# 默认中文模型
DEFAULT_MODEL_NAME = "vosk-model-cn-0.22"

# 音频参数（微信小程序音频标准）
SAMPLE_RATE = 16000  # 16kHz
CHANNELS = 1         # 单声道
SAMPLE_WIDTH = 2     # 16bit


class SpeechRecognizer:
    """Vosk 语音识别器"""
    
    def __init__(self, model_name: Optional[str] = None):
        """
        初始化识别器
        
        Args:
            model_name: 模型名称，默认使用 vosk-model-cn-0.22
        """
        self.model_name = model_name or DEFAULT_MODEL_NAME
        self.model_path = MODELS_DIR / self.model_name
        self.model: Optional[Model] = None
        self.recognizer: Optional[KaldiRecognizer] = None
        
        self._load_model()
    
    def _load_model(self):
        """加载语音模型"""
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"模型未找到：{self.model_path}\n"
                f"请从以下地址下载并解压到 models 目录：\n"
                f"https://alphacephei.com/vosk/models/vosk-model-cn-0.22.zip"
            )
        
        print(f"正在加载模型：{self.model_path}")
        self.model = Model(str(self.model_path))
        self.recognizer = KaldiRecognizer(self.model, SAMPLE_RATE)
        print("模型加载完成 ✓")
    
    def recognize_file(self, audio_path: str) -> str:
        """
        识别音频文件
        
        Args:
            audio_path: 音频文件路径（16kHz 16bit 单声道 WAV）
            
        Returns:
            识别的文字结果
        """
        import wave
        
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"音频文件不存在：{audio_path}")
        
        with wave.open(audio_path, "rb") as wf:
            # 验证音频格式
            if wf.getnchannels() != CHANNELS:
                raise ValueError(f"音频必须是单声道，当前：{wf.getnchannels()}")
            if wf.getsampwidth() != SAMPLE_WIDTH:
                raise ValueError(f"音频必须是 16bit，当前：{wf.getsampwidth()*8}bit")
            if wf.getframerate() != SAMPLE_RATE:
                raise ValueError(f"音频必须是 16kHz，当前：{wf.getframerate()}Hz")
            
            # 逐帧识别
            result_text = []
            while True:
                data = wf.readframes(4000)
                if len(data) == 0:
                    break
                
                if self.recognizer.AcceptWaveform(data):
                    result = json.loads(self.recognizer.Result())
                    if result.get("text"):
                        result_text.append(result["text"])
            
            # 获取最终结果
            final_result = json.loads(self.recognizer.FinalResult())
            if final_result.get("text"):
                result_text.append(final_result["text"])
            
            return " ".join(result_text)
    
    def recognize_stream(self, audio_data: bytes) -> dict:
        """
        流式识别音频数据
        
        Args:
            audio_data: 音频数据块（16kHz 16bit 单声道 PCM）
            
        Returns:
            识别结果字典：
            - {"text": "识别文字", "partial": False}  完整结果
            - {"text": "部分文字", "partial": True}   部分结果
            - {"text": "", "partial": False}         无结果
        """
        if self.recognizer.AcceptWaveform(audio_data):
            # 完整识别结果
            result = json.loads(self.recognizer.Result())
            return {
                "text": result.get("text", ""),
                "partial": False
            }
        else:
            # 部分识别结果（实时显示用）
            partial = json.loads(self.recognizer.PartialResult())
            return {
                "text": partial.get("partial", ""),
                "partial": True
            }
    
    def reset(self):
        """重置识别器（用于开始新的一段语音）"""
        if self.recognizer:
            self.recognizer = KaldiRecognizer(self.model, SAMPLE_RATE)


def test_microphone():
    """测试麦克风录音识别（需要 pyaudio）"""
    try:
        import pyaudio
    except ImportError:
        print("提示：安装 pyaudio 后可测试麦克风录音")
        print("运行：uv pip install pyaudio")
        return
    
    recognizer = SpeechRecognizer()
    
    # 配置音频流
    p = pyaudio.PyAudio()
    stream = p.open(
        format=pyaudio.paInt16,
        channels=CHANNELS,
        rate=SAMPLE_RATE,
        input=True,
        frames_per_buffer=4000
    )
    
    print("\n=== 开始录音识别（按 Ctrl+C 停止）===\n")
    
    try:
        while True:
            data = stream.read(4000, exception_on_overflow=False)
            result = recognizer.recognize_stream(data)
            
            if result["text"]:
                if result["partial"]:
                    print(f"\r部分：{result['text']}", end="", flush=True)
                else:
                    print(f"\n✓ 识别：{result['text']}\n")
                    recognizer.reset()
    except KeyboardInterrupt:
        print("\n\n停止录音")
    finally:
        stream.stop_stream()
        stream.close()
        p.terminate()


if __name__ == "__main__":
    # 检查模型是否存在
    model_path = MODELS_DIR / DEFAULT_MODEL_NAME
    if not model_path.exists():
        print(f"❌ 模型未下载")
        print(f"\n请执行以下步骤：")
        print(f"1. 下载中文模型：")
        print(f"   https://alphacephei.com/vosk/models/vosk-model-cn-0.22.zip")
        print(f"\n2. 解压到：{model_path}")
        print(f"\n3. 重新运行此脚本")
    else:
        # 测试麦克风
        test_microphone()

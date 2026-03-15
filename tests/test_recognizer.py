"""
语音识别测试脚本
"""

import sys
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from recognizer import SpeechRecognizer


def test_model_load():
    """测试模型加载"""
    print("=" * 50)
    print("测试 1: 模型加载")
    print("=" * 50)
    
    try:
        recognizer = SpeechRecognizer()
        print("✓ 模型加载成功")
        return True
    except FileNotFoundError as e:
        print(f"✗ 模型未找到：{e}")
        return False


def test_audio_file():
    """测试音频文件识别"""
    print("\n" + "=" * 50)
    print("测试 2: 音频文件识别")
    print("=" * 50)
    
    # 检查是否有测试音频
    test_audio = Path(__file__).parent / "test.wav"
    if not test_audio.exists():
        print(f"✗ 测试音频不存在：{test_audio}")
        print("  提示：放置一个 16kHz 16bit 单声道 WAV 文件到 tests/test.wav")
        return False
    
    try:
        recognizer = SpeechRecognizer()
        result = recognizer.recognize_file(str(test_audio))
        print(f"✓ 识别结果：{result}")
        return True
    except Exception as e:
        print(f"✗ 识别失败：{e}")
        return False


def test_streaming():
    """测试流式识别"""
    print("\n" + "=" * 50)
    print("测试 3: 流式识别（麦克风）")
    print("=" * 50)
    
    from recognizer import test_microphone
    test_microphone()
    return True


if __name__ == "__main__":
    print("\n🎤 听障沟通助手 - 语音识别测试\n")
    
    # 测试模型加载
    if not test_model_load():
        print("\n❌ 请先下载模型后再测试")
        print("下载地址：https://alphacephei.com/vosk/models/vosk-model-cn-0.22.zip")
        sys.exit(1)
    
    # 测试音频文件（可选）
    test_audio_file()
    
    # 测试麦克风（交互式）
    print("\n是否开始麦克风测试？(y/n): ", end="")
    if input().strip().lower() == 'y':
        test_streaming()
    
    print("\n✅ 测试完成")

"""
语音转文字模块（基于 OpenAI Whisper）
"""
import os

try:
    import whisper
except ImportError:
    whisper = None

from config import WHISPER_MODEL


# 全局模型缓存
_model = None


def get_whisper_model():
    """
    获取 Whisper 模型（懒加载）
    
    @return Whisper 模型实例
    """
    global _model
    if _model is None:
        if whisper is None:
            raise ImportError("请安装 openai-whisper: pip install openai-whisper")
        print(f"📦 正在加载 Whisper 模型 ({WHISPER_MODEL})...")
        _model = whisper.load_model(WHISPER_MODEL)
        print("✅ 模型加载完成")
    return _model


def transcribe_audio(audio_path: str, language: str = "zh") -> str:
    """
    将音频文件转换为文字
    
    @param audio_path 音频文件路径
    @param language 语言代码（zh=中文）
    @return 识别出的文字
    """
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"音频文件不存在: {audio_path}")
    
    model = get_whisper_model()
    
    print("🔄 正在识别语音...")
    result = model.transcribe(audio_path, language=language)
    text = result["text"].strip()
    
    print(f"📝 识别结果: {text}")
    return text

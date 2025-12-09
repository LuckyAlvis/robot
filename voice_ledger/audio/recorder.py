"""
麦克风录音模块
"""
import wave
import tempfile
import numpy as np

try:
    import sounddevice as sd
except ImportError:
    sd = None

from config import AUDIO_SAMPLE_RATE, AUDIO_CHANNELS


def record_audio(duration: int = 5, sample_rate: int = None, channels: int = None) -> str:
    """
    录制音频并保存为 WAV 文件
    
    @param duration 录音时长（秒）
    @param sample_rate 采样率
    @param channels 声道数
    @return WAV 文件路径
    """
    if sd is None:
        raise ImportError("请安装 sounddevice: pip install sounddevice")
    
    sample_rate = sample_rate or AUDIO_SAMPLE_RATE
    channels = channels or AUDIO_CHANNELS
    
    print(f"🎤 开始录音，时长 {duration} 秒...")
    print("   请说出您的记账内容...")
    
    # 录制音频
    audio_data = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=channels,
        dtype=np.int16
    )
    sd.wait()  # 等待录音完成
    
    print("✅ 录音完成")
    
    # 保存为临时 WAV 文件
    temp_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    with wave.open(temp_file.name, 'wb') as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)  # 16-bit
        wf.setframerate(sample_rate)
        wf.writeframes(audio_data.tobytes())
    
    return temp_file.name


def record_until_silence(max_duration: int = 30, silence_threshold: float = 0.01, 
                         silence_duration: float = 2.0) -> str:
    """
    录音直到检测到静音
    
    @param max_duration 最大录音时长（秒）
    @param silence_threshold 静音阈值
    @param silence_duration 静音持续时间（秒）
    @return WAV 文件路径
    """
    if sd is None:
        raise ImportError("请安装 sounddevice: pip install sounddevice")
    
    sample_rate = AUDIO_SAMPLE_RATE
    channels = AUDIO_CHANNELS
    
    print("🎤 开始录音（说完后停顿2秒自动结束）...")
    print("   请说出您的记账内容...")
    
    audio_chunks = []
    silence_samples = 0
    silence_samples_threshold = int(silence_duration * sample_rate)
    
    def callback(indata, frames, time, status):
        nonlocal silence_samples
        audio_chunks.append(indata.copy())
        
        # 检测静音
        volume = np.abs(indata).mean()
        if volume < silence_threshold:
            silence_samples += frames
        else:
            silence_samples = 0
    
    with sd.InputStream(samplerate=sample_rate, channels=channels, 
                        dtype=np.int16, callback=callback):
        while silence_samples < silence_samples_threshold:
            sd.sleep(100)
            if sum(len(chunk) for chunk in audio_chunks) > max_duration * sample_rate:
                break
    
    print("✅ 录音完成")
    
    # 合并音频数据
    audio_data = np.concatenate(audio_chunks)
    
    # 保存为临时 WAV 文件
    temp_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    with wave.open(temp_file.name, 'wb') as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(audio_data.tobytes())
    
    return temp_file.name

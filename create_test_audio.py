#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
创建测试音频文件
"""

import numpy as np
import wave
import struct


def create_test_audio():
    """创建测试音频文件"""
    # 音频参数
    sample_rate = 44100  # 采样率
    duration = 5  # 持续时间（秒）
    frequency = 440  # 频率（Hz）
    
    # 生成音频数据
    samples = np.arange(duration * sample_rate)
    waveform = np.sin(2 * np.pi * frequency * samples / sample_rate)
    
    # 转换为16位整数
    waveform = (waveform * 32767).astype(np.int16)
    
    # 创建立体声数据（左右声道相同）
    stereo_waveform = np.zeros((len(waveform), 2), dtype=np.int16)
    stereo_waveform[:, 0] = waveform  # 左声道
    stereo_waveform[:, 1] = waveform  # 右声道
    
    # 保存为WAV文件
    with wave.open("test_audio.wav", "w") as wav_file:
        # 设置音频参数
        wav_file.setnchannels(2)  # 立体声
        wav_file.setsampwidth(2)  # 16位
        wav_file.setframerate(sample_rate)
        
        # 写入音频数据
        for sample in stereo_waveform:
            data = struct.pack('<hh', sample[0], sample[1])
            wav_file.writeframesraw(data)
    
    print("测试音频文件 'test_audio.wav' 创建成功")


if __name__ == "__main__":
    create_test_audio()
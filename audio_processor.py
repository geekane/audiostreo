#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
音频处理核心模块
"""

import numpy as np
from pydub import AudioSegment
import librosa


class AudioProcessor:
    """音频处理类"""
    
    def __init__(self):
        """初始化音频处理器"""
        self.audio_data = None
        self.sample_rate = None
        self.channels = None
    
    def load_audio(self, file_path):
        """
        加载音频文件
        
        Args:
            file_path (str): 音频文件路径
            
        Returns:
            bool: 是否成功加载
        """
        try:
            # 使用pydub加载音频文件
            audio = AudioSegment.from_file(file_path)
            
            # 获取音频参数
            self.sample_rate = audio.frame_rate
            self.channels = audio.channels
            
            # 转换为numpy数组
            self.audio_data = np.array(audio.get_array_of_samples())
            
            # 如果是立体声，重新整形
            if self.channels == 2:
                self.audio_data = self.audio_data.reshape((-1, 2))
            
            return True
        except Exception as e:
            print(f"加载音频文件失败: {e}")
            return False
    
    def save_audio(self, file_path, format="wav"):
        """
        保存音频文件
        
        Args:
            file_path (str): 保存路径
            format (str): 文件格式
            
        Returns:
            bool: 是否成功保存
        """
        try:
            if self.audio_data is None:
                return False
            
            # 创建AudioSegment对象
            if self.channels == 1:
                audio = AudioSegment(
                    self.audio_data.tobytes(),
                    frame_rate=self.sample_rate,
                    sample_width=2,
                    channels=1
                )
            else:
                # 立体声
                audio = AudioSegment(
                    self.audio_data.tobytes(),
                    frame_rate=self.sample_rate,
                    sample_width=2,
                    channels=2
                )
            
            # 导出音频文件
            audio.export(file_path, format=format)
            return True
        except Exception as e:
            print(f"保存音频文件失败: {e}")
            return False
    
    def get_audio_info(self):
        """
        获取音频信息
        
        Returns:
            dict: 音频信息字典
        """
        if self.audio_data is None:
            return None
        
        return {
            "sample_rate": self.sample_rate,
            "channels": self.channels,
            "duration": len(self.audio_data) / self.sample_rate if self.channels == 1 else len(self.audio_data) / self.sample_rate
        }
    
    def get_audio_data(self):
        """
        获取音频数据
        
        Returns:
            numpy.ndarray: 音频数据
        """
        return self.audio_data
    
    def set_audio_data(self, audio_data, sample_rate, channels):
        """
        设置音频数据
        
        Args:
            audio_data (numpy.ndarray): 音频数据
            sample_rate (int): 采样率
            channels (int): 声道数
        """
        self.audio_data = audio_data
        self.sample_rate = sample_rate
        self.channels = channels
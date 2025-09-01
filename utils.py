#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
工具函数模块
"""

import os
import numpy as np


def normalize_audio(audio_data):
    """
    归一化音频数据
    
    Args:
        audio_data (numpy.ndarray): 音频数据
        
    Returns:
        numpy.ndarray: 归一化后的音频数据
    """
    # 计算最大绝对值
    max_val = np.max(np.abs(audio_data))
    
    # 如果最大值为0，直接返回原数据
    if max_val == 0:
        return audio_data
    
    # 归一化到 [-1, 1] 范围
    normalized = audio_data.astype(np.float32) / max_val
    
    return normalized


def convert_to_mono(audio_data):
    """
    将立体声音频转换为单声道
    
    Args:
        audio_data (numpy.ndarray): 立体声音频数据 (N, 2)
        
    Returns:
        numpy.ndarray: 单声道音频数据 (N,)
    """
    if len(audio_data.shape) == 1:
        return audio_data
    
    # 计算左右声道的平均值
    mono_data = np.mean(audio_data, axis=1)
    
    return mono_data


def convert_to_stereo(audio_data):
    """
    将单声道音频转换为立体声
    
    Args:
        audio_data (numpy.ndarray): 单声道音频数据 (N,)
        
    Returns:
        numpy.ndarray: 立体声音频数据 (N, 2)
    """
    if len(audio_data.shape) > 1 and audio_data.shape[1] == 2:
        return audio_data
    
    # 复制单声道数据到左右两个声道
    stereo_data = np.zeros((len(audio_data), 2))
    stereo_data[:, 0] = audio_data  # 左声道
    stereo_data[:, 1] = audio_data  # 右声道
    
    return stereo_data


def validate_file_path(file_path):
    """
    验证文件路径是否存在且可读
    
    Args:
        file_path (str): 文件路径
        
    Returns:
        bool: 文件是否存在且可读
    """
    return os.path.exists(file_path) and os.access(file_path, os.R_OK)


def get_supported_formats():
    """
    获取支持的音频格式列表
    
    Returns:
        list: 支持的音频格式列表
    """
    return ['wav', 'mp3', 'flac', 'aac', 'ogg']


def format_time(seconds):
    """
    格式化时间显示
    
    Args:
        seconds (float): 秒数
        
    Returns:
        str: 格式化后的时间字符串 (mm:ss)
    """
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes:02d}:{secs:02d}"
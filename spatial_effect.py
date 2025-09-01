#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
环绕声效果处理模块
"""

import numpy as np
from scipy.signal import butter, lfilter
import math
import logging


class SpatialEffectProcessor:
    """环绕声效果处理器"""
    
    def __init__(self):
        """初始化环绕声效果处理器"""
        self.logger = logging.getLogger(__name__)
    
    def apply_spatial_effect(self, audio_data, sample_rate, direction, intensity=1.0, time_point=None):
        """
        应用环绕声效果
         
        Args:
            audio_data (numpy.ndarray): 音频数据
            sample_rate (int): 采样率
            direction (float): 声音方向 (0-360度)
            intensity (float): 效果强度 (0.0-1.0)
            time_point (float): 时间点（秒），用于日志记录
             
        Returns:
            numpy.ndarray: 处理后的音频数据
        """
        # 记录处理日志
        if time_point is not None:
            self.logger.info(f"处理时间点 {time_point:.2f}s 的音频片段，方向: {direction:.1f}°, 强度: {intensity:.2f}")
        else:
            self.logger.info(f"处理音频片段，方向: {direction:.1f}°, 强度: {intensity:.2f}")
         
        # 确保是立体声音频
        if len(audio_data.shape) == 1:
            # 单声道转换为立体声
            stereo_data = np.zeros((len(audio_data), 2))
            stereo_data[:, 0] = audio_data  # 左声道
            stereo_data[:, 1] = audio_data  # 右声道
            audio_data = stereo_data
         
        # 复制数据以避免修改原始数据
        processed_data = audio_data.copy().astype(np.float32)
         
        # 根据方向计算左右声道的处理参数
        # 将方向转换为弧度
        direction_rad = math.radians(direction)
         
        # 计算左右声道的平衡
        # 0度在正前方，90度在右侧，180度在正后方，270度在左侧
        left_gain = 0.5 + 0.5 * math.cos(direction_rad + math.pi/2)
        right_gain = 0.5 + 0.5 * math.cos(direction_rad - math.pi/2)
         
        # 应用强度调整
        left_gain = 0.5 + (left_gain - 0.5) * intensity
        right_gain = 0.5 + (right_gain - 0.5) * intensity
         
        # 记录增益调整
        self.logger.info(f"  左声道增益: {left_gain:.3f}, 右声道增益: {right_gain:.3f}")
         
        # 应用增益
        processed_data[:, 0] *= left_gain
        processed_data[:, 1] *= right_gain
         
        # 添加相位差效果（通过微小延迟实现）
        delay_samples = int(0.001 * sample_rate * math.sin(direction_rad) * intensity)  # 最大1ms延迟
         
        if delay_samples > 0:
            if direction >= 0 and direction < 180:
                # 声音来自右侧，左声道延迟
                processed_data[delay_samples:, 0] = processed_data[:-delay_samples, 0]
                self.logger.info(f"  左声道延迟 {delay_samples} 个采样点")
            else:
                # 声音来自左侧，右声道延迟
                processed_data[delay_samples:, 1] = processed_data[:-delay_samples, 1]
                self.logger.info(f"  右声道延迟 {delay_samples} 个采样点")
        elif delay_samples < 0:
            delay_samples = abs(delay_samples)
            if direction >= 0 and direction < 180:
                # 声音来自右侧，左声道延迟
                processed_data[:-delay_samples, 0] = processed_data[delay_samples:, 0]
                self.logger.info(f"  左声道提前 {delay_samples} 个采样点")
            else:
                # 声音来自左侧，右声道延迟
                processed_data[:-delay_samples, 1] = processed_data[delay_samples:, 1]
                self.logger.info(f"  右声道提前 {delay_samples} 个采样点")
         
        # 应用频率滤波器模拟距离感
        processed_data = self._apply_distance_filter(processed_data, direction, intensity)
         
        # 确保数值在16位整数范围内
        processed_data = np.clip(processed_data, -32768, 32767)
         
        return processed_data.astype(np.int16)
    
    def _apply_distance_filter(self, audio_data, direction, intensity):
        """
        应用距离滤波器模拟远近感
         
        Args:
            audio_data (numpy.ndarray): 音频数据
            direction (float): 声音方向
            intensity (float): 效果强度
             
        Returns:
            numpy.ndarray: 处理后的音频数据
        """
        # 复制数据
        processed_data = audio_data.copy().astype(np.float32)
         
        # 根据方向和强度计算低通滤波器参数
        # 后方的声音应该听起来更闷一些
        direction_factor = abs(math.sin(math.radians(direction)))
        cutoff_freq = 1000 + 3000 * (1 - direction_factor) * intensity
         
        # 应用低通滤波器到左右声道
        processed_data[:, 0] = self._lowpass_filter(processed_data[:, 0], cutoff_freq, 44100)
        processed_data[:, 1] = self._lowpass_filter(processed_data[:, 1], cutoff_freq, 44100)
         
        return processed_data
    
    def _lowpass_filter(self, data, cutoff, fs, order=5):
        """
        应用低通滤波器
         
        Args:
            data (numpy.ndarray): 输入数据
            cutoff (float): 截止频率
            fs (int): 采样率
            order (int): 滤波器阶数
             
        Returns:
            numpy.ndarray: 滤波后的数据
        """
        nyquist = 0.5 * fs
        normal_cutoff = cutoff / nyquist
        b, a = butter(order, normal_cutoff, btype='low', analog=False)
        y = lfilter(b, a, data)
        return y
    
    def create_circular_pan(self, audio_data, sample_rate, rotation_speed=10):
        """
        创建环绕旋转效果
         
        Args:
            audio_data (numpy.ndarray): 音频数据
            sample_rate (int): 采样率
            rotation_speed (float): 旋转速度 (度/秒)
             
        Returns:
            numpy.ndarray: 处理后的音频数据
        """
        # 确保是立体声音频
        if len(audio_data.shape) == 1:
            # 单声道转换为立体声
            stereo_data = np.zeros((len(audio_data), 2))
            stereo_data[:, 0] = audio_data
            stereo_data[:, 1] = audio_data
            audio_data = stereo_data
         
        # 复制数据
        processed_data = audio_data.copy().astype(np.float32)
         
        # 计算每帧的时间间隔
        frame_duration = 1.0 / sample_rate
        angle_increment = rotation_speed * frame_duration
         
        # 对每个采样点应用动态方向变化
        for i in range(len(processed_data)):
            # 计算当前角度 (0-360度)
            angle = (i * angle_increment) % 360
             
            # 转换为弧度
            angle_rad = math.radians(angle)
             
            # 计算左右声道增益
            left_gain = 0.5 + 0.5 * math.cos(angle_rad + math.pi/2)
            right_gain = 0.5 + 0.5 * math.cos(angle_rad - math.pi/2)
             
            # 应用增益
            processed_data[i, 0] *= left_gain
            processed_data[i, 1] *= right_gain
         
        # 确保数值在16位整数范围内
        processed_data = np.clip(processed_data, -32768, 32767)
         
        return processed_data.astype(np.int16)
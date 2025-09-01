#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
AI处理模块，用于解析画面描述并确定声音方向
"""

import json
import re
import math
import logging


class AIProcessor:
    """AI处理器，用于解析画面描述并确定声音方向"""
    
    def __init__(self):
        """初始化AI处理器"""
        # 定义方向关键词映射
        self.direction_keywords = {
            # 前方相关
            "前": 0, "前方": 0, "前面": 0, "正前": 0, "前边": 0,
            # 右前方
            "右前": 45, "右前方": 45, "前右": 45,
            # 右方相关
            "右": 90, "右边": 90, "右侧": 90, "右方": 90,
            # 右后方
            "右后": 135, "右后方": 135, "后右": 135,
            # 后方相关
            "后": 180, "后面": 180, "后方": 180, "后边": 180, "正后": 180,
            # 左后方
            "左后": 225, "左后方": 225, "后左": 225,
            # 左方相关
            "左": 270, "左边": 270, "左侧": 270, "左方": 270,
            # 左前方
            "左前": 315, "左前方": 315, "前左": 315,
        }
        
        # 定义声音类型关键词映射
        self.sound_type_keywords = {
            # 前方声音
            "对话": 0, "人声": 0, "说话": 0, "语音": 0,
            # 周围环境声
            "环境": 90, "背景": 90, "风声": 90, "雨声": 90,
            # 后方声音
            "脚步": 180, "走路": 180, "行走": 180,
            # 特殊方向声音
            "左边": 270, "左侧": 270, "右边": 90, "右侧": 90,
        }
        
        # 初始化日志记录器
        self.logger = logging.getLogger(__name__)
        self.processing_log = []
    
    def parse_scene_description(self, description_text):
        """
        解析场景描述文本，提取时间标记和方向信息
        
        Args:
            description_text (str): 带有时间标记的场景描述文本
            
        Returns:
            list: 包含时间、描述和方向信息的字典列表
        """
        scenes = []
        
        # 分割文本为行
        lines = description_text.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 匹配时间标记 [00:00:00] 或 [00:00] 格式
            time_pattern = r'\[(\d{2}:\d{2}:\d{2}|\d{2}:\d{2})\](.*)'
            match = re.match(time_pattern, line)
            
            if match:
                time_str = match.group(1)
                description = match.group(2).strip()
                
                # 解析时间字符串为秒数
                time_seconds = self._parse_time_string(time_str)
                
                # 分析描述确定方向
                direction = self._analyze_direction(description)
                
                scenes.append({
                    "time": time_seconds,
                    "description": description,
                    "direction": direction
                })
        
        return scenes
    
    def _parse_time_string(self, time_str):
        """
        解析时间字符串为秒数
        
        Args:
            time_str (str): 时间字符串，格式为 "00:00:00" 或 "00:00"
            
        Returns:
            float: 时间（秒）
        """
        parts = time_str.split(':')
        if len(parts) == 3:
            # 格式为 HH:MM:SS
            hours, minutes, seconds = map(int, parts)
            return hours * 3600 + minutes * 60 + seconds
        elif len(parts) == 2:
            # 格式为 MM:SS
            minutes, seconds = map(int, parts)
            return minutes * 60 + seconds
        else:
            return 0
    
    def _analyze_direction(self, description):
        """
        分析描述文本确定声音方向
        
        Args:
            description (str): 场景描述
            
        Returns:
            float: 声音方向（0-360度）
        """
        # 转换为小写便于匹配
        desc_lower = description.lower()
        
        # 查找方向关键词
        for keyword, direction in self.direction_keywords.items():
            if keyword in desc_lower:
                self.logger.info(f"检测到方向关键词 '{keyword}'，对应方向 {direction}°")
                return direction
        
        # 查找声音类型关键词
        for keyword, direction in self.sound_type_keywords.items():
            if keyword in desc_lower:
                self.logger.info(f"检测到声音类型关键词 '{keyword}'，对应方向 {direction}°")
                return direction
        
        # 默认返回前方
        self.logger.info("未检测到方向关键词，使用默认方向 0°（前方）")
        return 0
    
    def create_spatial_map(self, scenes, audio_duration):
        """
        创建时间-方向映射
        
        Args:
            scenes (list): 场景信息列表
            audio_duration (float): 音频总时长（秒）
            
        Returns:
            list: 时间-方向映射点
        """
        if not scenes:
            return []
        
        # 按时间排序
        scenes.sort(key=lambda x: x["time"])
        
        # 创建映射点
        spatial_map = []
        
        # 添加起始点
        if scenes[0]["time"] > 0:
            spatial_map.append({
                "time": 0,
                "direction": scenes[0]["direction"]
            })
        
        # 添加场景点
        for scene in scenes:
            spatial_map.append({
                "time": scene["time"],
                "direction": scene["direction"]
            })
        
        # 添加结束点
        if scenes[-1]["time"] < audio_duration:
            spatial_map.append({
                "time": audio_duration,
                "direction": scenes[-1]["direction"]
            })
        
        # 记录映射信息
        self.logger.info(f"创建空间映射，共 {len(spatial_map)} 个映射点")
        for point in spatial_map:
            self.logger.info(f"  时间 {point['time']:.2f}s，方向 {point['direction']:.1f}°")
        
        return spatial_map
    
    def get_direction_at_time(self, spatial_map, time_point):
        """
        获取指定时间点的声音方向
        
        Args:
            spatial_map (list): 时间-方向映射
            time_point (float): 时间点（秒）
            
        Returns:
            float: 声音方向（0-360度）
        """
        if not spatial_map:
            return 0
        
        # 如果时间点在第一个点之前
        if time_point <= spatial_map[0]["time"]:
            direction = spatial_map[0]["direction"]
            self.logger.info(f"时间点 {time_point:.2f}s 在起始点之前，使用方向 {direction:.1f}°")
            return direction
        
        # 查找时间点所在的区间
        for i in range(len(spatial_map) - 1):
            if spatial_map[i]["time"] <= time_point <= spatial_map[i + 1]["time"]:
                # 线性插值计算方向
                t1 = spatial_map[i]["time"]
                t2 = spatial_map[i + 1]["time"]
                d1 = spatial_map[i]["direction"]
                d2 = spatial_map[i + 1]["direction"]
                
                # 处理角度环绕问题
                if abs(d2 - d1) > 180:
                    if d1 < d2:
                        d1 += 360
                    else:
                        d2 += 360
                
                # 计算插值
                ratio = (time_point - t1) / (t2 - t1)
                direction = d1 + ratio * (d2 - d1)
                
                # 确保方向在0-360范围内
                direction = direction % 360
                
                self.logger.info(f"时间点 {time_point:.2f}s 在区间 [{t1:.2f}s, {t2:.2f}s] 内，插值方向 {direction:.1f}°")
                return direction
        
        # 如果时间点在最后一个点之后
        direction = spatial_map[-1]["direction"]
        self.logger.info(f"时间点 {time_point:.2f}s 在结束点之后，使用方向 {direction:.1f}°")
        return direction
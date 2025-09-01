#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
图形用户界面模块
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import numpy as np
import pygame
import threading
import time
import os

from audio_processor import AudioProcessor
from spatial_effect import SpatialEffectProcessor
from ai_processor import AIProcessor
from utils import format_time


class SpatialAudioGUI:
    """空间音频处理图形界面"""
    
    def __init__(self, root):
        """初始化GUI"""
        self.root = root
        self.root.title("空间音频处理器")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # 初始化音频处理器
        self.audio_processor = AudioProcessor()
        self.spatial_processor = SpatialEffectProcessor()
        self.ai_processor = AIProcessor()
        
        # AI处理相关
        self.scene_description_path = None
        self.spatial_map = None
        
        # 音频播放相关
        self.is_playing = False
        self.play_thread = None
        self.current_position = 0
        self.pygame_initialized = False
        
        # 当前音频文件路径
        self.current_file_path = None
        
        # 创建界面
        self.create_widgets()
        
        # 初始化pygame mixer
        # 创建界面
        self.create_widgets()
        
        # 初始化日志记录
        self.setup_logging()
        
        # 初始化pygame mixer
        self.init_pygame_mixer()
        self.init_pygame_mixer()
    def setup_logging(self):
        """设置日志记录"""
        import logging
        import logging.handlers
        
        # 创建日志记录器
        logger = logging.getLogger()
        logger.setLevel(logging.INFO)
        
        # 创建自定义日志处理器
        class GUILogHandler(logging.Handler):
            def __init__(self, gui_instance):
                super().__init__()
                self.gui_instance = gui_instance
            
            def emit(self, record):
                # 在GUI中显示日志
                self.gui_instance.append_log(self.format(record))
        
        # 添加日志处理器
        handler = GUILogHandler(self)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    def append_log(self, message):
        """在日志文本框中添加消息"""
        self.log_text.config(state="normal")
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.config(state="disabled")
        self.log_text.see(tk.END)  # 滚动到末尾
    
    def init_pygame_mixer(self):
        """初始化pygame mixer"""
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self.pygame_initialized = True
        except Exception as e:
            print(f"初始化pygame mixer失败: {e}")
    
    def create_widgets(self):
        """创建界面控件"""
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # 文件操作区域
        file_frame = ttk.LabelFrame(main_frame, text="文件操作", padding="10")
        file_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)
        
        # 音频文件路径显示
        ttk.Label(file_frame, text="音频文件:").grid(row=0, column=0, sticky=tk.W)
        self.file_path_var = tk.StringVar()
        self.file_path_entry = ttk.Entry(file_frame, textvariable=self.file_path_var, state="readonly")
        self.file_path_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 5))
        
        # 音频浏览按钮
        browse_button = ttk.Button(file_frame, text="浏览", command=self.browse_file)
        browse_button.grid(row=0, column=2, padx=(5, 0))
        
        # 音频加载按钮
        self.load_button = ttk.Button(file_frame, text="加载", command=self.load_audio, state="disabled")
        self.load_button.grid(row=0, column=3, padx=(5, 0))
        
        # 场景描述文件路径显示
        ttk.Label(file_frame, text="场景描述:").grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        self.scene_path_var = tk.StringVar()
        self.scene_path_entry = ttk.Entry(file_frame, textvariable=self.scene_path_var, state="readonly")
        self.scene_path_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(5, 5), pady=(5, 0))
        
        # 场景描述浏览按钮
        scene_browse_button = ttk.Button(file_frame, text="浏览", command=self.browse_scene_description)
        scene_browse_button.grid(row=1, column=2, padx=(5, 0), pady=(5, 0))
        
        # 场景描述加载按钮
        self.load_scene_button = ttk.Button(file_frame, text="加载", command=self.load_scene_description, state="disabled")
        self.load_scene_button.grid(row=1, column=3, padx=(5, 0), pady=(5, 0))
        
        # 音频信息区域
        info_frame = ttk.LabelFrame(main_frame, text="音频信息", padding="10")
        info_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        info_frame.columnconfigure(1, weight=1)
        
        # 采样率
        ttk.Label(info_frame, text="采样率:").grid(row=0, column=0, sticky=tk.W)
        self.sample_rate_var = tk.StringVar(value="N/A")
        ttk.Label(info_frame, textvariable=self.sample_rate_var).grid(row=0, column=1, sticky=tk.W, padx=(5, 0))
        
        # 声道数
        ttk.Label(info_frame, text="声道数:").grid(row=0, column=2, sticky=tk.W, padx=(20, 0))
        self.channels_var = tk.StringVar(value="N/A")
        ttk.Label(info_frame, textvariable=self.channels_var).grid(row=0, column=3, sticky=tk.W, padx=(5, 0))
        
        # 时长
        ttk.Label(info_frame, text="时长:").grid(row=0, column=4, sticky=tk.W, padx=(20, 0))
        self.duration_var = tk.StringVar(value="N/A")
        ttk.Label(info_frame, textvariable=self.duration_var).grid(row=0, column=5, sticky=tk.W, padx=(5, 0))
        
        # 方向控制区域
        direction_frame = ttk.LabelFrame(main_frame, text="方向控制", padding="10")
        direction_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        direction_frame.columnconfigure(1, weight=1)
        
        # 方向选择器 (使用滑块)
        ttk.Label(direction_frame, text="声音方向 (0-360°):").grid(row=0, column=0, sticky=tk.W)
        self.direction_var = tk.DoubleVar(value=0)
        self.direction_scale = ttk.Scale(direction_frame, from_=0, to=360, orient=tk.HORIZONTAL, 
                                         variable=self.direction_var, command=self.on_direction_change)
        self.direction_scale.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 5))
        
        # 方向数值显示
        self.direction_label = ttk.Label(direction_frame, text="0°")
        self.direction_label.grid(row=0, column=2, sticky=tk.W)
        
        # 强度控制
        ttk.Label(direction_frame, text="效果强度:").grid(row=1, column=0, sticky=tk.W, pady=(10, 0))
        self.intensity_var = tk.DoubleVar(value=1.0)
        self.intensity_scale = ttk.Scale(direction_frame, from_=0, to=1, orient=tk.HORIZONTAL, 
                                         variable=self.intensity_var, command=self.on_intensity_change)
        self.intensity_scale.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(5, 5), pady=(10, 0))
        
        # 强度数值显示
        self.intensity_label = ttk.Label(direction_frame, text="1.0")
        self.intensity_label.grid(row=1, column=2, sticky=tk.W, pady=(10, 0))
        
        # 方向可视化
        visualization_frame = ttk.LabelFrame(main_frame, text="方向可视化", padding="10")
        visualization_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 创建方向可视化画布
        self.canvas = tk.Canvas(visualization_frame, width=300, height=300, bg="black")
        self.canvas.grid(row=0, column=0, padx=(0, 20))
        self.draw_direction_visualization()
        
        # 控制按钮区域
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=4, column=0, columnspan=2, pady=(0, 10))
        
        # 播放按钮
        self.play_button = ttk.Button(control_frame, text="播放", command=self.play_audio, state="disabled")
        self.play_button.grid(row=0, column=0, padx=(0, 5))
        
        # 停止按钮
        self.stop_button = ttk.Button(control_frame, text="停止", command=self.stop_audio, state="disabled")
        self.stop_button.grid(row=0, column=1, padx=(5, 5))
        
        # 导出按钮
        self.export_button = ttk.Button(control_frame, text="导出", command=self.export_audio, state="disabled")
        self.export_button.grid(row=0, column=2, padx=(5, 0))
        
        # AI自动处理导出按钮
        self.ai_export_button = ttk.Button(control_frame, text="AI自动导出", command=self.export_ai_processed_audio, state="disabled")
        self.ai_export_button.grid(row=0, column=3, padx=(5, 0))
        
        # 进度条
        progress_frame = ttk.Frame(main_frame)
        progress_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        progress_frame.columnconfigure(0, weight=1)
        
        # 进度标签
        self.progress_var = tk.StringVar(value="00:00 / 00:00")
        self.progress_label = ttk.Label(progress_frame, textvariable=self.progress_var)
        self.progress_label.grid(row=0, column=0, sticky=tk.W)
        
        # 进度条
        self.progress_scale = ttk.Scale(progress_frame, from_=0, to=100, orient=tk.HORIZONTAL, 
                                       command=self.on_progress_change)
        self.progress_scale.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        self.status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        
        # 日志显示区域
        log_frame = ttk.LabelFrame(main_frame, text="处理日志", padding="10")
        log_frame.grid(row=7, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        # 日志文本框
        self.log_text = tk.Text(log_frame, height=10, state="disabled")
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 日志滚动条
        log_scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        log_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.log_text.configure(yscrollcommand=log_scrollbar.set)
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        self.status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.grid(row=8, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        self.status_bar.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
    
    def draw_direction_visualization(self):
        """绘制方向可视化"""
        self.canvas.delete("all")
        
        # 绘制圆形背景
        center_x, center_y = 150, 150
        radius = 100
        self.canvas.create_oval(center_x-radius, center_y-radius, 
                               center_x+radius, center_y+radius, 
                               outline="white", width=2)
        
        # 绘制方向线
        direction = self.direction_var.get()
        angle_rad = np.radians(direction)
        
        # 计算线段终点
        end_x = center_x + radius * np.cos(angle_rad - np.pi/2)
        end_y = center_y + radius * np.sin(angle_rad - np.pi/2)
        
        # 绘制方向线
        self.canvas.create_line(center_x, center_y, end_x, end_y, 
                               fill="red", width=3, arrow=tk.LAST)
        
        # 绘制方向标签
        directions = [(0, "前"), (90, "右"), (180, "后"), (270, "左")]
        for angle, label in directions:
            angle_rad = np.radians(angle)
            text_x = center_x + (radius + 20) * np.cos(angle_rad - np.pi/2)
            text_y = center_y + (radius + 20) * np.sin(angle_rad - np.pi/2)
            self.canvas.create_text(text_x, text_y, text=label, fill="white", font=("Arial", 10))
    
    def on_direction_change(self, value):
        """方向改变回调"""
        direction = int(float(value))
        self.direction_label.config(text=f"{direction}°")
        self.draw_direction_visualization()
    
    def on_intensity_change(self, value):
        """强度改变回调"""
        intensity = float(value)
        self.intensity_label.config(text=f"{intensity:.2f}")
    
    def on_progress_change(self, value):
        """进度条改变回调"""
        # 暂时不实现拖拽功能
        pass
    
    def browse_file(self):
        """浏览音频文件"""
        file_path = filedialog.askopenfilename(
            title="选择音频文件",
            filetypes=[
                ("音频文件", "*.wav *.mp3 *.flac *.aac *.ogg"),
                ("WAV文件", "*.wav"),
                ("MP3文件", "*.mp3"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            self.file_path_var.set(file_path)
            self.load_button.config(state="normal")
            self.current_file_path = file_path
    
    def browse_scene_description(self):
        """浏览场景描述文件"""
        file_path = filedialog.askopenfilename(
            title="选择场景描述文件",
            filetypes=[
                ("文本文件", "*.txt"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            self.scene_path_var.set(file_path)
            self.load_scene_button.config(state="normal")
            self.scene_description_path = file_path
    
    def load_scene_description(self):
        """加载场景描述文件"""
        if not self.scene_description_path:
            messagebox.showwarning("警告", "请先选择场景描述文件")
            return
        
        try:
            self.status_var.set("正在加载场景描述文件...")
            self.root.update()
            
            # 读取场景描述文件
            with open(self.scene_description_path, 'r', encoding='utf-8') as f:
                description_text = f.read()
            
            # 解析场景描述
            scenes = self.ai_processor.parse_scene_description(description_text)
            
            if not scenes:
                messagebox.showwarning("警告", "未解析到有效的场景描述")
                self.status_var.set("场景描述文件加载完成，但未解析到有效场景")
                return
            
            # 创建空间映射
            audio_info = self.audio_processor.get_audio_info()
            if audio_info:
                audio_duration = audio_info['duration']
                self.spatial_map = self.ai_processor.create_spatial_map(scenes, audio_duration)
            
            # 启用AI导出按钮
            if self.current_file_path:
                self.ai_export_button.config(state="normal")
            
            messagebox.showinfo("成功", f"场景描述文件加载成功，共解析到 {len(scenes)} 个场景")
            self.status_var.set("场景描述文件加载成功")
        except Exception as e:
            messagebox.showerror("错误", f"加载场景描述文件时出错: {e}")
            self.status_var.set("加载场景描述文件失败")
    
    def load_audio(self):
        """加载音频文件"""
        if not self.current_file_path:
            messagebox.showwarning("警告", "请先选择音频文件")
            return
        
        try:
            self.status_var.set("正在加载音频文件...")
            self.root.update()
            
            # 加载音频
            success = self.audio_processor.load_audio(self.current_file_path)
            
            if success:
                # 获取音频信息
                info = self.audio_processor.get_audio_info()
                if info:
                    self.sample_rate_var.set(f"{info['sample_rate']} Hz")
                    self.channels_var.set(info['channels'])
                    duration = info['duration']
                    self.duration_var.set(format_time(duration))
                    self.progress_var.set(f"00:00 / {format_time(duration)}")
                
                # 启用相关按钮
                self.play_button.config(state="normal")
                self.export_button.config(state="normal")
                self.status_var.set("音频文件加载成功")
            else:
                messagebox.showerror("错误", "加载音频文件失败")
                self.status_var.set("加载音频文件失败")
        except Exception as e:
            messagebox.showerror("错误", f"加载音频文件时出错: {e}")
            self.status_var.set("加载音频文件失败")
    
    def play_audio(self):
        """播放音频"""
        if not self.pygame_initialized:
            messagebox.showerror("错误", "音频播放器初始化失败")
            return
        
        if self.is_playing:
            return
        
        try:
            # 应用空间效果
            original_data = self.audio_processor.get_audio_data()
            if original_data is None:
                messagebox.showwarning("警告", "请先加载音频文件")
                return
            
            sample_rate = self.audio_processor.sample_rate
            direction = self.direction_var.get()
            intensity = self.intensity_var.get()
            
            self.status_var.set("正在处理音频...")
            self.root.update()
            
            # 应用环绕声效果
            processed_data = self.spatial_processor.apply_spatial_effect(
                original_data, sample_rate, direction, intensity
            )
            
            # 创建临时音频文件用于播放
            temp_file = "temp_processed_audio.wav"
            temp_processor = AudioProcessor()
            temp_processor.set_audio_data(processed_data, sample_rate, 2)
            temp_processor.save_audio(temp_file)
            
            # 加载并播放音频
            pygame.mixer.music.load(temp_file)
            pygame.mixer.music.play()
            
            self.is_playing = True
            self.play_button.config(text="暂停")
            self.stop_button.config(state="normal")
            
            # 启动播放进度监控线程
            self.monitor_playback()
            
            self.status_var.set("正在播放音频...")
        except Exception as e:
            messagebox.showerror("错误", f"播放音频时出错: {e}")
            self.status_var.set("播放音频失败")
    
    def stop_audio(self):
        """停止播放"""
        if self.pygame_initialized:
            pygame.mixer.music.stop()
        
        self.is_playing = False
        self.play_button.config(text="播放")
        self.stop_button.config(state="disabled")
        self.status_var.set("播放已停止")
    
    def monitor_playback(self):
        """监控播放进度"""
        def monitor():
            try:
                while self.is_playing and pygame.mixer.music.get_busy():
                    # 更新进度显示
                    # 这里简化处理，实际应用中可能需要更精确的进度控制
                    time.sleep(0.1)
                
                # 播放结束
                if self.is_playing:
                    self.is_playing = False
                    self.play_button.config(text="播放")
                    self.stop_button.config(state="disabled")
                    self.status_var.set("播放完成")
            except Exception as e:
                print(f"监控播放进度时出错: {e}")
        
        # 在新线程中运行监控
        monitor_thread = threading.Thread(target=monitor, daemon=True)
        monitor_thread.start()
    
    def export_audio(self):
        """导出处理后的音频"""
        if not self.current_file_path:
            messagebox.showwarning("警告", "请先加载音频文件")
            return
        
        try:
            # 获取保存路径
            export_path = filedialog.asksaveasfilename(
                title="导出音频文件",
                defaultextension=".wav",
                filetypes=[
                    ("WAV文件", "*.wav"),
                    ("MP3文件", "*.mp3"),
                    ("所有文件", "*.*")
                ]
            )
            
            if not export_path:
                return
            
            self.status_var.set("正在处理并导出音频...")
            self.root.update()
            
            # 获取原始音频数据
            original_data = self.audio_processor.get_audio_data()
            if original_data is None:
                messagebox.showwarning("警告", "音频数据不可用")
                return
            
            sample_rate = self.audio_processor.sample_rate
            direction = self.direction_var.get()
            intensity = self.intensity_var.get()
            
            # 应用环绕声效果
            processed_data = self.spatial_processor.apply_spatial_effect(
                original_data, sample_rate, direction, intensity
            )
            
            # 保存处理后的音频
            export_processor = AudioProcessor()
            export_processor.set_audio_data(processed_data, sample_rate, 2)
            success = export_processor.save_audio(export_path)
            
            if success:
                messagebox.showinfo("成功", f"音频已导出到: {export_path}")
                self.status_var.set("音频导出成功")
            else:
                messagebox.showerror("错误", "导出音频文件失败")
                self.status_var.set("音频导出失败")
        except Exception as e:
            messagebox.showerror("错误", f"导出音频时出错: {e}")
            self.status_var.set("音频导出失败")
    
    def export_ai_processed_audio(self):
        """AI自动处理并导出音频"""
        if not self.current_file_path:
            messagebox.showwarning("警告", "请先加载音频文件")
            return
        
        if not self.spatial_map:
            messagebox.showwarning("警告", "请先加载场景描述文件")
            return
        
        try:
            # 获取保存路径
            export_path = filedialog.asksaveasfilename(
                title="导出AI处理音频文件",
                defaultextension=".wav",
                filetypes=[
                    ("WAV文件", "*.wav"),
                    ("MP3文件", "*.mp3"),
                    ("所有文件", "*.*")
                ]
            )
            
            if not export_path:
                return
            
            self.status_var.set("正在AI处理并导出音频...")
            self.root.update()
            
            # 获取原始音频数据
            original_data = self.audio_processor.get_audio_data()
            if original_data is None:
                messagebox.showwarning("警告", "音频数据不可用")
                return
            
            sample_rate = self.audio_processor.sample_rate
            
            # 创建处理后的音频数据
            processed_data = original_data.copy().astype(np.float32)
            
            # 如果是单声道，转换为立体声
            if len(processed_data.shape) == 1:
                stereo_data = np.zeros((len(processed_data), 2))
                stereo_data[:, 0] = processed_data
                stereo_data[:, 1] = processed_data
                processed_data = stereo_data
            
            # 按时间段应用空间效果
            chunk_size = int(sample_rate * 0.1)  # 100ms chunks
            intensity = self.intensity_var.get()
            
            for i in range(0, len(processed_data), chunk_size):
                # 计算当前时间点
                current_time = i / sample_rate
                
                # 获取当前时间点的方向
                direction = self.ai_processor.get_direction_at_time(self.spatial_map, current_time)
                
                # 处理当前块
                end_idx = min(i + chunk_size, len(processed_data))
                chunk = processed_data[i:end_idx]
                
                # 应用空间效果到当前块
                chunk_processed = self.spatial_processor.apply_spatial_effect(
                    chunk, sample_rate, direction, intensity
                )
                
                # 将处理后的块写回
                processed_data[i:end_idx] = chunk_processed
            
            # 转换为整数格式
            processed_data = np.clip(processed_data, -32768, 32767).astype(np.int16)
            
            # 保存处理后的音频
            export_processor = AudioProcessor()
            export_processor.set_audio_data(processed_data, sample_rate, 2)
            success = export_processor.save_audio(export_path)
            
            if success:
                messagebox.showinfo("成功", f"AI处理音频已导出到: {export_path}")
                self.status_var.set("AI音频导出成功")
            else:
                messagebox.showerror("错误", "导出AI处理音频文件失败")
                self.status_var.set("AI音频导出失败")
        except Exception as e:
            messagebox.showerror("错误", f"导出AI处理音频时出错: {e}")
            self.status_var.set("AI音频导出失败")
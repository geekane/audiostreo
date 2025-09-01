#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
空间音频处理器主程序
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gui import SpatialAudioGUI
import tkinter as tk
from tkinter import messagebox


def main():
    """主函数"""
    try:
        # 创建主窗口
        root = tk.Tk()
        app = SpatialAudioGUI(root)
        root.mainloop()
    except Exception as e:
        print(f"程序运行出错: {e}")
        messagebox.showerror("错误", f"程序运行出错: {e}")


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TUIDashboard - Terminal User Interface Dashboard
终端用户界面仪表盘
"""

import os
import sys
import time
import threading
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class DashboardMode(Enum):
    """仪表盘模式"""
    SYNC = "sync"           # 同步模式
    WATCH = "watch"         # 监控模式
    STATUS = "status"       # 状态模式
    LOGS = "logs"           # 日志模式


@dataclass
class ProgressInfo:
    """进度信息"""
    current: int = 0
    total: int = 0
    current_file: str = ""
    bytes_transferred: int = 0
    total_bytes: int = 0
    speed: float = 0.0  # MB/s
    eta: float = 0.0    # 预计剩余时间（秒）


class TUIDashboard:
    """
    终端用户界面仪表盘
    
    提供实时可视化的同步进度、状态监控和日志显示。
    纯Python实现，无需外部依赖。
    
    特性：
    - 实时进度显示
    - 文件传输速度计算
    - 彩色输出支持
    - 多种显示模式
    - 交互式操作
    """
    
    # ANSI颜色代码
    COLORS = {
        "reset": "\033[0m",
        "bold": "\033[1m",
        "dim": "\033[2m",
        "red": "\033[31m",
        "green": "\033[32m",
        "yellow": "\033[33m",
        "blue": "\033[34m",
        "magenta": "\033[35m",
        "cyan": "\033[36m",
        "white": "\033[37m",
        "bg_red": "\033[41m",
        "bg_green": "\033[42m",
        "bg_yellow": "\033[43m",
        "bg_blue": "\033[44m",
    }
    
    # 进度条字符
    PROGRESS_CHARS = ["█", "▓", "▒", "░", " "]
    
    def __init__(
        self,
        title: str = "FileFlow-Sync Dashboard",
        refresh_rate: float = 0.1,
        color_output: bool = True
    ):
        """
        初始化仪表盘
        
        Args:
            title: 仪表盘标题
            refresh_rate: 刷新率（秒）
            color_output: 是否使用彩色输出
        """
        self.title = title
        self.refresh_rate = refresh_rate
        self.color_output = color_output and self._supports_color()
        
        self.mode = DashboardMode.STATUS
        self.progress = ProgressInfo()
        self.status_messages: List[str] = []
        self.log_messages: List[str] = []
        self.stats: Dict[str, Any] = {}
        
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._lock = threading.Lock()
        
        # 终端大小
        self._terminal_width = 80
        self._terminal_height = 24
        self._update_terminal_size()
    
    def _supports_color(self) -> bool:
        """检查终端是否支持彩色输出"""
        # 检查环境变量
        if os.environ.get("NO_COLOR"):
            return False
        if os.environ.get("TERM") == "dumb":
            return False
        # 检查是否是TTY
        return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()
    
    def _update_terminal_size(self) -> None:
        """更新终端大小"""
        try:
            size = os.get_terminal_size()
            self._terminal_width = size.columns
            self._terminal_height = size.lines
        except (OSError, AttributeError):
            pass
    
    def _color(self, text: str, color: str) -> str:
        """添加颜色"""
        if self.color_output and color in self.COLORS:
            return f"{self.COLORS[color]}{text}{self.COLORS['reset']}"
        return text
    
    def _clear_screen(self) -> None:
        """清屏"""
        print("\033[2J\033[H", end="")
    
    def _move_cursor(self, row: int, col: int) -> None:
        """移动光标"""
        print(f"\033[{row};{col}H", end="")
    
    def _hide_cursor(self) -> None:
        """隐藏光标"""
        print("\033[?25l", end="")
    
    def _show_cursor(self) -> None:
        """显示光标"""
        print("\033[?25h", end="")
    
    def _draw_box(self, x: int, y: int, width: int, height: int, title: str = "") -> None:
        """绘制边框"""
        # 顶部
        top = "┌" + "─" * (width - 2) + "┐"
        if title:
            title_str = f" {title} "
            title_pos = (width - len(title_str)) // 2
            top = top[:title_pos] + title_str + top[title_pos + len(title_str):]
        self._move_cursor(y, x)
        print(top)
        
        # 中间行
        for i in range(1, height - 1):
            self._move_cursor(y + i, x)
            print("│" + " " * (width - 2) + "│")
        
        # 底部
        self._move_cursor(y + height - 1, x)
        print("└" + "─" * (width - 2) + "┘")
    
    def _draw_progress_bar(self, x: int, y: int, width: int, progress: float, label: str = "") -> None:
        """绘制进度条"""
        if progress < 0:
            progress = 0
        elif progress > 1:
            progress = 1
        
        filled = int(width * progress)
        empty = width - filled
        
        bar = self.PROGRESS_CHARS[0] * filled + self.PROGRESS_CHARS[-1] * empty
        
        self._move_cursor(y, x)
        percentage = f"{progress * 100:.1f}%"
        
        if label:
            print(f"{label}: [{self._color(bar, 'cyan')}] {percentage}")
        else:
            print(f"[{self._color(bar, 'cyan')}] {percentage}")
    
    def _format_size(self, size: int) -> str:
        """格式化文件大小"""
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} PB"
    
    def _format_time(self, seconds: float) -> str:
        """格式化时间"""
        if seconds < 60:
            return f"{seconds:.0f}s"
        elif seconds < 3600:
            minutes = seconds / 60
            return f"{minutes:.0f}m {seconds % 60:.0f}s"
        else:
            hours = seconds / 3600
            minutes = (seconds % 3600) / 60
            return f"{hours:.0f}h {minutes:.0f}m"
    
    def update_progress(
        self,
        current: int,
        total: int,
        current_file: str = "",
        bytes_transferred: int = 0,
        total_bytes: int = 0
    ) -> None:
        """更新进度信息"""
        with self._lock:
            self.progress.current = current
            self.progress.total = total
            self.progress.current_file = current_file
            self.progress.bytes_transferred = bytes_transferred
            self.progress.total_bytes = total_bytes
            
            # 计算速度和ETA
            if bytes_transferred > 0 and total_bytes > 0:
                progress_ratio = bytes_transferred / total_bytes
                if progress_ratio > 0:
                    elapsed = time.time() - getattr(self, "_start_time", time.time())
                    if elapsed > 0:
                        self.progress.speed = (bytes_transferred / elapsed) / (1024 * 1024)
                        remaining_bytes = total_bytes - bytes_transferred
                        if self.progress.speed > 0:
                            self.progress.eta = (remaining_bytes / (self.progress.speed * 1024 * 1024))
    
    def add_status(self, message: str, color: str = "white") -> None:
        """添加状态消息"""
        with self._lock:
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.status_messages.append(f"[{timestamp}] {message}")
            # 保留最近100条
            if len(self.status_messages) > 100:
                self.status_messages = self.status_messages[-100:]
    
    def add_log(self, message: str, level: str = "INFO") -> None:
        """添加日志消息"""
        with self._lock:
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.log_messages.append(f"[{timestamp}] [{level}] {message}")
            # 保留最近50条
            if len(self.log_messages) > 50:
                self.log_messages = self.log_messages[-50:]
    
    def set_stats(self, stats: Dict[str, Any]) -> None:
        """设置统计信息"""
        with self._lock:
            self.stats = stats
    
    def _render_header(self) -> None:
        """渲染头部"""
        self._move_cursor(1, 1)
        header = self._color(f"  {self.title}  ", "bold")
        print(f"{header.center(self._terminal_width)}")
        
        # 分隔线
        print("─" * self._terminal_width)
    
    def _render_sync_mode(self) -> None:
        """渲染同步模式"""
        row = 3
        
        # 进度条
        if self.progress.total > 0:
            progress = self.progress.current / self.progress.total
            self._move_cursor(row, 2)
            self._draw_progress_bar(2, row, self._terminal_width - 4, progress, "Progress")
            row += 2
        
        # 当前文件
        if self.progress.current_file:
            self._move_cursor(row, 2)
            file_display = self.progress.current_file
            if len(file_display) > self._terminal_width - 20:
                file_display = "..." + file_display[-(self._terminal_width - 23):]
            print(f"File: {self._color(file_display, 'yellow')}")
            row += 1
        
        # 统计信息
        self._move_cursor(row, 2)
        print(f"Files: {self._color(str(self.progress.current), 'green')}/{self.progress.total}")
        
        self._move_cursor(row, self._terminal_width // 2)
        print(f"Size: {self._color(self._format_size(self.progress.bytes_transferred), 'cyan')}")
        row += 1
        
        # 速度和ETA
        if self.progress.speed > 0:
            self._move_cursor(row, 2)
            print(f"Speed: {self._color(f'{self.progress.speed:.2f} MB/s', 'magenta')}")
            
            self._move_cursor(row, self._terminal_width // 2)
            if self.progress.eta > 0:
                print(f"ETA: {self._color(self._format_time(self.progress.eta), 'blue')}")
            row += 1
        
        # 状态消息
        row += 1
        self._move_cursor(row, 2)
        print(self._color("─" * (self._terminal_width - 4), "dim"))
        row += 1
        
        for msg in self.status_messages[-(self._terminal_height - row - 2):]:
            self._move_cursor(row, 2)
            print(msg[:self._terminal_width - 4])
            row += 1
    
    def _render_status_mode(self) -> None:
        """渲染状态模式"""
        row = 3
        
        # 统计信息
        if self.stats:
            self._move_cursor(row, 2)
            print(self._color("Statistics", "bold"))
            row += 1
            
            for key, value in self.stats.items():
                self._move_cursor(row, 4)
                if isinstance(value, (int, float)):
                    if "bytes" in key.lower() or "size" in key.lower():
                        value_str = self._format_size(int(value))
                    elif "time" in key.lower() or "duration" in key.lower():
                        value_str = self._format_time(float(value))
                    else:
                        value_str = str(value)
                else:
                    value_str = str(value)
                
                print(f"{key}: {self._color(value_str, 'cyan')}")
                row += 1
        
        row += 1
        
        # 状态消息
        self._move_cursor(row, 2)
        print(self._color("Recent Activity", "bold"))
        row += 1
        
        self._move_cursor(row, 2)
        print(self._color("─" * (self._terminal_width - 4), "dim"))
        row += 1
        
        for msg in self.status_messages[-(self._terminal_height - row - 2):]:
            self._move_cursor(row, 2)
            print(msg[:self._terminal_width - 4])
            row += 1
    
    def _render_logs_mode(self) -> None:
        """渲染日志模式"""
        row = 3
        
        self._move_cursor(row, 2)
        print(self._color("Log Messages", "bold"))
        row += 1
        
        self._move_cursor(row, 2)
        print(self._color("─" * (self._terminal_width - 4), "dim"))
        row += 1
        
        for msg in self.log_messages[-(self._terminal_height - row - 2):]:
            self._move_cursor(row, 2)
            # 根据日志级别着色
            if "[ERROR]" in msg or "[CRITICAL]" in msg:
                print(self._color(msg[:self._terminal_width - 4], "red"))
            elif "[WARNING]" in msg:
                print(self._color(msg[:self._terminal_width - 4], "yellow"))
            elif "[DEBUG]" in msg:
                print(self._color(msg[:self._terminal_width - 4], "dim"))
            else:
                print(msg[:self._terminal_width - 4])
            row += 1
    
    def _render_footer(self) -> None:
        """渲染底部"""
        row = self._terminal_height - 1
        self._move_cursor(row, 1)
        print("─" * self._terminal_width)
        
        self._move_cursor(row + 1, 2)
        mode_str = f"Mode: {self.mode.value.upper()}"
        print(self._color(mode_str, "bold") + "  " + self._color("Press 'q' to quit, 'h' for help", "dim"))
    
    def _render(self) -> None:
        """渲染整个界面"""
        self._update_terminal_size()
        self._clear_screen()
        
        self._render_header()
        
        if self.mode == DashboardMode.SYNC:
            self._render_sync_mode()
        elif self.mode == DashboardMode.STATUS:
            self._render_status_mode()
        elif self.mode == DashboardMode.LOGS:
            self._render_logs_mode()
        
        self._render_footer()
        sys.stdout.flush()
    
    def _render_loop(self) -> None:
        """渲染循环"""
        self._start_time = time.time()
        
        while self._running:
            with self._lock:
                self._render()
            time.sleep(self.refresh_rate)
    
    def start(self) -> None:
        """启动仪表盘"""
        if self._running:
            return
        
        self._running = True
        self._hide_cursor()
        
        self._thread = threading.Thread(target=self._render_loop, daemon=True)
        self._thread.start()
    
    def stop(self) -> None:
        """停止仪表盘"""
        self._running = False
        
        if self._thread:
            self._thread.join(timeout=1.0)
            self._thread = None
        
        self._show_cursor()
        self._clear_screen()
    
    def set_mode(self, mode: DashboardMode) -> None:
        """设置显示模式"""
        with self._lock:
            self.mode = mode
    
    def is_running(self) -> bool:
        """检查是否正在运行"""
        return self._running
    
    def __enter__(self):
        """上下文管理器入口"""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.stop()
        return False

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FileWatcher - Real-time file change monitoring
实时文件变更监控器
"""

import os
import time
import threading
from pathlib import Path
from typing import Dict, Set, Callable, Optional, List
from dataclasses import dataclass
from enum import Enum
from datetime import datetime
import hashlib


class WatchEvent(Enum):
    """监控事件类型"""
    CREATED = "created"
    MODIFIED = "modified"
    DELETED = "deleted"
    MOVED = "moved"


@dataclass
class FileChangeEvent:
    """文件变更事件"""
    event_type: WatchEvent
    path: str
    old_path: Optional[str] = None  # 用于移动事件
    timestamp: str = ""
    is_dir: bool = False
    
    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()


class FileWatcher:
    """
    实时文件监控器
    
    基于轮询的轻量级文件监控实现，无需外部依赖。
    支持递归监控目录，检测文件创建、修改、删除事件。
    
    特性：
    - 零依赖实现
    - 支持递归监控
    - 可配置轮询间隔
    - 支持排除模式
    - 事件回调支持
    """
    
    def __init__(
        self,
        watch_path: str,
        callback: Optional[Callable[[FileChangeEvent], None]] = None,
        poll_interval: float = 1.0,
        excludes: Optional[Set[str]] = None
    ):
        """
        初始化文件监控器
        
        Args:
            watch_path: 要监控的路径
            callback: 事件回调函数
            poll_interval: 轮询间隔（秒）
            excludes: 排除模式集合
        """
        self.watch_path = Path(watch_path).resolve()
        self.callback = callback
        self.poll_interval = poll_interval
        self.excludes = excludes or {
            ".git", ".svn", "__pycache__", "node_modules",
            ".DS_Store", "Thumbs.db", ".fileflow-sync"
        }
        
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._snapshot: Dict[str, float] = {}
        self._lock = threading.Lock()
        
    def _should_exclude(self, path: Path) -> bool:
        """检查路径是否应该被排除"""
        name = path.name
        for pattern in self.excludes:
            if pattern.startswith("*"):
                if name.endswith(pattern[1:]):
                    return True
            elif pattern == name:
                return True
        return False
    
    def _take_snapshot(self) -> Dict[str, float]:
        """获取当前文件快照"""
        snapshot = {}
        
        if not self.watch_path.exists():
            return snapshot
            
        for item in self.watch_path.rglob("*"):
            if self._should_exclude(item):
                continue
                
            try:
                rel_path = str(item.relative_to(self.watch_path))
                if item.is_file():
                    stat = item.stat()
                    # 使用大小和修改时间作为指纹
                    snapshot[rel_path] = hash((stat.st_size, stat.st_mtime))
            except (OSError, ValueError):
                continue
                
        return snapshot
    
    def _detect_changes(
        self,
        old_snapshot: Dict[str, float],
        new_snapshot: Dict[str, float]
    ) -> List[FileChangeEvent]:
        """检测文件变更"""
        events = []
        
        old_paths = set(old_snapshot.keys())
        new_paths = set(new_snapshot.keys())
        
        # 新增文件
        for path in new_paths - old_paths:
            events.append(FileChangeEvent(
                event_type=WatchEvent.CREATED,
                path=path,
                is_dir=False
            ))
        
        # 删除文件
        for path in old_paths - new_paths:
            events.append(FileChangeEvent(
                event_type=WatchEvent.DELETED,
                path=path,
                is_dir=False
            ))
        
        # 修改文件
        for path in old_paths & new_paths:
            if old_snapshot[path] != new_snapshot[path]:
                events.append(FileChangeEvent(
                    event_type=WatchEvent.MODIFIED,
                    path=path,
                    is_dir=False
                ))
        
        return events
    
    def _watch_loop(self) -> None:
        """监控循环"""
        self._snapshot = self._take_snapshot()
        
        while self._running:
            time.sleep(self.poll_interval)
            
            if not self._running:
                break
                
            new_snapshot = self._take_snapshot()
            
            with self._lock:
                changes = self._detect_changes(self._snapshot, new_snapshot)
                self._snapshot = new_snapshot
            
            # 触发回调
            for event in changes:
                if self.callback:
                    try:
                        self.callback(event)
                    except Exception:
                        pass
    
    def start(self) -> None:
        """启动监控"""
        if self._running:
            return
            
        self._running = True
        self._thread = threading.Thread(target=self._watch_loop, daemon=True)
        self._thread.start()
    
    def stop(self) -> None:
        """停止监控"""
        self._running = False
        if self._thread:
            self._thread.join(timeout=2.0)
            self._thread = None
    
    def is_running(self) -> bool:
        """检查是否正在运行"""
        return self._running
    
    def get_current_snapshot(self) -> Dict[str, float]:
        """获取当前快照"""
        with self._lock:
            return self._snapshot.copy()
    
    def __enter__(self):
        """上下文管理器入口"""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.stop()
        return False

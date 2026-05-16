#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AuditLogger - Comprehensive audit logging system
完整审计日志系统
"""

import os
import json
import threading
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
import hashlib


class LogLevel(Enum):
    """日志级别"""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AuditEventType(Enum):
    """审计事件类型"""
    SYNC_STARTED = "sync_started"
    SYNC_COMPLETED = "sync_completed"
    SYNC_FAILED = "sync_failed"
    FILE_COPIED = "file_copied"
    FILE_DELETED = "file_deleted"
    FILE_SKIPPED = "file_skipped"
    CONFLICT_DETECTED = "conflict_detected"
    CONFLICT_RESOLVED = "conflict_resolved"
    ROLLBACK = "rollback"
    CONFIG_CHANGED = "config_changed"


@dataclass
class AuditEntry:
    """审计条目"""
    timestamp: str
    event_type: str
    level: str
    message: str
    details: Dict[str, Any] = field(default_factory=dict)
    session_id: str = ""
    user: str = ""
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict())


class AuditLogger:
    """
    审计日志记录器
    
    提供完整的操作审计日志功能，支持多种输出格式。
    所有同步操作都可追溯，便于问题排查和合规审计。
    
    特性：
    - 结构化日志记录
    - 多输出目标支持
    - 日志轮转支持
    - 会话追踪
    - 日志搜索功能
    """
    
    # 默认日志目录
    DEFAULT_LOG_DIR = ".fileflow-sync/logs"
    # 默认最大日志文件大小 (10MB)
    DEFAULT_MAX_SIZE = 10 * 1024 * 1024
    # 默认保留日志文件数
    DEFAULT_MAX_FILES = 10
    
    def __init__(
        self,
        log_dir: Optional[str] = None,
        session_id: Optional[str] = None,
        max_size: int = DEFAULT_MAX_SIZE,
        max_files: int = DEFAULT_MAX_FILES,
        console_output: bool = True
    ):
        """
        初始化审计日志记录器
        
        Args:
            log_dir: 日志目录路径
            session_id: 会话ID（None则自动生成）
            max_size: 单个日志文件最大大小
            max_files: 最大保留日志文件数
            console_output: 是否输出到控制台
        """
        self.log_dir = Path(log_dir) if log_dir else Path(self.DEFAULT_LOG_DIR)
        self.max_size = max_size
        self.max_files = max_files
        self.console_output = console_output
        
        # 生成会话ID
        self.session_id = session_id or self._generate_session_id()
        
        # 日志文件路径
        self.log_file = self.log_dir / f"audit_{datetime.now().strftime('%Y%m%d')}.jsonl"
        
        # 内存日志缓存
        self._entries: List[AuditEntry] = []
        self._lock = threading.Lock()
        
        # 确保日志目录存在
        self.log_dir.mkdir(parents=True, exist_ok=True)
    
    def _generate_session_id(self) -> str:
        """生成会话ID"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        random_part = hashlib.md5(str(os.urandom(8)).encode()).hexdigest()[:8]
        return f"{timestamp}_{random_part}"
    
    def _rotate_log(self) -> None:
        """日志轮转"""
        if not self.log_file.exists():
            return
            
        if self.log_file.stat().st_size >= self.max_size:
            # 重命名当前日志文件
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            rotated = self.log_file.with_suffix(f".{timestamp}.jsonl")
            self.log_file.rename(rotated)
            
            # 清理旧日志文件
            log_files = sorted(
                self.log_dir.glob("audit_*.jsonl"),
                key=lambda p: p.stat().st_mtime,
                reverse=True
            )
            
            for old_file in log_files[self.max_files:]:
                old_file.unlink()
    
    def log(
        self,
        event_type: AuditEventType,
        message: str,
        level: LogLevel = LogLevel.INFO,
        details: Optional[Dict[str, Any]] = None
    ) -> AuditEntry:
        """
        记录审计日志
        
        Args:
            event_type: 事件类型
            message: 日志消息
            level: 日志级别
            details: 详细信息
            
        Returns:
            审计条目
        """
        entry = AuditEntry(
            timestamp=datetime.now().isoformat(),
            event_type=event_type.value,
            level=level.value,
            message=message,
            details=details or {},
            session_id=self.session_id
        )
        
        with self._lock:
            self._entries.append(entry)
            
            # 写入文件
            self._rotate_log()
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(entry.to_json() + "\n")
            
            # 控制台输出
            if self.console_output:
                self._print_entry(entry)
        
        return entry
    
    def _print_entry(self, entry: AuditEntry) -> None:
        """打印日志条目到控制台"""
        level_colors = {
            "debug": "\033[36m",     # 青色
            "info": "\033[32m",      # 绿色
            "warning": "\033[33m",   # 黄色
            "error": "\033[31m",     # 红色
            "critical": "\033[35m"   # 紫色
        }
        reset = "\033[0m"
        
        color = level_colors.get(entry.level, "")
        print(f"{color}[{entry.level.upper()}]{reset} {entry.timestamp} - {entry.message}")
    
    def info(self, event_type: AuditEventType, message: str, details: Optional[Dict] = None) -> AuditEntry:
        """记录INFO级别日志"""
        return self.log(event_type, message, LogLevel.INFO, details)
    
    def warning(self, event_type: AuditEventType, message: str, details: Optional[Dict] = None) -> AuditEntry:
        """记录WARNING级别日志"""
        return self.log(event_type, message, LogLevel.WARNING, details)
    
    def error(self, event_type: AuditEventType, message: str, details: Optional[Dict] = None) -> AuditEntry:
        """记录ERROR级别日志"""
        return self.log(event_type, message, LogLevel.ERROR, details)
    
    def debug(self, event_type: AuditEventType, message: str, details: Optional[Dict] = None) -> AuditEntry:
        """记录DEBUG级别日志"""
        return self.log(event_type, message, LogLevel.DEBUG, details)
    
    def get_entries(
        self,
        event_type: Optional[AuditEventType] = None,
        level: Optional[LogLevel] = None,
        since: Optional[datetime] = None,
        limit: int = 100
    ) -> List[AuditEntry]:
        """
        获取日志条目
        
        Args:
            event_type: 过滤事件类型
            level: 过滤日志级别
            since: 过滤起始时间
            limit: 返回条目数量限制
            
        Returns:
            日志条目列表
        """
        entries = self._entries
        
        if event_type:
            entries = [e for e in entries if e.event_type == event_type.value]
        
        if level:
            entries = [e for e in entries if e.level == level.value]
        
        if since:
            entries = [
                e for e in entries 
                if datetime.fromisoformat(e.timestamp) >= since
            ]
        
        return entries[-limit:]
    
    def search(self, keyword: str) -> List[AuditEntry]:
        """
        搜索日志
        
        Args:
            keyword: 搜索关键词
            
        Returns:
            匹配的日志条目
        """
        keyword_lower = keyword.lower()
        return [
            e for e in self._entries
            if keyword_lower in e.message.lower() or
               keyword_lower in json.dumps(e.details).lower()
        ]
    
    def export(self, output_path: str, format: str = "json") -> None:
        """
        导出日志
        
        Args:
            output_path: 输出文件路径
            format: 输出格式 (json, csv, txt)
        """
        output = Path(output_path)
        
        if format == "json":
            with open(output, "w", encoding="utf-8") as f:
                json.dump([e.to_dict() for e in self._entries], f, indent=2, ensure_ascii=False)
        
        elif format == "csv":
            import csv
            with open(output, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["timestamp", "event_type", "level", "message", "details"])
                for entry in self._entries:
                    writer.writerow([
                        entry.timestamp,
                        entry.event_type,
                        entry.level,
                        entry.message,
                        json.dumps(entry.details)
                    ])
        
        elif format == "txt":
            with open(output, "w", encoding="utf-8") as f:
                for entry in self._entries:
                    f.write(f"[{entry.timestamp}] [{entry.level.upper()}] {entry.event_type}: {entry.message}\n")
    
    def get_session_summary(self) -> Dict:
        """
        获取当前会话摘要
        
        Returns:
            会话摘要信息
        """
        if not self._entries:
            return {"session_id": self.session_id, "entries": 0}
        
        first_entry = self._entries[0]
        last_entry = self._entries[-1]
        
        event_counts = {}
        for entry in self._entries:
            event_counts[entry.event_type] = event_counts.get(entry.event_type, 0) + 1
        
        return {
            "session_id": self.session_id,
            "start_time": first_entry.timestamp,
            "end_time": last_entry.timestamp,
            "total_entries": len(self._entries),
            "event_counts": event_counts,
            "error_count": sum(1 for e in self._entries if e.level in ("error", "critical"))
        }
    
    def clear(self) -> None:
        """清空内存中的日志缓存"""
        with self._lock:
            self._entries.clear()

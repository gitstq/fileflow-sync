#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FileFlow-Sync - Lightweight Intelligent File Synchronization & Version Management CLI Engine
轻量级文件智能同步与版本管理CLI引擎

Author: FileFlow-Sync Team
License: MIT
Version: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "FileFlow-Sync Team"
__description__ = "Lightweight Intelligent File Synchronization & Version Management CLI Engine"

from .sync_engine import SyncEngine
from .file_watcher import FileWatcher
from .conflict_resolver import ConflictResolver
from .audit_logger import AuditLogger
from .tui_dashboard import TUIDashboard

__all__ = [
    "SyncEngine",
    "FileWatcher", 
    "ConflictResolver",
    "AuditLogger",
    "TUIDashboard",
]

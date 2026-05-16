#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tests for FileFlow-Sync
"""

import os
import sys
import json
import shutil
import tempfile
import unittest
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fileflow_sync.sync_engine import SyncEngine, SyncMode, FileInfo
from fileflow_sync.file_watcher import FileWatcher, WatchEvent, FileChangeEvent
from fileflow_sync.conflict_resolver import ConflictResolver, ConflictStrategy, ConflictType
from fileflow_sync.audit_logger import AuditLogger, AuditEventType, LogLevel


class TestSyncEngine(unittest.TestCase):
    """测试同步引擎"""
    
    def setUp(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.source = Path(self.temp_dir) / "source"
        self.target = Path(self.temp_dir) / "target"
        
        self.source.mkdir(parents=True)
        self.target.mkdir(parents=True)
    
    def tearDown(self):
        """清理测试环境"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_compute_file_hash(self):
        """测试文件哈希计算"""
        test_file = self.source / "test.txt"
        test_file.write_text("Hello, World!")
        
        engine = SyncEngine(str(self.source), str(self.target))
        hash_value = engine._compute_file_hash(test_file)
        
        self.assertIsInstance(hash_value, str)
        self.assertEqual(len(hash_value), 64)  # SHA256 produces 64 hex chars
    
    def test_scan_directory(self):
        """测试目录扫描"""
        # 创建测试文件
        (self.source / "file1.txt").write_text("content1")
        (self.source / "file2.txt").write_text("content2")
        (self.source / "subdir").mkdir()
        (self.source / "subdir" / "file3.txt").write_text("content3")
        
        engine = SyncEngine(str(self.source), str(self.target))
        files = engine._scan_directory(self.source)
        
        self.assertIn("file1.txt", files)
        self.assertIn("file2.txt", files)
        self.assertIn("subdir/file3.txt", files)
        self.assertIn("subdir", files)
    
    def test_mirror_sync(self):
        """测试镜像同步"""
        # 创建源文件
        (self.source / "file1.txt").write_text("content1")
        (self.source / "file2.txt").write_text("content2")
        
        engine = SyncEngine(str(self.source), str(self.target), mode=SyncMode.MIRROR)
        stats = engine.sync()
        
        self.assertTrue((self.target / "file1.txt").exists())
        self.assertTrue((self.target / "file2.txt").exists())
        self.assertEqual(stats.files_copied, 2)
    
    def test_incremental_sync(self):
        """测试增量同步"""
        # 第一次同步
        (self.source / "file1.txt").write_text("content1")
        engine = SyncEngine(str(self.source), str(self.target), mode=SyncMode.INCREMENTAL)
        engine.sync()
        
        # 添加新文件
        (self.source / "file2.txt").write_text("content2")
        stats = SyncEngine(str(self.source), str(self.target), mode=SyncMode.INCREMENTAL).sync()
        
        self.assertEqual(stats.files_copied, 1)
    
    def test_dry_run(self):
        """测试模拟运行"""
        (self.source / "file1.txt").write_text("content1")
        
        engine = SyncEngine(str(self.source), str(self.target), dry_run=True)
        stats = engine.sync()
        
        # 模拟运行不应创建实际文件
        self.assertFalse((self.target / "file1.txt").exists())
        self.assertEqual(stats.files_copied, 1)
    
    def test_exclude_patterns(self):
        """测试排除模式"""
        (self.source / "file.txt").write_text("content")
        (self.source / ".git").mkdir()
        (self.source / ".git" / "config").write_text("git config")
        
        engine = SyncEngine(str(self.source), str(self.target), excludes={".git"})
        files = engine._scan_directory(self.source)
        
        self.assertIn("file.txt", files)
        self.assertNotIn(".git/config", files)
    
    def test_get_sync_plan(self):
        """测试获取同步计划"""
        (self.source / "file1.txt").write_text("content1")
        (self.target / "file2.txt").write_text("content2")
        
        engine = SyncEngine(str(self.source), str(self.target))
        plan = engine.get_sync_plan()
        
        self.assertIn("file1.txt", plan["to_copy"])
        self.assertIn("file2.txt", plan["to_delete"])


class TestFileWatcher(unittest.TestCase):
    """测试文件监控器"""
    
    def setUp(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.watch_path = Path(self.temp_dir)
        
        self.events = []
    
    def tearDown(self):
        """清理测试环境"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_take_snapshot(self):
        """测试获取快照"""
        (self.watch_path / "file.txt").write_text("content")
        
        watcher = FileWatcher(str(self.watch_path))
        snapshot = watcher._take_snapshot()
        
        self.assertIn("file.txt", snapshot)
    
    def test_detect_changes(self):
        """测试变更检测"""
        watcher = FileWatcher(str(self.watch_path))
        
        old_snapshot = {}
        new_snapshot = {"file.txt": 12345}
        
        changes = watcher._detect_changes(old_snapshot, new_snapshot)
        
        self.assertEqual(len(changes), 1)
        self.assertEqual(changes[0].event_type, WatchEvent.CREATED)


class TestConflictResolver(unittest.TestCase):
    """测试冲突解决器"""
    
    def setUp(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.source = Path(self.temp_dir) / "source"
        self.target = Path(self.temp_dir) / "target"
        
        self.source.mkdir(parents=True)
        self.target.mkdir(parents=True)
    
    def tearDown(self):
        """清理测试环境"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_suggest_strategy(self):
        """测试策略推荐"""
        resolver = ConflictResolver()
        
        # 较新文件优先（时间差大于1小时）
        src_info = FileInfo(path="test.txt", size=100, mtime=5000.0, hash="abc")
        tgt_info = FileInfo(path="test.txt", size=100, mtime=1000.0, hash="def")
        
        strategy = resolver._suggest_strategy(src_info, tgt_info)
        self.assertEqual(strategy, ConflictStrategy.NEWER_WINS)
    
    def test_source_wins_strategy(self):
        """测试源优先策略"""
        (self.source / "file.txt").write_text("source content")
        (self.target / "file.txt").write_text("target content")
        
        conflict = type('Conflict', (), {
            'conflict_type': ConflictType.BOTH_MODIFIED,
            'source_path': 'file.txt',
            'target_path': 'file.txt',
            'source_info': {},
            'target_info': {},
            'resolution': None
        })()
        
        resolver = ConflictResolver(strategy=ConflictStrategy.SOURCE_WINS, backup_conflicts=False)
        result = resolver.resolve(conflict, self.source, self.target)
        
        self.assertTrue(result.success)
        self.assertEqual((self.target / "file.txt").read_text(), "source content")


class TestAuditLogger(unittest.TestCase):
    """测试审计日志"""
    
    def setUp(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.log_dir = Path(self.temp_dir) / "logs"
    
    def tearDown(self):
        """清理测试环境"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_log_entry(self):
        """测试日志记录"""
        logger = AuditLogger(log_dir=str(self.log_dir), console_output=False)
        
        entry = logger.info(AuditEventType.SYNC_STARTED, "Test message", {"key": "value"})
        
        self.assertEqual(entry.event_type, "sync_started")
        self.assertEqual(entry.message, "Test message")
        self.assertEqual(entry.details["key"], "value")
    
    def test_get_entries(self):
        """测试获取日志条目"""
        logger = AuditLogger(log_dir=str(self.log_dir), console_output=False)
        
        logger.info(AuditEventType.SYNC_STARTED, "Message 1")
        logger.info(AuditEventType.SYNC_COMPLETED, "Message 2")
        
        entries = logger.get_entries(event_type=AuditEventType.SYNC_STARTED)
        
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].message, "Message 1")
    
    def test_search(self):
        """测试日志搜索"""
        logger = AuditLogger(log_dir=str(self.log_dir), console_output=False)
        
        logger.info(AuditEventType.SYNC_STARTED, "Starting sync")
        logger.info(AuditEventType.SYNC_COMPLETED, "Sync completed")
        
        results = logger.search("sync")
        
        self.assertEqual(len(results), 2)
    
    def test_export(self):
        """测试日志导出"""
        logger = AuditLogger(log_dir=str(self.log_dir), console_output=False)
        
        logger.info(AuditEventType.SYNC_STARTED, "Test message")
        
        export_path = Path(self.temp_dir) / "export.json"
        logger.export(str(export_path), format="json")
        
        self.assertTrue(export_path.exists())
        
        with open(export_path) as f:
            data = json.load(f)
        
        self.assertEqual(len(data), 1)


class TestFileInfo(unittest.TestCase):
    """测试文件信息"""
    
    def test_to_dict(self):
        """测试转换为字典"""
        info = FileInfo(path="test.txt", size=100, mtime=12345.0, hash="abc123")
        data = info.to_dict()
        
        self.assertEqual(data["path"], "test.txt")
        self.assertEqual(data["size"], 100)
        self.assertEqual(data["mtime"], 12345.0)
        self.assertEqual(data["hash"], "abc123")
    
    def test_from_dict(self):
        """测试从字典创建"""
        data = {"path": "test.txt", "size": 100, "mtime": 12345.0, "hash": "abc123", "is_dir": False}
        info = FileInfo.from_dict(data)
        
        self.assertEqual(info.path, "test.txt")
        self.assertEqual(info.size, 100)


if __name__ == "__main__":
    unittest.main(verbosity=2)

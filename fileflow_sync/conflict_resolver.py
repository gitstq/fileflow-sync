#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ConflictResolver - Intelligent conflict detection and resolution
智能冲突检测与解决器
"""

import os
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Callable
from dataclasses import dataclass
from enum import Enum
from datetime import datetime


class ConflictStrategy(Enum):
    """冲突解决策略"""
    SOURCE_WINS = "source_wins"      # 源文件优先
    TARGET_WINS = "target_wins"      # 目标文件优先
    NEWER_WINS = "newer_wins"        # 较新文件优先
    LARGER_WINS = "larger_wins"      # 较大文件优先
    KEEP_BOTH = "keep_both"          # 保留两者（重命名）
    SKIP = "skip"                    # 跳过冲突
    MANUAL = "manual"                # 手动解决


class ConflictType(Enum):
    """冲突类型"""
    BOTH_MODIFIED = "both_modified"      # 双方都修改
    SOURCE_DELETED_MODIFIED = "source_deleted_modified"  # 源删除目标修改
    TARGET_DELETED_MODIFIED = "target_deleted_modified"  # 目标删除源修改
    BOTH_DELETED = "both_deleted"        # 双方都删除
    NAME_CONFLICT = "name_conflict"      # 名称冲突


@dataclass
class Conflict:
    """冲突信息"""
    conflict_type: ConflictType
    source_path: str
    target_path: str
    source_info: Dict  # 文件信息
    target_info: Dict  # 文件信息
    suggested_strategy: ConflictStrategy
    resolution: Optional[str] = None  # 解决结果
    
    def to_dict(self) -> Dict:
        return {
            "conflict_type": self.conflict_type.value,
            "source_path": self.source_path,
            "target_path": self.target_path,
            "source_info": self.source_info,
            "target_info": self.target_info,
            "suggested_strategy": self.suggested_strategy.value,
            "resolution": self.resolution
        }


@dataclass
class ResolutionResult:
    """解决结果"""
    success: bool
    conflict: Conflict
    action_taken: str
    error: Optional[str] = None


class ConflictResolver:
    """
    智能冲突解决器
    
    自动检测文件同步冲突并提供多种解决策略。
    支持自动解决和手动干预两种模式。
    
    特性：
    - 多种预设解决策略
    - 智能策略推荐
    - 冲突备份机制
    - 手动解决支持
    """
    
    # 备份目录名称
    BACKUP_DIR = ".fileflow-conflicts"
    
    def __init__(
        self,
        strategy: ConflictStrategy = ConflictStrategy.NEWER_WINS,
        backup_conflicts: bool = True,
        manual_resolver: Optional[Callable[[Conflict], ConflictStrategy]] = None
    ):
        """
        初始化冲突解决器
        
        Args:
            strategy: 默认解决策略
            backup_conflicts: 是否备份冲突文件
            manual_resolver: 手动解决回调函数
        """
        self.strategy = strategy
        self.backup_conflicts = backup_conflicts
        self.manual_resolver = manual_resolver
        
        self.conflicts: List[Conflict] = []
        self.resolutions: List[ResolutionResult] = []
        
    def detect_conflicts(
        self,
        source_files: Dict,
        target_files: Dict,
        previous_state: Dict
    ) -> List[Conflict]:
        """
        检测同步冲突
        
        Args:
            source_files: 源文件信息字典
            target_files: 目标文件信息字典
            previous_state: 上次同步状态
            
        Returns:
            冲突列表
        """
        self.conflicts = []
        
        source_paths = set(source_files.keys())
        target_paths = set(target_files.keys())
        previous_paths = set(previous_state.keys())
        
        # 检测双方都修改的文件
        for path in source_paths & target_paths:
            src_info = source_files[path]
            tgt_info = target_files[path]
            
            if path in previous_paths:
                prev_info = previous_state[path]
                
                src_changed = (
                    src_info.hash != prev_info.hash or
                    src_info.size != prev_info.size
                )
                tgt_changed = (
                    tgt_info.hash != prev_info.hash or
                    tgt_info.size != prev_info.size
                )
                
                if src_changed and tgt_changed:
                    self.conflicts.append(Conflict(
                        conflict_type=ConflictType.BOTH_MODIFIED,
                        source_path=path,
                        target_path=path,
                        source_info=src_info.to_dict() if hasattr(src_info, 'to_dict') else vars(src_info),
                        target_info=tgt_info.to_dict() if hasattr(tgt_info, 'to_dict') else vars(tgt_info),
                        suggested_strategy=self._suggest_strategy(src_info, tgt_info)
                    ))
        
        # 检测源删除但目标修改
        for path in previous_paths - source_paths:
            if path in target_paths:
                tgt_info = target_files[path]
                prev_info = previous_state[path]
                
                tgt_changed = (
                    tgt_info.hash != prev_info.hash or
                    tgt_info.size != prev_info.size
                )
                
                if tgt_changed:
                    self.conflicts.append(Conflict(
                        conflict_type=ConflictType.SOURCE_DELETED_MODIFIED,
                        source_path=path,
                        target_path=path,
                        source_info={},
                        target_info=tgt_info.to_dict() if hasattr(tgt_info, 'to_dict') else vars(tgt_info),
                        suggested_strategy=ConflictStrategy.TARGET_WINS
                    ))
        
        # 检测目标删除但源修改
        for path in previous_paths - target_paths:
            if path in source_paths:
                src_info = source_files[path]
                prev_info = previous_state[path]
                
                src_changed = (
                    src_info.hash != prev_info.hash or
                    src_info.size != prev_info.size
                )
                
                if src_changed:
                    self.conflicts.append(Conflict(
                        conflict_type=ConflictType.TARGET_DELETED_MODIFIED,
                        source_path=path,
                        target_path=path,
                        source_info=src_info.to_dict() if hasattr(src_info, 'to_dict') else vars(src_info),
                        target_info={},
                        suggested_strategy=ConflictStrategy.SOURCE_WINS
                    ))
        
        return self.conflicts
    
    def _suggest_strategy(self, source_info, target_info) -> ConflictStrategy:
        """根据文件信息推荐解决策略"""
        # 如果修改时间差异大，推荐较新的
        if hasattr(source_info, 'mtime') and hasattr(target_info, 'mtime'):
            time_diff = abs(source_info.mtime - target_info.mtime)
            if time_diff > 3600:  # 超过1小时
                return ConflictStrategy.NEWER_WINS
        
        # 如果大小差异大，推荐较大的
        if hasattr(source_info, 'size') and hasattr(target_info, 'size'):
            size_diff = abs(source_info.size - target_info.size)
            if size_diff > 1024 * 1024:  # 超过1MB
                return ConflictStrategy.LARGER_WINS
        
        # 默认保留两者
        return ConflictStrategy.KEEP_BOTH
    
    def _backup_file(self, file_path: Path, backup_base: Path, suffix: str) -> Optional[Path]:
        """备份冲突文件"""
        if not file_path.exists():
            return None
            
        try:
            backup_path = backup_base / f"{file_path.name}_{suffix}"
            backup_base.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file_path, backup_path)
            return backup_path
        except (OSError, IOError):
            return None
    
    def resolve(
        self,
        conflict: Conflict,
        source_root: Path,
        target_root: Path,
        strategy: Optional[ConflictStrategy] = None
    ) -> ResolutionResult:
        """
        解决单个冲突
        
        Args:
            conflict: 冲突信息
            source_root: 源根目录
            target_root: 目标根目录
            strategy: 解决策略（None则使用默认策略）
            
        Returns:
            解决结果
        """
        if strategy is None:
            strategy = self.strategy
        
        # 如果是手动模式，调用回调
        if strategy == ConflictStrategy.MANUAL and self.manual_resolver:
            strategy = self.manual_resolver(conflict)
        
        source_path = source_root / conflict.source_path
        target_path = target_root / conflict.target_path
        backup_base = source_root / self.BACKUP_DIR
        
        action_taken = ""
        error = None
        
        try:
            if strategy == ConflictStrategy.SOURCE_WINS:
                # 源文件覆盖目标
                if source_path.exists():
                    if self.backup_conflicts and target_path.exists():
                        self._backup_file(target_path, backup_base, "target")
                    shutil.copy2(source_path, target_path)
                    action_taken = "Source file copied to target"
                else:
                    action_taken = "Source file does not exist, skipped"
                    
            elif strategy == ConflictStrategy.TARGET_WINS:
                # 目标文件覆盖源
                if target_path.exists():
                    if self.backup_conflicts and source_path.exists():
                        self._backup_file(source_path, backup_base, "source")
                    shutil.copy2(target_path, source_path)
                    action_taken = "Target file copied to source"
                else:
                    action_taken = "Target file does not exist, skipped"
                    
            elif strategy == ConflictStrategy.NEWER_WINS:
                # 较新文件覆盖较旧
                src_mtime = source_path.stat().st_mtime if source_path.exists() else 0
                tgt_mtime = target_path.stat().st_mtime if target_path.exists() else 0
                
                if src_mtime >= tgt_mtime:
                    if self.backup_conflicts and target_path.exists():
                        self._backup_file(target_path, backup_base, "target")
                    shutil.copy2(source_path, target_path)
                    action_taken = "Newer source file copied to target"
                else:
                    if self.backup_conflicts and source_path.exists():
                        self._backup_file(source_path, backup_base, "source")
                    shutil.copy2(target_path, source_path)
                    action_taken = "Newer target file copied to source"
                    
            elif strategy == ConflictStrategy.LARGER_WINS:
                # 较大文件覆盖较小
                src_size = source_path.stat().st_size if source_path.exists() else 0
                tgt_size = target_path.stat().st_size if target_path.exists() else 0
                
                if src_size >= tgt_size:
                    if self.backup_conflicts and target_path.exists():
                        self._backup_file(target_path, backup_base, "target")
                    shutil.copy2(source_path, target_path)
                    action_taken = "Larger source file copied to target"
                else:
                    if self.backup_conflicts and source_path.exists():
                        self._backup_file(source_path, backup_base, "source")
                    shutil.copy2(target_path, source_path)
                    action_taken = "Larger target file copied to source"
                    
            elif strategy == ConflictStrategy.KEEP_BOTH:
                # 保留两者，重命名冲突文件
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                
                if source_path.exists():
                    backup_source = source_path.with_suffix(f".conflict_{timestamp}{source_path.suffix}")
                    shutil.copy2(source_path, backup_source)
                    action_taken = f"Conflict file backed up: {backup_source.name}"
                    
            elif strategy == ConflictStrategy.SKIP:
                # 跳过冲突
                action_taken = "Conflict skipped"
                
            else:
                action_taken = "Unknown strategy"
            
            conflict.resolution = action_taken
            result = ResolutionResult(
                success=True,
                conflict=conflict,
                action_taken=action_taken
            )
            
        except Exception as e:
            error = str(e)
            result = ResolutionResult(
                success=False,
                conflict=conflict,
                action_taken="",
                error=error
            )
        
        self.resolutions.append(result)
        return result
    
    def resolve_all(
        self,
        source_root: Path,
        target_root: Path,
        strategy: Optional[ConflictStrategy] = None
    ) -> List[ResolutionResult]:
        """
        解决所有检测到的冲突
        
        Args:
            source_root: 源根目录
            target_root: 目标根目录
            strategy: 解决策略
            
        Returns:
            解决结果列表
        """
        results = []
        for conflict in self.conflicts:
            result = self.resolve(conflict, source_root, target_root, strategy)
            results.append(result)
        return results
    
    def get_conflict_report(self) -> Dict:
        """生成冲突报告"""
        return {
            "total_conflicts": len(self.conflicts),
            "resolved": sum(1 for r in self.resolutions if r.success),
            "failed": sum(1 for r in self.resolutions if not r.success),
            "conflicts": [c.to_dict() for c in self.conflicts],
            "resolutions": [
                {
                    "success": r.success,
                    "action": r.action_taken,
                    "error": r.error
                }
                for r in self.resolutions
            ]
        }

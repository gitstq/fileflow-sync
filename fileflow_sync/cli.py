#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FileFlow-Sync CLI - Command Line Interface
命令行接口入口
"""

import argparse
import sys
import json
from pathlib import Path
from typing import Optional

from .sync_engine import SyncEngine, SyncMode, SyncStats
from .file_watcher import FileWatcher, FileChangeEvent
from .conflict_resolver import ConflictResolver, ConflictStrategy
from .audit_logger import AuditLogger, AuditEventType
from .tui_dashboard import TUIDashboard, DashboardMode
from . import __version__


def create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        prog="fileflow-sync",
        description="🔄 FileFlow-Sync - Lightweight Intelligent File Synchronization CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Mirror sync (source -> target)
  fileflow-sync sync /path/to/source /path/to/target

  # Bidirectional sync
  fileflow-sync sync /path/to/source /path/to/target --mode bidirectional

  # Dry run (preview changes)
  fileflow-sync sync /path/to/source /path/to/target --dry-run

  # Watch mode (real-time sync)
  fileflow-sync watch /path/to/source /path/to/target

  # Show sync plan
  fileflow-sync plan /path/to/source /path/to/target

  # View audit logs
  fileflow-sync logs --session <session-id>

For more information, visit: https://github.com/gitstq/fileflow-sync
        """
    )
    
    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"%(prog)s {__version__}"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # sync 命令
    sync_parser = subparsers.add_parser(
        "sync",
        help="Synchronize files between source and target"
    )
    sync_parser.add_argument(
        "source",
        help="Source directory path"
    )
    sync_parser.add_argument(
        "target",
        help="Target directory path"
    )
    sync_parser.add_argument(
        "--mode", "-m",
        choices=["mirror", "bidirectional", "incremental"],
        default="mirror",
        help="Sync mode: mirror (default), bidirectional, or incremental"
    )
    sync_parser.add_argument(
        "--dry-run", "-n",
        action="store_true",
        help="Preview changes without executing"
    )
    sync_parser.add_argument(
        "--exclude", "-e",
        action="append",
        help="Exclude patterns (can be used multiple times)"
    )
    sync_parser.add_argument(
        "--workers", "-w",
        type=int,
        default=4,
        help="Number of parallel workers (default: 4)"
    )
    sync_parser.add_argument(
        "--no-dashboard",
        action="store_true",
        help="Disable TUI dashboard"
    )
    sync_parser.add_argument(
        "--conflict-strategy",
        choices=["source_wins", "target_wins", "newer_wins", "larger_wins", "keep_both", "skip"],
        default="newer_wins",
        help="Conflict resolution strategy"
    )
    
    # watch 命令
    watch_parser = subparsers.add_parser(
        "watch",
        help="Watch for file changes and sync in real-time"
    )
    watch_parser.add_argument(
        "source",
        help="Source directory path"
    )
    watch_parser.add_argument(
        "target",
        help="Target directory path"
    )
    watch_parser.add_argument(
        "--interval", "-i",
        type=float,
        default=1.0,
        help="Polling interval in seconds (default: 1.0)"
    )
    watch_parser.add_argument(
        "--exclude", "-e",
        action="append",
        help="Exclude patterns (can be used multiple times)"
    )
    
    # plan 命令
    plan_parser = subparsers.add_parser(
        "plan",
        help="Show sync plan without executing"
    )
    plan_parser.add_argument(
        "source",
        help="Source directory path"
    )
    plan_parser.add_argument(
        "target",
        help="Target directory path"
    )
    plan_parser.add_argument(
        "--mode", "-m",
        choices=["mirror", "bidirectional", "incremental"],
        default="mirror",
        help="Sync mode"
    )
    plan_parser.add_argument(
        "--output", "-o",
        help="Output file path (JSON format)"
    )
    
    # logs 命令
    logs_parser = subparsers.add_parser(
        "logs",
        help="View audit logs"
    )
    logs_parser.add_argument(
        "--session", "-s",
        help="Filter by session ID"
    )
    logs_parser.add_argument(
        "--limit", "-l",
        type=int,
        default=50,
        help="Number of entries to show (default: 50)"
    )
    logs_parser.add_argument(
        "--export",
        help="Export logs to file"
    )
    logs_parser.add_argument(
        "--format",
        choices=["json", "csv", "txt"],
        default="txt",
        help="Export format"
    )
    
    # status 命令
    status_parser = subparsers.add_parser(
        "status",
        help="Show sync status"
    )
    status_parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Directory path to check"
    )
    status_parser.add_argument(
        "--json",
        action="store_true",
        help="Output in JSON format"
    )
    
    # rollback 命令
    rollback_parser = subparsers.add_parser(
        "rollback",
        help="Rollback to previous sync state"
    )
    rollback_parser.add_argument(
        "source",
        help="Source directory path"
    )
    rollback_parser.add_argument(
        "target",
        help="Target directory path"
    )
    
    return parser


def cmd_sync(args: argparse.Namespace) -> int:
    """执行同步命令"""
    source = Path(args.source).resolve()
    target = Path(args.target).resolve()
    
    # 验证路径
    if not source.exists():
        print(f"Error: Source directory does not exist: {source}", file=sys.stderr)
        return 1
    
    if not source.is_dir():
        print(f"Error: Source is not a directory: {source}", file=sys.stderr)
        return 1
    
    # 创建目标目录
    target.mkdir(parents=True, exist_ok=True)
    
    # 解析同步模式
    mode_map = {
        "mirror": SyncMode.MIRROR,
        "bidirectional": SyncMode.BIDIRECTIONAL,
        "incremental": SyncMode.INCREMENTAL
    }
    mode = mode_map[args.mode]
    
    # 解析冲突策略
    strategy_map = {
        "source_wins": ConflictStrategy.SOURCE_WINS,
        "target_wins": ConflictStrategy.TARGET_WINS,
        "newer_wins": ConflictStrategy.NEWER_WINS,
        "larger_wins": ConflictStrategy.LARGER_WINS,
        "keep_both": ConflictStrategy.KEEP_BOTH,
        "skip": ConflictStrategy.SKIP
    }
    conflict_strategy = strategy_map[args.conflict_strategy]
    
    # 初始化审计日志
    logger = AuditLogger(console_output=not args.no_dashboard)
    logger.info(AuditEventType.SYNC_STARTED, f"Starting {args.mode} sync", {
        "source": str(source),
        "target": str(target),
        "dry_run": args.dry_run
    })
    
    # 进度回调
    def progress_callback(current: int, total: int, current_file: str) -> None:
        if not args.no_dashboard:
            dashboard.update_progress(current, total, current_file)
        else:
            percent = (current / total * 100) if total > 0 else 0
            print(f"\rProgress: {percent:.1f}% ({current}/{total}) - {current_file[:50]}", end="", flush=True)
    
    # 创建同步引擎
    engine = SyncEngine(
        source=str(source),
        target=str(target),
        mode=mode,
        excludes=set(args.exclude) if args.exclude else None,
        max_workers=args.workers,
        dry_run=args.dry_run,
        progress_callback=progress_callback
    )
    
    # 启动仪表盘
    dashboard = None
    if not args.no_dashboard:
        dashboard = TUIDashboard(title=f"FileFlow-Sync: {source.name} → {target.name}")
        dashboard.set_mode(DashboardMode.SYNC)
        dashboard.start()
    
    try:
        # 执行同步
        stats = engine.sync()
        
        # 处理冲突
        if engine.conflicts:
            resolver = ConflictResolver(strategy=conflict_strategy)
            resolver.conflicts = engine.conflicts
            resolutions = resolver.resolve_all(source, target)
            
            for resolution in resolutions:
                if resolution.success:
                    logger.info(AuditEventType.CONFLICT_RESOLVED, resolution.action_taken)
                else:
                    logger.error(AuditEventType.CONFLICT_DETECTED, resolution.error or "Conflict resolution failed")
        
        # 记录完成
        logger.info(AuditEventType.SYNC_COMPLETED, "Sync completed", {
            "files_copied": stats.files_copied,
            "files_deleted": stats.files_deleted,
            "files_skipped": stats.files_skipped,
            "conflicts": stats.conflicts_detected,
            "errors": stats.errors,
            "duration": stats.duration_seconds
        })
        
        # 打印摘要
        if not args.no_dashboard:
            dashboard.add_status(f"Sync completed: {stats.files_copied} copied, {stats.files_deleted} deleted")
            dashboard.set_stats({
                "Files Copied": stats.files_copied,
                "Files Deleted": stats.files_deleted,
                "Files Skipped": stats.files_skipped,
                "Conflicts": stats.conflicts_detected,
                "Errors": stats.errors,
                "Duration": f"{stats.duration_seconds:.2f}s",
                "Transfer Rate": f"{stats.transfer_rate_mbps:.2f} MB/s"
            })
            dashboard.set_mode(DashboardMode.STATUS)
            
            # 等待用户查看结果
            import time
            time.sleep(2)
        else:
            print()  # 换行
            print(f"\n✅ Sync completed!")
            print(f"   Files copied: {stats.files_copied}")
            print(f"   Files deleted: {stats.files_deleted}")
            print(f"   Files skipped: {stats.files_skipped}")
            print(f"   Conflicts: {stats.conflicts_detected}")
            print(f"   Errors: {stats.errors}")
            print(f"   Duration: {stats.duration_seconds:.2f}s")
        
        return 0 if stats.errors == 0 else 1
        
    except KeyboardInterrupt:
        logger.warning(AuditEventType.SYNC_FAILED, "Sync interrupted by user")
        print("\n⚠️ Sync interrupted by user")
        return 130
        
    except Exception as e:
        logger.error(AuditEventType.SYNC_FAILED, str(e))
        print(f"\n❌ Error: {e}", file=sys.stderr)
        return 1
        
    finally:
        if dashboard:
            dashboard.stop()


def cmd_watch(args: argparse.Namespace) -> int:
    """执行监控命令"""
    source = Path(args.source).resolve()
    target = Path(args.target).resolve()
    
    if not source.exists():
        print(f"Error: Source directory does not exist: {source}", file=sys.stderr)
        return 1
    
    target.mkdir(parents=True, exist_ok=True)
    
    logger = AuditLogger(console_output=True)
    logger.info(AuditEventType.SYNC_STARTED, f"Starting watch mode", {
        "source": str(source),
        "target": str(target),
        "interval": args.interval
    })
    
    # 创建同步引擎
    engine = SyncEngine(
        source=str(source),
        target=str(target),
        mode=SyncMode.INCREMENTAL,
        excludes=set(args.exclude) if args.exclude else None
    )
    
    # 文件变更回调
    def on_change(event: FileChangeEvent) -> None:
        print(f"[{event.timestamp}] {event.event_type.value}: {event.path}")
        # 触发增量同步
        stats = engine.sync()
        logger.info(AuditEventType.SYNC_COMPLETED, f"Auto-sync: {stats.files_copied} files")
    
    # 创建监控器
    watcher = FileWatcher(
        watch_path=str(source),
        callback=on_change,
        poll_interval=args.interval,
        excludes=set(args.exclude) if args.exclude else None
    )
    
    print(f"👀 Watching {source} for changes...")
    print(f"   Target: {target}")
    print(f"   Interval: {args.interval}s")
    print("   Press Ctrl+C to stop\n")
    
    try:
        watcher.start()
        # 保持运行
        while True:
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n⏹️ Stopping watch mode...")
        watcher.stop()
        logger.info(AuditEventType.SYNC_COMPLETED, "Watch mode stopped")
        return 0


def cmd_plan(args: argparse.Namespace) -> int:
    """执行计划命令"""
    source = Path(args.source).resolve()
    target = Path(args.target).resolve()
    
    if not source.exists():
        print(f"Error: Source directory does not exist: {source}", file=sys.stderr)
        return 1
    
    mode_map = {
        "mirror": SyncMode.MIRROR,
        "bidirectional": SyncMode.BIDIRECTIONAL,
        "incremental": SyncMode.INCREMENTAL
    }
    
    engine = SyncEngine(
        source=str(source),
        target=str(target),
        mode=mode_map[args.mode]
    )
    
    plan = engine.get_sync_plan()
    
    output = {
        "source": str(source),
        "target": str(target),
        "mode": args.mode,
        "plan": plan,
        "summary": {
            "to_copy": len(plan["to_copy"]),
            "to_delete": len(plan["to_delete"]),
            "to_skip": len(plan["to_skip"]),
            "conflicts": len(plan["conflicts"])
        }
    }
    
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2)
        print(f"Plan saved to: {args.output}")
    else:
        print(f"\n📋 Sync Plan ({args.mode} mode)")
        print(f"   Source: {source}")
        print(f"   Target: {target}")
        print(f"\n   Files to copy: {len(plan['to_copy'])}")
        print(f"   Files to delete: {len(plan['to_delete'])}")
        print(f"   Files to skip: {len(plan['to_skip'])}")
        print(f"   Conflicts: {len(plan['conflicts'])}")
        
        if plan["to_copy"][:10]:
            print(f"\n   Sample files to copy:")
            for f in plan["to_copy"][:10]:
                print(f"      + {f}")
        
        if plan["conflicts"]:
            print(f"\n   Conflicts detected:")
            for f in plan["conflicts"][:10]:
                print(f"      ! {f}")
    
    return 0


def cmd_logs(args: argparse.Namespace) -> int:
    """执行日志命令"""
    log_dir = Path(AuditLogger.DEFAULT_LOG_DIR)
    
    if not log_dir.exists():
        print("No logs found.")
        return 0
    
    # 查找日志文件
    log_files = sorted(log_dir.glob("audit_*.jsonl"), reverse=True)
    
    if not log_files:
        print("No logs found.")
        return 0
    
    entries = []
    for log_file in log_files:
        with open(log_file, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    entry = json.loads(line.strip())
                    if args.session and entry.get("session_id") != args.session:
                        continue
                    entries.append(entry)
                except json.JSONDecodeError:
                    continue
    
    entries = entries[-args.limit:]
    
    if args.export:
        # 导出日志
        with open(args.export, "w", encoding="utf-8") as f:
            if args.format == "json":
                json.dump(entries, f, indent=2)
            elif args.format == "csv":
                import csv
                writer = csv.writer(f)
                writer.writerow(["timestamp", "event_type", "level", "message"])
                for e in entries:
                    writer.writerow([
                        e.get("timestamp", ""),
                        e.get("event_type", ""),
                        e.get("level", ""),
                        e.get("message", "")
                    ])
            else:
                for e in entries:
                    f.write(f"[{e.get('timestamp', '')}] [{e.get('level', '').upper()}] {e.get('message', '')}\n")
        print(f"Logs exported to: {args.export}")
    else:
        # 显示日志
        for entry in entries:
            timestamp = entry.get("timestamp", "")
            level = entry.get("level", "info").upper()
            message = entry.get("message", "")
            event_type = entry.get("event_type", "")
            
            # 根据级别着色
            if level in ("ERROR", "CRITICAL"):
                level_str = f"\033[31m{level}\033[0m"
            elif level == "WARNING":
                level_str = f"\033[33m{level}\033[0m"
            else:
                level_str = level
            
            print(f"[{timestamp}] [{level_str}] {event_type}: {message}")
    
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    """执行状态命令"""
    path = Path(args.path).resolve()
    state_dir = path / ".fileflow-sync"
    
    if not state_dir.exists():
        if args.json:
            print(json.dumps({"status": "not_initialized", "path": str(path)}))
        else:
            print(f"No sync state found in: {path}")
        return 0
    
    state_file = state_dir / "sync_state.json"
    
    if not state_file.exists():
        if args.json:
            print(json.dumps({"status": "no_state", "path": str(path)}))
        else:
            print(f"No sync state found in: {path}")
        return 0
    
    with open(state_file, "r", encoding="utf-8") as f:
        state = json.load(f)
    
    status = {
        "path": str(path),
        "status": "initialized",
        "total_files": len(state),
        "total_size": sum(v.get("size", 0) for v in state.values()),
        "last_sync": state_file.stat().st_mtime
    }
    
    if args.json:
        print(json.dumps(status, indent=2))
    else:
        from datetime import datetime
        last_sync = datetime.fromtimestamp(status["last_sync"]).strftime("%Y-%m-%d %H:%M:%S")
        
        print(f"\n📊 Sync Status: {path}")
        print(f"   Status: Initialized")
        print(f"   Total files: {status['total_files']}")
        print(f"   Total size: {status['total_size'] / (1024*1024):.2f} MB")
        print(f"   Last sync: {last_sync}")
    
    return 0


def cmd_rollback(args: argparse.Namespace) -> int:
    """执行回滚命令"""
    source = Path(args.source).resolve()
    
    engine = SyncEngine(source=str(source), target=args.target)
    
    if engine.rollback():
        print(f"✅ Rollback successful: {source}")
        return 0
    else:
        print(f"❌ Rollback failed: {source}", file=sys.stderr)
        return 1


def main() -> int:
    """主入口函数"""
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 0
    
    commands = {
        "sync": cmd_sync,
        "watch": cmd_watch,
        "plan": cmd_plan,
        "logs": cmd_logs,
        "status": cmd_status,
        "rollback": cmd_rollback
    }
    
    if args.command in commands:
        return commands[args.command](args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())

<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-blue.svg" alt="Version">
  <img src="https://img.shields.io/badge/python-3.8+-green.svg" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="License">
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg" alt="Platform">
</p>

<p align="center">
  <a href="README.md">简体中文</a> | 
  <a href="README.zh-TW.md">繁體中文</a> | 
  <a href="README.en.md">English</a>
</p>

<h1 align="center">🔄 FileFlow-Sync</h1>

<p align="center">
  <b>Lightweight Intelligent File Synchronization & Version Management CLI Engine</b>
</p>

<p align="center">
  Zero Dependencies · Smart Incremental Sync · Auto Conflict Resolution · Real-time TUI Dashboard
</p>

---

## 🎉 Introduction

**FileFlow-Sync** is a lightweight file synchronization tool designed for developers. It solves the complexity of traditional sync tools (like rsync) with complex parameters and steep learning curves, providing an out-of-the-box synchronization experience.

### 🎯 Problems Solved

- **Complex Traditional Tools**: rsync has numerous parameters, difficult for beginners
- **Lack of Visualization**: Hard to track sync progress in real-time
- **Difficult Conflict Handling**: Imperfect conflict resolution in bidirectional sync
- **Heavy Dependencies**: Many tools require additional dependencies

### ✨ Unique Features

| Feature | Description |
|---------|-------------|
| 🚀 **Zero Dependencies** | Pure Python implementation, no external dependencies required |
| 🧠 **Smart Incremental Sync** | Efficient change detection based on content hashing |
| 🔀 **Three Sync Modes** | Mirror, bidirectional, and incremental modes for different scenarios |
| ⚔️ **Smart Conflict Resolution** | 6 preset strategies + auto-recommendation mechanism |
| 📊 **Real-time TUI Dashboard** | Terminal visualization of progress, speed, and ETA |
| 📝 **Complete Audit Logs** | All operations traceable, multi-format export support |

---

## ✨ Core Features

### 🔄 Multiple Sync Modes

- **Mirror Mode**: Source directory completely overwrites target
- **Bidirectional Mode**: Automatically detects and syncs changes on both ends
- **Incremental Mode**: Only syncs changes since last sync

### 🧠 Smart Incremental Sync

- Precise change detection based on **SHA256** content hash
- Fast hash optimization (file size + modification time)
- Parallel transfer support, fully utilizing multi-core CPUs

### ⚔️ Smart Conflict Resolution

| Strategy | Description |
|----------|-------------|
| `source_wins` | Source file takes priority |
| `target_wins` | Target file takes priority |
| `newer_wins` | Newer file takes priority |
| `larger_wins` | Larger file takes priority |
| `keep_both` | Keep both (auto-rename) |
| `skip` | Skip conflicting files |

### 📊 Real-time TUI Dashboard

- Colored progress bar display
- Real-time transfer speed calculation
- Estimated time remaining (ETA)
- Scrolling status messages

### 📝 Complete Audit Logs

- Structured JSON log format
- Automatic log rotation management
- JSON/CSV/TXT export support
- Session tracking functionality

---

## 🚀 Quick Start

### Requirements

- Python 3.8 or higher
- Supports Windows / macOS / Linux

### Installation

```bash
# Install with pip
pip install fileflow-sync

# Or install from source
git clone https://github.com/gitstq/fileflow-sync.git
cd fileflow-sync
pip install -e .
```

### Basic Usage

```bash
# Mirror sync (default mode)
fileflow-sync sync /path/to/source /path/to/target

# Bidirectional sync
fileflow-sync sync /path/to/source /path/to/target --mode bidirectional

# Incremental sync
fileflow-sync sync /path/to/source /path/to/target --mode incremental

# Dry run (preview changes)
fileflow-sync sync /path/to/source /path/to/target --dry-run

# Real-time watch mode
fileflow-sync watch /path/to/source /path/to/target

# View sync plan
fileflow-sync plan /path/to/source /path/to/target
```

---

## 📖 Detailed Usage Guide

### Command Reference

#### `sync` - Execute Synchronization

```bash
fileflow-sync sync <source> <target> [options]

Options:
  --mode, -m        Sync mode: mirror, bidirectional, incremental (default: mirror)
  --dry-run, -n     Dry run, don't execute actual operations
  --exclude, -e     Exclude patterns (can be used multiple times)
  --workers, -w     Number of parallel workers (default: 4)
  --no-dashboard    Disable TUI dashboard
  --conflict-strategy  Conflict resolution strategy
```

#### `watch` - Real-time Monitoring

```bash
fileflow-sync watch <source> <target> [options]

Options:
  --interval, -i    Polling interval in seconds (default: 1.0)
  --exclude, -e     Exclude patterns
```

#### `plan` - View Plan

```bash
fileflow-sync plan <source> <target> [options]

Options:
  --mode, -m        Sync mode
  --output, -o      Output file path (JSON format)
```

#### `logs` - View Logs

```bash
fileflow-sync logs [options]

Options:
  --session, -s     Filter by session ID
  --limit, -l       Number of entries to show (default: 50)
  --export          Export logs to file
  --format          Export format: json, csv, txt
```

#### `status` - View Status

```bash
fileflow-sync status [path] [options]

Options:
  --json            JSON format output
```

### Exclude Patterns

```bash
# Exclude specific directories
fileflow-sync sync source target --exclude ".git" --exclude "node_modules"

# Exclude specific extensions
fileflow-sync sync source target --exclude "*.pyc" --exclude "*.log"
```

### Conflict Resolution Examples

```bash
# Use newer file wins strategy
fileflow-sync sync source target --mode bidirectional --conflict-strategy newer_wins

# Keep both files
fileflow-sync sync source target --mode bidirectional --conflict-strategy keep_both
```

---

## 💡 Design Philosophy & Roadmap

### Design Principles

1. **Zero Dependencies First**: Ensure it runs directly in any Python environment
2. **User Experience First**: TUI interface makes sync process visible
3. **Safe & Reliable**: Complete audit logs and conflict protection mechanisms

### Technology Choices

| Component | Choice | Reason |
|-----------|--------|--------|
| CLI Framework | argparse | Python built-in, zero dependencies |
| Hash Algorithm | SHA256 | High security, low collision probability |
| Concurrency Model | ThreadPoolExecutor | Suitable for I/O-intensive tasks |

### Future Roadmap

- [ ] Support remote sync (SSH/SFTP)
- [ ] Add file encryption functionality
- [ ] Support scheduled sync tasks
- [ ] Web interface management
- [ ] Configuration file support

---

## 📦 Build & Deployment Guide

### Local Development

```bash
# Clone repository
git clone https://github.com/gitstq/fileflow-sync.git
cd fileflow-sync

# Install development dependencies
pip install -e ".[dev]"

# Run tests
python -m pytest tests/ -v

# Code formatting
black fileflow_sync/
isort fileflow_sync/
```

### Build & Publish

```bash
# Build wheel package
python -m build

# Publish to PyPI
python -m twine upload dist/*
```

---

## 🤝 Contributing Guide

We welcome all forms of contributions!

### How to Contribute

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Create a Pull Request

### Commit Convention

Follow [Conventional Commits](https://www.conventionalcommits.org/) specification:

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `test:` Test related

---

## 📄 License

This project is open-sourced under the **MIT License**.

```
MIT License

Copyright (c) 2025 FileFlow-Sync Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<p align="center">
  Made with ❤️ by FileFlow-Sync Team
</p>

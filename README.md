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
  <b>轻量级文件智能同步与版本管理CLI引擎</b>
</p>

<p align="center">
  零依赖 · 智能增量同步 · 冲突自动解决 · TUI实时监控
</p>

---

## 🎉 项目介绍

**FileFlow-Sync** 是一款专为开发者设计的轻量级文件同步工具。它解决了传统同步工具（如rsync）参数复杂、学习成本高的问题，提供开箱即用的同步体验。

### 🎯 解决的痛点

- **传统工具复杂**：rsync参数繁多，新手难以掌握
- **缺乏可视化**：同步进度难以实时掌握
- **冲突处理困难**：双向同步时冲突解决机制不完善
- **依赖环境重**：许多工具需要安装额外依赖

### ✨ 自研差异化亮点

| 特性 | 描述 |
|------|------|
| 🚀 **零依赖** | 纯Python实现，无需安装任何外部依赖 |
| 🧠 **智能增量同步** | 基于内容哈希的高效增量检测算法 |
| 🔀 **三种同步模式** | 镜像、双向、增量模式满足不同场景 |
| ⚔️ **冲突智能解决** | 6种预设策略 + 自动推荐机制 |
| 📊 **TUI实时监控** | 终端可视化进度、速度、ETA显示 |
| 📝 **完整审计日志** | 所有操作可追溯，支持多格式导出 |

---

## ✨ 核心特性

### 🔄 多种同步模式

- **镜像模式 (Mirror)**：源目录完全覆盖目标目录
- **双向模式 (Bidirectional)**：自动检测并同步两端变更
- **增量模式 (Incremental)**：仅同步自上次以来的变更

### 🧠 智能增量同步

- 基于 **SHA256** 内容哈希的精确变更检测
- 快速哈希优化（文件大小 + 修改时间）
- 并行传输支持，充分利用多核CPU

### ⚔️ 冲突智能解决

| 策略 | 说明 |
|------|------|
| `source_wins` | 源文件优先覆盖 |
| `target_wins` | 目标文件优先保留 |
| `newer_wins` | 较新文件优先 |
| `larger_wins` | 较大文件优先 |
| `keep_both` | 保留两者（自动重命名） |
| `skip` | 跳过冲突文件 |

### 📊 TUI实时监控

- 彩色进度条显示
- 实时传输速度计算
- 剩余时间预估（ETA）
- 状态消息滚动显示

### 📝 完整审计日志

- 结构化JSON日志格式
- 日志轮转自动管理
- 支持JSON/CSV/TXT导出
- 会话追踪功能

---

## 🚀 快速开始

### 环境要求

- Python 3.8 或更高版本
- 支持 Windows / macOS / Linux

### 安装

```bash
# 使用 pip 安装
pip install fileflow-sync

# 或从源码安装
git clone https://github.com/gitstq/fileflow-sync.git
cd fileflow-sync
pip install -e .
```

### 基本使用

```bash
# 镜像同步（默认模式）
fileflow-sync sync /path/to/source /path/to/target

# 双向同步
fileflow-sync sync /path/to/source /path/to/target --mode bidirectional

# 增量同步
fileflow-sync sync /path/to/source /path/to/target --mode incremental

# 模拟运行（预览变更）
fileflow-sync sync /path/to/source /path/to/target --dry-run

# 实时监控模式
fileflow-sync watch /path/to/source /path/to/target

# 查看同步计划
fileflow-sync plan /path/to/source /path/to/target
```

---

## 📖 详细使用指南

### 命令详解

#### `sync` - 执行同步

```bash
fileflow-sync sync <source> <target> [options]

选项:
  --mode, -m        同步模式: mirror, bidirectional, incremental (默认: mirror)
  --dry-run, -n     模拟运行，不实际执行操作
  --exclude, -e     排除模式（可多次使用）
  --workers, -w     并行工作线程数 (默认: 4)
  --no-dashboard    禁用TUI仪表盘
  --conflict-strategy  冲突解决策略
```

#### `watch` - 实时监控

```bash
fileflow-sync watch <source> <target> [options]

选项:
  --interval, -i    轮询间隔（秒）(默认: 1.0)
  --exclude, -e     排除模式
```

#### `plan` - 查看计划

```bash
fileflow-sync plan <source> <target> [options]

选项:
  --mode, -m        同步模式
  --output, -o      输出文件路径（JSON格式）
```

#### `logs` - 查看日志

```bash
fileflow-sync logs [options]

选项:
  --session, -s     按会话ID过滤
  --limit, -l       显示条目数 (默认: 50)
  --export          导出日志到文件
  --format          导出格式: json, csv, txt
```

#### `status` - 查看状态

```bash
fileflow-sync status [path] [options]

选项:
  --json            JSON格式输出
```

### 排除模式

```bash
# 排除特定目录
fileflow-sync sync source target --exclude ".git" --exclude "node_modules"

# 排除特定扩展名
fileflow-sync sync source target --exclude "*.pyc" --exclude "*.log"
```

### 冲突解决示例

```bash
# 使用较新文件优先策略
fileflow-sync sync source target --mode bidirectional --conflict-strategy newer_wins

# 保留两者
fileflow-sync sync source target --mode bidirectional --conflict-strategy keep_both
```

---

## 💡 设计思路与迭代规划

### 设计理念

1. **零依赖优先**：确保在任何Python环境中都能直接运行
2. **用户体验至上**：TUI界面让同步过程可视化
3. **安全可靠**：完整的审计日志和冲突保护机制

### 技术选型

| 组件 | 选择 | 原因 |
|------|------|------|
| CLI框架 | argparse | Python内置，零依赖 |
| 哈希算法 | SHA256 | 安全性高，碰撞概率低 |
| 并发模型 | ThreadPoolExecutor | 适合I/O密集型任务 |

### 后续迭代计划

- [ ] 支持远程同步（SSH/SFTP）
- [ ] 增加文件加密功能
- [ ] 支持定时同步任务
- [ ] Web界面管理
- [ ] 配置文件支持

---

## 📦 打包与部署指南

### 本地开发

```bash
# 克隆仓库
git clone https://github.com/gitstq/fileflow-sync.git
cd fileflow-sync

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
python -m pytest tests/ -v

# 代码格式化
black fileflow_sync/
isort fileflow_sync/
```

### 构建发布

```bash
# 构建 wheel 包
python -m build

# 发布到 PyPI
python -m twine upload dist/*
```

---

## 🤝 贡献指南

我们欢迎所有形式的贡献！

### 如何贡献

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

### 提交规范

遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

- `feat:` 新功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关

---

## 📄 开源协议

本项目基于 **MIT License** 开源。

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

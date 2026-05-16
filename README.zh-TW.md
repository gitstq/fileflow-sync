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
  <b>輕量級檔案智慧同步與版本管理CLI引擎</b>
</p>

<p align="center">
  零依賴 · 智慧增量同步 · 衝突自動解決 · TUI即時監控
</p>

---

## 🎉 專案介紹

**FileFlow-Sync** 是一款專為開發者設計的輕量級檔案同步工具。它解決了傳統同步工具（如rsync）參數複雜、學習成本高的問題，提供開箱即用的同步體驗。

### 🎯 解決的痛點

- **傳統工具複雜**：rsync參數繁多，新手難以掌握
- **缺乏視覺化**：同步進度難以即時掌握
- **衝突處理困難**：雙向同步時衝突解決機制不完善
- **依賴環境重**：許多工具需要安裝額外依賴

### ✨ 自研差異化亮點

| 特性 | 描述 |
|------|------|
| 🚀 **零依賴** | 純Python實現，無需安裝任何外部依賴 |
| 🧠 **智慧增量同步** | 基於內容雜湊的高效增量檢測演算法 |
| 🔀 **三種同步模式** | 鏡像、雙向、增量模式滿足不同場景 |
| ⚔️ **衝突智慧解決** | 6種預設策略 + 自動推薦機制 |
| 📊 **TUI即時監控** | 終端視覺化進度、速度、ETA顯示 |
| 📝 **完整稽核日誌** | 所有操作可追溯，支援多格式匯出 |

---

## ✨ 核心特性

### 🔄 多種同步模式

- **鏡像模式 (Mirror)**：來源目錄完全覆蓋目標目錄
- **雙向模式 (Bidirectional)**：自動檢測並同步兩端變更
- **增量模式 (Incremental)**：僅同步自上次以來的變更

### 🧠 智慧增量同步

- 基於 **SHA256** 內容雜湊的精確變更檢測
- 快速雜湊最佳化（檔案大小 + 修改時間）
- 平行傳輸支援，充分利用多核心CPU

### ⚔️ 衝突智慧解決

| 策略 | 說明 |
|------|------|
| `source_wins` | 來源檔案優先覆蓋 |
| `target_wins` | 目標檔案優先保留 |
| `newer_wins` | 較新檔案優先 |
| `larger_wins` | 較大檔案優先 |
| `keep_both` | 保留兩者（自動重新命名） |
| `skip` | 跳過衝突檔案 |

### 📊 TUI即時監控

- 彩色進度條顯示
- 即時傳輸速度計算
- 剩餘時間預估（ETA）
- 狀態訊息滾動顯示

### 📝 完整稽核日誌

- 結構化JSON日誌格式
- 日誌輪轉自動管理
- 支援JSON/CSV/TXT匯出
- 工作階段追蹤功能

---

## 🚀 快速開始

### 環境要求

- Python 3.8 或更高版本
- 支援 Windows / macOS / Linux

### 安裝

```bash
# 使用 pip 安裝
pip install fileflow-sync

# 或從原始碼安裝
git clone https://github.com/gitstq/fileflow-sync.git
cd fileflow-sync
pip install -e .
```

### 基本使用

```bash
# 鏡像同步（預設模式）
fileflow-sync sync /path/to/source /path/to/target

# 雙向同步
fileflow-sync sync /path/to/source /path/to/target --mode bidirectional

# 增量同步
fileflow-sync sync /path/to/source /path/to/target --mode incremental

# 模擬執行（預覽變更）
fileflow-sync sync /path/to/source /path/to/target --dry-run

# 即時監控模式
fileflow-sync watch /path/to/source /path/to/target

# 檢視同步計畫
fileflow-sync plan /path/to/source /path/to/target
```

---

## 📖 詳細使用指南

### 命令詳解

#### `sync` - 執行同步

```bash
fileflow-sync sync <source> <target> [options]

選項:
  --mode, -m        同步模式: mirror, bidirectional, incremental (預設: mirror)
  --dry-run, -n     模擬執行，不實際執行操作
  --exclude, -e     排除模式（可多次使用）
  --workers, -w     平行工作執行緒數 (預設: 4)
  --no-dashboard    停用TUI儀表板
  --conflict-strategy  衝突解決策略
```

#### `watch` - 即時監控

```bash
fileflow-sync watch <source> <target> [options]

選項:
  --interval, -i    輪詢間隔（秒）(預設: 1.0)
  --exclude, -e     排除模式
```

#### `plan` - 檢視計畫

```bash
fileflow-sync plan <source> <target> [options]

選項:
  --mode, -m        同步模式
  --output, -o      輸出檔案路徑（JSON格式）
```

#### `logs` - 檢視日誌

```bash
fileflow-sync logs [options]

選項:
  --session, -s     按工作階段ID篩選
  --limit, -l       顯示項目數 (預設: 50)
  --export          匯出日誌到檔案
  --format          匯出格式: json, csv, txt
```

#### `status` - 檢視狀態

```bash
fileflow-sync status [path] [options]

選項:
  --json            JSON格式輸出
```

### 排除模式

```bash
# 排除特定目錄
fileflow-sync sync source target --exclude ".git" --exclude "node_modules"

# 排除特定副檔名
fileflow-sync sync source target --exclude "*.pyc" --exclude "*.log"
```

### 衝突解決範例

```bash
# 使用較新檔案優先策略
fileflow-sync sync source target --mode bidirectional --conflict-strategy newer_wins

# 保留兩者
fileflow-sync sync source target --mode bidirectional --conflict-strategy keep_both
```

---

## 💡 設計思路與迭代規劃

### 設計理念

1. **零依賴優先**：確保在任何Python環境中都能直接執行
2. **使用者體驗至上**：TUI介面讓同步過程視覺化
3. **安全可靠**：完整的稽核日誌和衝突保護機制

### 技術選型

| 元件 | 選擇 | 原因 |
|------|------|------|
| CLI框架 | argparse | Python內建，零依賴 |
| 雜湊演算法 | SHA256 | 安全性高，碰撞機率低 |
| 並發模型 | ThreadPoolExecutor | 適合I/O密集型任務 |

### 後續迭代計畫

- [ ] 支援遠端同步（SSH/SFTP）
- [ ] 增加檔案加密功能
- [ ] 支援定時同步任務
- [ ] Web介面管理
- [ ] 設定檔支援

---

## 📦 打包與部署指南

### 本地開發

```bash
# 複製儲存庫
git clone https://github.com/gitstq/fileflow-sync.git
cd fileflow-sync

# 安裝開發依賴
pip install -e ".[dev]"

# 執行測試
python -m pytest tests/ -v

# 程式碼格式化
black fileflow_sync/
isort fileflow_sync/
```

### 建置發布

```bash
# 建置 wheel 套件
python -m build

# 發布到 PyPI
python -m twine upload dist/*
```

---

## 🤝 貢獻指南

我們歡迎所有形式的貢獻！

### 如何貢獻

1. Fork 本儲存庫
2. 建立特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交變更 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 建立 Pull Request

### 提交規範

遵循 [Conventional Commits](https://www.conventionalcommits.org/) 規範：

- `feat:` 新功能
- `fix:` 修復問題
- `docs:` 文件更新
- `refactor:` 程式碼重構
- `test:` 測試相關

---

## 📄 開源協議

本專案基於 **MIT License** 開源。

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

# 技术设计

## 技术选型

- 语言：Python 3.11。
- UI：Tkinter，使用 Python 标准库，减少分发体积。
- 数据：本地 JSON 文件。
- 打包：后续使用 PyInstaller 生成单文件 exe；开发阶段可直接运行源码。

## 模块划分

- `src/sanitizer/pinyin.py`
  - 根据内置汉字拼音首字母表生成替换值。

- `src/sanitizer/keyword_store.py`
  - 读取和保存关键词 JSON。
  - 规范化关键词条目。

- `src/sanitizer/replacer.py`
  - 核心替换和命中统计。

- `src/sanitizer/file_processor.py`
  - 文本文件替换。
  - Office Open XML 包内 XML 文件替换。

- `src/sanitizer/app.py`
  - Tkinter 桌面界面。

## 文件处理策略

文本文件：

- 优先使用 UTF-8 读取。
- 若失败，尝试 UTF-8 BOM、GBK。
- 导出时使用原检测编码。

Office 文件：

- `.docx`、`.xlsx`、`.pptx` 本质是 zip 包。
- 遍历包内 `.xml` 文件，只替换 XML 文本内容中的关键词。
- 非 XML 文件原样复制。

## 替换规则

- 按关键词长度从长到短替换，减少短词先替换导致长词失效。
- 替换值为关键词对应的 initials 字段。
- 未提供 initials 时，根据内置表自动生成。

## 风险

- Office 文件中分散在多个 XML run 的文字可能无法匹配跨 run 关键词。
- 未知编码文本可能读取失败。
- 多音字只能按内置默认首字母处理。


# 脱敏脱密小工具

一个离线、绿色、精简的 Windows 桌面小工具，用于把文件中的敏感关键词替换为拼音首字母。

## 当前能力

- 本地维护关键词词库。
- 导入文件并统计命中数量。
- 导出替换后的新文件。
- 支持 `.txt`、`.md`、`.csv`、`.json`、`.xml`、`.html`、`.log`。
- 支持 `.docx`、`.xlsx`、`.pptx` 包内 XML 文本替换。

## 开发运行

```powershell
python -m sanitizer.app
```

如果从源码运行，请先设置：

```powershell
$env:PYTHONPATH = "src"
python -m sanitizer.app
```

## 测试

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests
```

## 打包方向

安装 PyInstaller 后，可打成单文件绿色版：

```powershell
.\scripts\build.ps1
```

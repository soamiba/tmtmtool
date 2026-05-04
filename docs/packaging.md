# 绿色版打包说明

## 原则

- 工具必须离线运行。
- 不依赖外部服务。
- 打包产物优先单文件 exe。
- 用户数据只保存在 exe 同目录下的 `data/keywords.json`。

## 开发环境运行

```powershell
$env:PYTHONPATH = "src"
python -m sanitizer.app
```

## 打包命令

安装 PyInstaller 后，可以直接运行项目内构建脚本：

```powershell
.\scripts\build.ps1
```

生成文件：

```text
dist/SanitizerTool-green/
dist/SanitizerTool-green.zip
```

## 打包后自检

```powershell
.\dist\SanitizerTool.exe --smoke
```

## 分发包建议

```text
SanitizerTool/
  SanitizerTool.exe
  README.txt
```

首次运行后会自动生成：

```text
SanitizerTool/
  data/
    keywords.json
```

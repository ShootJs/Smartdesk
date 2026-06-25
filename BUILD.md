# SmartDesk 打包指南

## 快速打包

```bash
python build.py
```

打包完成后，exe 文件位于 `dist/SmartDesk.exe`

## 监听模式自动打包

```bash
python build.py watch
```

监听 `.py` 文件变更，自动重新打包。

## 手动打包

```bash
pyinstaller build.spec --clean
```

## 依赖

```bash
pip install -r requirements.txt
```

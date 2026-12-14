# PolySEM V20 · Windows x64 离线包

[下载整个离线分支 ZIP](https://github.com/jwei26/PolySEM/archive/refs/heads/offline-win313.zip)

1. 请完整解压到新的短路径目录，保留 parts 文件夹。使用标准版 Python 3.13 x64，支持 3.13.2。
2. 双击 Extract.cmd。脚本用 python 命令合并 47 个分卷，校验 SHA-256 后解压到 PolySEM-313。不要单独打开分卷。
3. 进入 PolySEM-313，双击 Start-Offline.cmd。首次安装使用包内依赖。需要生成 EXE 时运行 Build-EXE.cmd。
4. 先用 B04.png 测试。脚本与依赖已做完整性检查，尚未在 Windows 实机验收。请按单位流程审查后使用。

原包 PolySEM-Win64-Py313.zip 共 196623182 字节。SHA-256 为 f6c28862cb096deeca437bae013b18073b05b25660316332d4b7162c707d78a3。

包含模型、样图和 27 个依赖包。PyTorch CPU wheel 移除了部分大型开发链接库，详见包内 README.md。仅适合应用推理及打包。

如只需还原 ZIP，可在此目录打开 CMD 运行 `python Extract.py --zip-only`。还原不需要联网、Git 或第三方 Python 包。不要将内部样品、分析结果或任何账号信息提交到此公共仓库。

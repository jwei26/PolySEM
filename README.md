# PolySEM · 正极多晶球面一次颗粒初标

V20 试用版，沿用 V19 应用、V16 默认模型和淡色细边。Windows x64，CPU 推理。使用本机浏览器操作，监听 127.0.0.1 随机端口。无需接入外部模型。请勿向 GitHub 上传内部电镜图、分割结果或公司配置。

## 先检查 Python
支持标准版 Python 3.12 和 3.13（含 3.13.2），不支持自由线程版。下载依赖和打包时须使用相同的 Python 主次版本。从旧版升级请解压到新目录，不要复用其他版本的 wheels 或虚拟环境。

双击 Check-Python.cmd，出现 OK 后继续。脚本会检查常见安装目录、已激活的环境、PATH 和可选的 py 启动器。只有其他 Python 版本时，请并行安装 Python 3.12 或 3.13 x64。若安装在自定义目录，可在项目目录的 CMD 中运行以下两行，将路径换成实际位置。

    set "POLYSEM_PYTHON=D:\Tools\Python313\python.exe"
    Check-Python.cmd

之后在同一个窗口运行 Prepare-Wheels.cmd 或 Build-EXE.cmd。此设置仅对当前窗口生效。

## Windows 生成 EXE
1. 备料机和打包机均使用 Windows x64、Python 3.12 或 3.13 x64，包含 pip 和 venv，无需 py 启动器。可用同一台获准联网的机器完成。将本项目解压到可写的短路径，如 D:\PolySEM。
2. 在可访问 PyPI 和 PyTorch CPU 源的备料机双击 Prepare-Wheels.cmd。出现 Wheels ready 后，将整个目录连同 wheels 按审批流程导入内网。若从 GitHub 单独下载源码，仍须把已准备的 wheels 放到 Build-EXE.cmd 旁边。使用企业软件源也可由 IT 按 build-requirements.txt 备齐 相应 Python 版本在 Windows x64 下 所需全部 wheel。
3. 内网双击 Build-EXE.cmd。离线安装到 .buildenv，先跑源码自测，再用 PyInstaller 打包并执行 EXE 自测。看到 Build and self-test passed 后使用 dist\PolySEM.exe。构建版本记录在 dist\build-versions.txt。失败时不要使用旧产物。
4. 若单文件启动慢或临时解压受限，可运行 Build-Folder.cmd，分发整个 dist\PolySEM 文件夹。两种方式目标电脑均无需自行安装 Python。程序未签名，遵守公司软件准入和签名流程。先在干净的 Windows 测试机用 B04.png 验收。自测仅验证基础推理，不衡量识别精度。
5. 双击 EXE，浏览器未弹出时复制命令行显示的本地地址。导入 PNG/JPG，沿目标球可见轮廓依次点选，避开邻球和标尺。开始分割，检查细边、合并或拆分后，保存修订编号图和分色图。重新分割前请先保存。关闭命令行结束服务。详见说明.txt。

## 文件验证与输出
源码包包含模型和公开样图，未包含 Python、第三方依赖或已编译的 EXE。运行 `python verify_files.py` 可按 SHA256SUMS.txt 检查传输完整性。依赖全部备好后也可以直接用 Start-Offline.cmd 运行源码。
 
分割仅覆盖选中二次颗粒的可见表面。弱边界、粘连与遮挡都可能造成误差。保存修订编号图可得到原分辨率的 16 位 PNG，0 为未分配，其余为实例编号。编号可能有空缺。结果需复核后才能用于统计。

公开测试图 B04.png 的来源和许可见 [NOTICE.txt](NOTICE.txt)。请勿提交未获准公开的数据。

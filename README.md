# AI 算法工程师项目作品集

这是根据 `黄健文_个人简历-2026.pdf` 生成的单页项目展示网页，包含详细项目经验、项目视觉图、浏览器端自动生成的视频模块，以及测试脚本。

## 本地预览

```powershell
Set-Location "C:\Users\18813\Desktop\数字人展示"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\run_local.ps1
```

打开：

```text
http://127.0.0.1:8000/
```

## 公网访问

推荐直接运行 PowerShell 入口：

```powershell
Set-Location "C:\Users\18813\Desktop\数字人展示"
.\start_public.ps1
```

也可以双击或运行：

```powershell
.\启动公网.bat
```

当前公网方案使用 serveo SSH 隧道，不需要 ngrok authtoken。脚本会先生成页面，再启动本地服务和公网隧道；终端里出现的 `Public URL ready: https://...` 就是公网访问地址。该地址也会写入 `public_url.txt`，这个文件是运行产物，不会提交到 Git。

## 主要文件

- `index.html`：生成后的网页。
- `assets/*.png`：5 张项目视觉图。
- `data/resume_projects.json`：从简历拆出的结构化项目数据。
- `src/generate_site.py`：网页与图片生成脚本。
- `tests/test_site_generation.py`：生成结果校验。
- `serve.py`：本地静态服务器。
- `start_public.ps1`：公网发布入口。
- `start_serveo_public.py` / `serveo_daemon.py`：serveo 公网隧道启动与守护脚本。
- `启动公网.bat`：Windows 双击启动入口。

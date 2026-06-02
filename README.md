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

```powershell
Set-Location "C:\Users\18813\Desktop\数字人展示"
.\start_public.ps1
```

脚本会先生成页面，再启动本地服务，随后启动 ngrok。终端里出现的 `Forwarding https://...ngrok-free.app` 就是公网访问地址。

## 主要文件

- `index.html`：生成后的网页。
- `assets/*.png`：5 张项目视觉图。
- `data/resume_projects.json`：从简历拆出的结构化项目数据。
- `src/generate_site.py`：网页与图片生成脚本。
- `tests/test_site_generation.py`：生成结果校验。
- `serve.py`：本地静态服务器。

# AI 算法工程师项目作品集

这是根据 `黄健文_AI应用算法工程师4.pdf` 生成的单页项目展示网页，包含详细项目经验、项目视觉图、本地 MP4 演示视频，以及测试脚本。

## 本地预览

推荐先运行测试，再启动本地服务：

```powershell
Set-Location "C:\Users\18813\Desktop\my-html"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\run_local.ps1
```

也可以直接双击：

```text
本地启动.bat
```

打开：

```text
http://127.0.0.1:8000/
```

`run_local.ps1` 会先重新生成 `index.html` 和 `assets/*.png`，再启动 `serve.py` 本地静态服务。

## Netlify 部署

本项目已经改为通过 Netlify 从 GitHub 仓库拉取代码并部署，不再使用 serveo SSH 隧道。

Netlify 站点配置：

- Build command：留空
- Publish directory：`.`
- 配置文件：`netlify.toml`

部署流程：

1. 本地修改 `data/resume_projects.json` 或 `src/generate_site.py`。
2. 运行测试，测试会自动重新生成 `index.html` 和项目图片。
3. 提交并推送到 GitHub。
4. Netlify 从 GitHub 拉取最新静态文件并发布。

注意：Netlify 直接发布仓库里的静态产物，`index.html`、`assets/*.png` 和 `assets/demo.mp4` 都需要随代码一起提交。

## 主要文件

- `index.html`：生成后的单页作品集网页。
- `assets/*.png`：5 张项目视觉图。
- `assets/demo.mp4`：前端展示的本地演示视频。
- `data/resume_projects.json`：从简历拆出的结构化项目数据。
- `src/generate_site.py`：网页与项目图片生成脚本。
- `tests/test_site_generation.py`：生成结果、资源引用和隐私信息校验。
- `serve.py`：本地静态服务器，监听 `127.0.0.1:8000`。
- `run_local.ps1`：生成页面并启动本地预览服务。
- `本地启动.bat`：Windows 双击本地预览入口。
- `netlify.toml`：Netlify 静态部署与缓存配置。

## 维护建议

- 修改项目内容时，优先改 `data/resume_projects.json`，再运行测试或 `run_local.ps1` 重新生成页面。
- 修改页面样式或结构时，改 `src/generate_site.py`，不要只手工改 `index.html`。
- 修改视频时，替换 `assets/demo.mp4`，并确认页面测试通过。
- 提交前运行：

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

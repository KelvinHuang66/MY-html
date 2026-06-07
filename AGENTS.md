# 项目协作说明

## 项目概览

本项目是根据 `黄健文_个人简历-2026.pdf` 生成的 AI 算法工程师单页项目作品集。页面用于展示数字人、AIGC 视频、RAG/Agent、计算机视觉、模型部署等项目经验，包含文字、项目视觉图和浏览器端自动生成的视频模块。

当前项目是静态网页工程，核心产物是 `index.html`，可以本地预览，也可以通过 serveo SSH 隧道临时发布到公网。

## 当前目录状态

- 工作目录：`C:\Users\18813\Desktop\my-html`
- Git 远端：`https://github.com/KelvinHuang66/MY-html.git`
- 当前分支：`main`
- 当前本地状态：`main` 与 `origin/main` 对齐
- 注意：目录中存在 `.git` 和 `gitmeta`。此前因为 `.git` 权限问题，实际 Git 操作常用：

```powershell
git --git-dir=gitmeta --work-tree=. status --short --branch
```

## 主要文件

- `index.html`：生成后的单页作品集网页。
- `src/generate_site.py`：核心生成脚本，读取结构化项目数据，生成网页和项目图片。
- `data/resume_projects.json`：从简历整理出的结构化数据，包括个人信息、技能、指标和 5 个项目。
- `assets/*.png`：由生成脚本产出的 5 张项目视觉图。
- `tests/test_site_generation.py`：单元测试，验证页面生成、项目完整性、图片存在、视频标签存在以及隐私信息未泄露。
- `serve.py`：本地静态服务器，监听 `127.0.0.1:8000`。
- `run_local.ps1`：本地生成并启动预览服务。
- `start_public.ps1`：公网启动入口。
- `start_serveo_public.py`：启动 serveo 守护进程并等待公网 URL。
- `serveo_daemon.py`：生成页面、启动本地服务并建立 serveo SSH 反向隧道。
- `启动公网.bat`：Windows 双击启动公网服务入口。

## 页面内容结构

页面展示的 5 个核心项目来自 `data/resume_projects.json`：

1. 山水智境 4.0 · AIGC 与数字人能力
2. 云网数字人 · 智能交互与实时推流平台
3. 教学质量评估与数字人教师
4. 理化生实验评分与辅助教学系统
5. AI 智慧巡考系统

页面主要区块：

- 顶部导航与 Hero 区
- 项目指标
- 技术栈
- 浏览器端 Canvas 录制生成的 WebM 项目能力短片
- 项目经验时间线
- 页脚

## 生成逻辑

`src/generate_site.py` 会执行以下工作：

1. 读取 `data/resume_projects.json`。
2. 使用 Pillow 为每个项目生成一张 1280 x 780 的 PNG 视觉图。
3. 将项目数据、图片路径、技术栈和指标注入 HTML 模板。
4. 输出 `index.html`。

生成脚本依赖 `PIL / Pillow`，应使用项目虚拟环境里的 Python 执行。

## 本地预览

推荐先跑测试，再启动本地服务：

```powershell
Set-Location "C:\Users\18813\Desktop\my-html"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\run_local.ps1
```

浏览器打开：

```text
http://127.0.0.1:8000/
```

`run_local.ps1` 会先重新生成 `index.html` 和图片，然后启动 `serve.py`。

## 公网访问

当前公网方案使用 serveo SSH 隧道，不需要 ngrok authtoken。

```powershell
Set-Location "C:\Users\18813\Desktop\my-html"
.\start_public.ps1
```

也可以运行：

```powershell
.\启动公网.bat
```

启动流程：

1. `start_public.ps1` 调用虚拟环境 Python 执行 `start_serveo_public.py`。
2. `start_serveo_public.py` 清理旧的 `public_url.txt` 和 `serveo-daemon.log`。
3. 它会后台启动 `serveo_daemon.py`。
4. `serveo_daemon.py` 重新生成网页，在 `127.0.0.1:8011` 启动本地服务。
5. 然后通过 `C:\Windows\System32\OpenSSH\ssh.exe` 建立到 `serveo.net` 的反向隧道。
6. 脚本从 serveo 输出中提取 `https://...` 公网地址，写入 `public_url.txt`。

如果启动失败，优先查看：

- `serveo-daemon.log`
- `public_url.txt`
- 本机 OpenSSH 是否可用
- serveo.net 当前是否可连接

## 测试

测试命令：

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

测试覆盖：

- 项目数量是否为 5。
- 项目名称是否包含简历中的核心项目。
- 页面是否包含 `<video id="portfolio-video">`。
- 页面是否包含足够的图片引用。
- 每个项目对应的 PNG 图片是否存在且大小合理。
- 页面中不应出现乱码 token。
- 页面中不应暴露完整手机号或邮箱。

## Git 与提交注意事项

`.gitignore` 已排除虚拟环境、运行日志、公网 URL 文件、ngrok 配置和旧发布脚本等运行产物。

不要提交：

- `.venv/`
- `gitmeta/`
- `*.log`
- `*.out.log`
- `*.err.log`
- `server.runtime.log`
- `public_url.txt`
- `ngrok.yml`
- `publish_*.py`
- `.DS_Store`
- `Thumbs.db`

如 `.git` 权限异常，优先使用：

```powershell
git --git-dir=gitmeta --work-tree=. status --short --branch
git --git-dir=gitmeta --work-tree=. add <file>
git --git-dir=gitmeta --work-tree=. commit -m "提交信息"
git --git-dir=gitmeta --work-tree=. push origin main
```

## GitHub CLI 状态

当前机器没有安装 `gh`。此前尝试准备在 `tools` 目录安装 GitHub CLI portable 版本，但下载被中断，`tools` 目录目前为空。

如果之后要使用 GitHub CLI 备用方案，需要先安装并登录：

```powershell
gh --version
gh auth status
```

## 维护建议

- 修改项目内容时，优先改 `data/resume_projects.json`，再运行生成脚本。
- 修改页面样式或结构时，改 `src/generate_site.py`，不要只手工改 `index.html`，否则下次生成会覆盖。
- 修改后一定运行测试，确认页面、图片和隐私检查通过。
- 公网服务是临时隧道，地址会变化，不应把 `public_url.txt` 提交到 Git。
- 图片显示逻辑已经改为 `object-fit: contain`，用于避免项目图被裁切；后续调整样式时注意保留完整展示。

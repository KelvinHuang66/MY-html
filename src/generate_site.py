from __future__ import annotations

import html
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "resume_projects.json"
ASSET_DIR = ROOT / "assets"
OUT_PATH = ROOT / "index.html"


PALETTE = [
    ("#1f7a8c", "#b7e4ea", "#effafc"),
    ("#456990", "#d8e6f3", "#f4f8fb"),
    ("#2a9d8f", "#cdeee8", "#f2fbf8"),
    ("#d17a22", "#f6d8ad", "#fff8ee"),
    ("#7a5c99", "#e6dff0", "#fbf8ff"),
]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def rounded_rect(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], radius: int, fill: str, outline: str | None = None, width: int = 1) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def create_project_image(project: dict, index: int) -> str:
    ASSET_DIR.mkdir(exist_ok=True)
    primary, secondary, background = PALETTE[index % len(PALETTE)]
    img = Image.new("RGB", (1280, 780), background)
    draw = ImageDraw.Draw(img)
    title_font = font(44, True)
    small_font = font(24)
    tiny_font = font(18)

    # Abstract AI pipeline background.
    for i in range(11):
        x = 90 + i * 116
        y = 90 + int(math.sin(i * 0.8) * 34)
        draw.line((x, y + 280, x + 88, y + 220), fill=secondary, width=5)
        rounded_rect(draw, (x, y + 250, x + 78, y + 328), 20, "#ffffff", secondary, 2)
        draw.ellipse((x + 22, y + 272, x + 56, y + 306), fill=primary)

    rounded_rect(draw, (70, 60, 1210, 720), 28, "#ffffff", "#dce7ee", 2)
    draw.rectangle((70, 60, 1210, 164), fill=primary)
    draw.text((110, 92), f"0{index + 1}", fill="#ffffff", font=title_font)
    draw.text((210, 98), project["name"], fill="#ffffff", font=font(34, True))
    draw.text((110, 196), project["company"], fill="#263238", font=small_font)
    draw.text((110, 232), f"{project['period']} · {project['role']}", fill="#5f6b73", font=tiny_font)

    modules = project["tags"][:7]
    x, y = 110, 304
    for tag in modules:
        w = max(140, 28 + len(tag) * 13)
        if x + w > 1130:
            x = 110
            y += 62
        rounded_rect(draw, (x, y, x + w, y + 42), 12, secondary, None)
        draw.text((x + 16, y + 10), tag, fill="#17202a", font=tiny_font)
        x += w + 18

    flow_y = 535
    stages = ["Data", "Model", "Agent", "API", "Deploy"]
    for i, stage in enumerate(stages):
        sx = 135 + i * 220
        rounded_rect(draw, (sx, flow_y, sx + 138, flow_y + 82), 18, "#f9fbfd", "#cbd8e3", 2)
        draw.text((sx + 30, flow_y + 26), stage, fill=primary, font=small_font)
        if i < len(stages) - 1:
            draw.line((sx + 148, flow_y + 41, sx + 202, flow_y + 41), fill=primary, width=4)
            draw.polygon([(sx + 202, flow_y + 41), (sx + 188, flow_y + 31), (sx + 188, flow_y + 51)], fill=primary)

    out = ASSET_DIR / f"{project['id']}.png"
    img.save(out, "PNG", optimize=True)
    return f"assets/{out.name}"


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def pill_list(items: list[str]) -> str:
    return "".join(f"<span>{esc(item)}</span>" for item in items)


def bullet_list(items: list[str]) -> str:
    return "".join(f"<li>{esc(item)}</li>" for item in items)


def project_card(project: dict, image: str, index: int) -> str:
    return f"""
      <article class="project" id="{esc(project['id'])}">
        <div class="project-media">
          <img src="{esc(image)}" alt="{esc(project['name'])} 项目流程视觉图" loading="lazy">
        </div>
        <div class="project-body">
          <div class="project-kicker">项目 {index + 1:02d} · {esc(project['period'])}</div>
          <h3>{esc(project['name'])}</h3>
          <p class="company">{esc(project['company'])} / {esc(project['role'])}</p>
          <p>{esc(project['overview'])}</p>
          <div class="tags">{pill_list(project['tags'])}</div>
          <div class="detail-grid">
            <section>
              <h4>承担工作</h4>
              <ul>{bullet_list(project['responsibilities'])}</ul>
            </section>
            <section>
              <h4>难点与解法</h4>
              <ul>{bullet_list(project['challenges'])}</ul>
            </section>
          </div>
          <p class="impact"><strong>项目价值：</strong>{esc(project['impact'])}</p>
        </div>
      </article>
    """


def build_html(data: dict, project_images: list[str]) -> str:
    projects = data["projects"]
    nav = "".join(f"<a href=\"#{esc(p['id'])}\">{esc(p['name'].split('·')[0].strip())}</a>" for p in projects)
    metrics = "".join(f"<div class=\"metric\"><strong>{esc(m['value'])}</strong><span>{esc(m['label'])}</span></div>" for m in data["metrics"])
    skills = "".join(f"<li>{esc(skill)}</li>" for skill in data["skills"])
    project_html = "\n".join(project_card(p, project_images[i], i) for i, p in enumerate(projects))

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(data['profile']['name'])} · AI 算法工程师项目作品集</title>
  <meta name="description" content="基于黄健文 2026 简历生成的 AI 算法工程师项目作品集，展示数字人、AIGC、RAG Agent 与计算机视觉项目经验。">
  <style>
    :root {{
      --ink: #18232f;
      --muted: #64707d;
      --paper: #f6faf9;
      --panel: #ffffff;
      --line: #dce8e5;
      --teal: #1f7a8c;
      --mint: #2a9d8f;
      --leaf: #6a994e;
      --gold: #d17a22;
      --plum: #7a5c99;
      --shadow: 0 16px 44px rgba(24, 35, 47, .10);
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      font-family: "Microsoft YaHei", "PingFang SC", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      color: var(--ink);
      background: var(--paper);
      line-height: 1.68;
    }}
    a {{ color: inherit; text-decoration: none; }}
    .nav {{
      position: sticky;
      top: 0;
      z-index: 20;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 24px;
      padding: 14px clamp(20px, 4vw, 64px);
      background: rgba(246, 250, 249, .88);
      backdrop-filter: blur(14px);
      border-bottom: 1px solid rgba(220, 232, 229, .86);
    }}
    .brand {{ display: flex; align-items: center; gap: 10px; font-weight: 800; }}
    .brand-mark {{ width: 28px; height: 28px; border-radius: 7px; background: conic-gradient(from 160deg, var(--teal), var(--leaf), var(--gold), var(--plum), var(--teal)); }}
    .links {{ display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 12px 18px; font-size: 13px; color: #40505d; }}
    .hero {{
      min-height: 86vh;
      display: grid;
      grid-template-columns: minmax(0, 1.02fr) minmax(320px, .78fr);
      align-items: center;
      gap: clamp(26px, 5vw, 78px);
      padding: 74px clamp(20px, 5vw, 72px) 58px;
      background:
        linear-gradient(135deg, rgba(31,122,140,.10), rgba(42,157,143,.05) 42%, rgba(209,122,34,.09)),
        radial-gradient(circle at 85% 20%, rgba(122,92,153,.18), transparent 32%),
        var(--paper);
    }}
    .hero h1 {{ margin: 16px 0 18px; max-width: 820px; font-size: clamp(40px, 6.5vw, 84px); line-height: 1.04; letter-spacing: 0; }}
    .eyebrow {{ color: var(--teal); font-weight: 800; }}
    .hero p {{ max-width: 760px; margin: 0; color: #4b5b66; font-size: clamp(17px, 2vw, 22px); }}
    .hero-actions {{ display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px; }}
    .button {{ display: inline-flex; align-items: center; justify-content: center; min-height: 46px; padding: 0 18px; border-radius: 8px; border: 1px solid var(--line); background: #fff; font-weight: 800; }}
    .button.primary {{ background: var(--teal); color: #fff; border-color: var(--teal); }}
    .hero-visual {{
      min-height: 0;
      aspect-ratio: 1280 / 780;
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
      background: #f1f8f7;
      box-shadow: var(--shadow);
      position: relative;
    }}
    .hero-visual img {{ width: 100%; height: 100%; object-fit: contain; display: block; }}
    .visual-caption {{ position: absolute; left: 18px; right: 18px; bottom: 18px; padding: 14px 16px; border-radius: 8px; background: rgba(255,255,255,.88); backdrop-filter: blur(10px); color: #32414c; font-size: 14px; }}
    section.band {{ padding: 72px clamp(20px, 5vw, 72px); }}
    .wrap {{ width: min(1180px, 100%); margin: 0 auto; }}
    .section-head {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(280px, 430px); gap: 32px; align-items: end; margin-bottom: 30px; }}
    h2 {{ margin: 0; font-size: clamp(28px, 4vw, 48px); line-height: 1.15; letter-spacing: 0; }}
    .lead {{ margin: 0; color: var(--muted); }}
    .metrics {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; }}
    .metric {{ padding: 22px; border: 1px solid var(--line); border-radius: 8px; background: var(--panel); box-shadow: 0 8px 24px rgba(24,35,47,.06); }}
    .metric strong {{ display: block; color: var(--teal); font-size: 34px; line-height: 1; }}
    .metric span {{ display: block; margin-top: 10px; color: var(--muted); }}
    .skills {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; padding: 0; margin: 0; list-style: none; }}
    .skills li {{ padding: 14px 16px; background: #fff; border: 1px solid var(--line); border-radius: 8px; }}
    .timeline {{ display: grid; gap: 28px; }}
    .project {{ display: grid; grid-template-columns: minmax(320px, .82fr) minmax(0, 1fr); gap: 0; background: #fff; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; box-shadow: var(--shadow); }}
    .project-media {{ display: grid; align-items: start; background: #eef7f6; padding: 14px; }}
    .project-media img {{ width: 100%; height: auto; aspect-ratio: 1280 / 780; object-fit: contain; display: block; border-radius: 7px; background: #f6faf9; }}
    .project-body {{ padding: clamp(24px, 4vw, 42px); }}
    .project-kicker {{ color: var(--teal); font-size: 14px; font-weight: 900; }}
    h3 {{ margin: 8px 0 8px; font-size: clamp(25px, 3vw, 38px); line-height: 1.2; }}
    .company {{ margin-top: 0; color: var(--muted); font-weight: 700; }}
    .tags {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 18px 0 24px; }}
    .tags span {{ padding: 6px 10px; border-radius: 7px; color: #20303a; background: #eaf5f2; border: 1px solid #d2e7e1; font-size: 13px; font-weight: 700; }}
    .detail-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 22px; }}
    .detail-grid section {{ padding: 0; }}
    h4 {{ margin: 0 0 10px; font-size: 17px; }}
    ul {{ margin: 0; padding-left: 18px; }}
    li + li {{ margin-top: 7px; }}
    .impact {{ margin: 24px 0 0; padding: 15px 16px; border-left: 4px solid var(--gold); background: #fff8ee; border-radius: 0 8px 8px 0; }}
    .video-panel {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(280px, 420px); gap: 26px; align-items: center; padding: 24px; background: #fff; border: 1px solid var(--line); border-radius: 8px; box-shadow: var(--shadow); }}
    video {{ width: 100%; aspect-ratio: 16 / 9; background: #0f1f29; border-radius: 8px; display: block; }}
    .video-notes {{ color: var(--muted); }}
    .footer {{ padding: 42px clamp(20px, 5vw, 72px); color: #5f6b73; border-top: 1px solid var(--line); background: #ffffff; }}
    @media (max-width: 980px) {{
      .hero, .project, .video-panel, .section-head {{ grid-template-columns: 1fr; }}
      .metrics {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .links {{ display: none; }}
      .hero-visual {{ width: min(620px, 100%); margin: 0 auto; }}
    }}
    @media (max-width: 680px) {{
      .hero {{ padding-top: 48px; }}
      .metrics, .skills, .detail-grid {{ grid-template-columns: 1fr; }}
      .project-media {{ padding: 10px; }}
    }}
  </style>
</head>
<body>
  <nav class="nav" aria-label="主导航">
    <a class="brand" href="#top"><span class="brand-mark" aria-hidden="true"></span><span>{esc(data['profile']['name'])} · AI Portfolio</span></a>
    <div class="links">{nav}</div>
  </nav>

  <header class="hero" id="top">
    <div>
      <div class="eyebrow">{esc(data['profile']['education'])} / {esc(data['profile']['location'])}</div>
      <h1>{esc(data['profile']['title'])}<br>数字人与多模态项目作品集</h1>
      <p>{esc(data['profile']['summary'])}</p>
      <div class="hero-actions">
        <a class="button primary" href="#projects">查看项目</a>
        <a class="button" href="#video">观看能力短片</a>
      </div>
    </div>
    <figure class="hero-visual">
      <img src="{esc(project_images[0])}" alt="山水智境 4.0 项目视觉图">
      <figcaption class="visual-caption">覆盖 ComfyUI 工作流、数字人、语音克隆、文/图生视频、Agent 调用与服务化部署。</figcaption>
    </figure>
  </header>

  <main>
    <section class="band">
      <div class="wrap">
        <div class="section-head">
          <h2>从模型训练到产品落地的完整链路</h2>
          <p class="lead">{esc(data['profile']['contact_note'])}</p>
        </div>
        <div class="metrics">{metrics}</div>
      </div>
    </section>

    <section class="band">
      <div class="wrap">
        <div class="section-head">
          <h2>技术栈</h2>
          <p class="lead">围绕数字人、AIGC、RAG/Agent、视觉检测、模型压缩和推理部署形成的工程能力。</p>
        </div>
        <ul class="skills">{skills}</ul>
      </div>
    </section>

    <section class="band" id="video">
      <div class="wrap">
        <div class="section-head">
          <h2>项目能力短片</h2>
          <p class="lead">页面会在浏览器中自动生成一段 WebM 视频，用动态图层展示“知识库、Agent、语音、对口型、视频生成、部署”的项目链路。</p>
        </div>
        <div class="video-panel">
          <video id="portfolio-video" controls muted playsinline poster="{esc(project_images[1])}"></video>
          <div class="video-notes">
            <h3>视频内容结构</h3>
            <p>这段短片不是外链占位，而是页面加载后由 Canvas 动画录制为视频流并回填到 video 标签中，适合随网页一起部署展示。</p>
            <div class="tags"><span>RAG</span><span>Agent</span><span>TTS</span><span>Digital Human</span><span>Deployment</span></div>
          </div>
        </div>
      </div>
    </section>

    <section class="band" id="projects">
      <div class="wrap">
        <div class="section-head">
          <h2>项目经验</h2>
          <p class="lead">按简历原始项目拆解为项目背景、职责、技术栈、难点解法与价值结果，便于面试官快速抓住贡献边界。</p>
        </div>
        <div class="timeline">{project_html}</div>
      </div>
    </section>
  </main>

  <footer class="footer">
    <div class="wrap">© 2026 {esc(data['profile']['name'])} · 由简历内容生成的公网作品集展示页。</div>
  </footer>

  <script>
    async function buildPortfolioVideo() {{
      const video = document.getElementById('portfolio-video');
      if (!video || !('MediaRecorder' in window)) return;
      const canvas = document.createElement('canvas');
      canvas.width = 1280;
      canvas.height = 720;
      const ctx = canvas.getContext('2d');
      const stages = ['RAG 知识库', 'Agent 调度', 'TTS/克隆', '对口型', '视频生成', '部署推流'];
      const colors = ['#1f7a8c', '#2a9d8f', '#6a994e', '#d17a22', '#7a5c99', '#456990'];
      let frame = 0;
      const chunks = [];
      const stream = canvas.captureStream(24);
      const recorder = new MediaRecorder(stream, {{ mimeType: 'video/webm' }});
      recorder.ondataavailable = event => event.data.size && chunks.push(event.data);
      recorder.onstop = () => {{
        const blob = new Blob(chunks, {{ type: 'video/webm' }});
        video.src = URL.createObjectURL(blob);
        video.load();
      }};
      function draw() {{
        const t = frame / 24;
        ctx.fillStyle = '#f6faf9';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        const gradient = ctx.createLinearGradient(0, 0, 1280, 720);
        gradient.addColorStop(0, 'rgba(31,122,140,.20)');
        gradient.addColorStop(.52, 'rgba(42,157,143,.10)');
        gradient.addColorStop(1, 'rgba(209,122,34,.18)');
        ctx.fillStyle = gradient;
        ctx.fillRect(0, 0, 1280, 720);
        ctx.fillStyle = '#18232f';
        ctx.font = '700 54px Microsoft YaHei, sans-serif';
        ctx.fillText('AI 数字人项目链路', 86, 105);
        ctx.font = '28px Microsoft YaHei, sans-serif';
        ctx.fillStyle = '#5f6b73';
        ctx.fillText('从知识检索到视频生成，再到服务化部署', 90, 152);
        stages.forEach((stage, i) => {{
          const x = 90 + i * 190;
          const y = 320 + Math.sin(t * 1.4 + i) * 18;
          ctx.fillStyle = 'rgba(255,255,255,.88)';
          ctx.strokeStyle = '#d4e3df';
          ctx.lineWidth = 3;
          roundRect(ctx, x, y, 148, 102, 18);
          ctx.fill();
          ctx.stroke();
          ctx.fillStyle = colors[i];
          ctx.beginPath();
          ctx.arc(x + 74, y + 35, 22 + Math.sin(t * 2 + i) * 4, 0, Math.PI * 2);
          ctx.fill();
          ctx.fillStyle = '#18232f';
          ctx.font = '22px Microsoft YaHei, sans-serif';
          ctx.textAlign = 'center';
          ctx.fillText(stage, x + 74, y + 78);
          ctx.textAlign = 'left';
          if (i < stages.length - 1) {{
            ctx.strokeStyle = colors[i];
            ctx.lineWidth = 5;
            ctx.beginPath();
            ctx.moveTo(x + 158, y + 51);
            ctx.lineTo(x + 184, y + 51);
            ctx.stroke();
          }}
        }});
        ctx.fillStyle = '#1f7a8c';
        ctx.font = '700 30px Microsoft YaHei, sans-serif';
        ctx.fillText('RAG / LangGraph / LoRA / vLLM / MuseTalk / ComfyUI', 90, 620);
        frame += 1;
        if (frame < 120) requestAnimationFrame(draw);
        else recorder.stop();
      }}
      function roundRect(ctx, x, y, w, h, r) {{
        ctx.beginPath();
        ctx.moveTo(x + r, y);
        ctx.arcTo(x + w, y, x + w, y + h, r);
        ctx.arcTo(x + w, y + h, x, y + h, r);
        ctx.arcTo(x, y + h, x, y, r);
        ctx.arcTo(x, y, x + w, y, r);
        ctx.closePath();
      }}
      recorder.start();
      draw();
    }}
    window.addEventListener('load', buildPortfolioVideo);
  </script>
</body>
</html>
"""


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    images = [create_project_image(project, i) for i, project in enumerate(data["projects"])]
    OUT_PATH.write_text(build_html(data, images), encoding="utf-8")
    print(f"Generated {OUT_PATH}")
    print(f"Generated {len(images)} project images in {ASSET_DIR}")


if __name__ == "__main__":
    main()

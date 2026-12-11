#!/usr/bin/env python3
"""產生網站：掃描 albums/<slug>/ 底下的圖片，輸出 index.html 與 albums/<slug>/index.html。
新增相簿：建一個 albums/<新slug>/ 資料夾，放圖片＋album.json（title/desc/order），
可選 notes.txt（以 #01、#02… 開頭的段落會對應到檔名 01_、02_ 的圖片當說明），然後重跑 build.py。
"""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ALB = ROOT / "albums"
IMG = {".png", ".jpg", ".jpeg", ".gif", ".webp"}

CSS = """
*{box-sizing:border-box;min-width:0}html,body{overflow-x:hidden}main,figure,.desc,.warn,.legal{overflow-wrap:anywhere}img{max-width:100%}body{margin:0;font-family:"Microsoft JhengHei","PingFang TC","Noto Sans TC",sans-serif;background:#f4f5f7;color:#222}
header{background:#06c755;color:#fff;padding:18px 24px}header a{color:#fff;text-decoration:none}
h1{margin:0;font-size:22px}main{max-width:1100px;margin:0 auto;padding:20px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}
.card{background:#fff;border-radius:10px;box-shadow:0 1px 4px #0002;text-decoration:none;color:inherit;overflow:hidden;display:block}
.card img{width:100%;height:180px;object-fit:cover;object-position:top;border-bottom:1px solid #eee}
.card div{padding:12px 14px}.card h2{font-size:17px;margin:0 0 6px}.card p{margin:0;font-size:13px;color:#666}
.desc{background:#fff;border-left:4px solid #06c755;padding:10px 14px;margin-bottom:16px;font-size:14px}
.toc{background:#fff;padding:10px 14px;border-radius:8px;margin-bottom:20px;font-size:14px;columns:2}
.toc a{display:block;padding:2px 0;color:#0a58ca;text-decoration:none}
figure{background:#fff;margin:0 0 28px;padding:12px;border-radius:10px;box-shadow:0 1px 4px #0002}
figure img{width:100%;display:block;border:1px solid #ddd}
figcaption{font-weight:bold;margin-bottom:8px}pre{white-space:pre-wrap;background:#fafafa;border:1px solid #eee;padding:8px;font-size:13px;margin:8px 0 0}
.top{position:fixed;right:14px;bottom:14px;background:#06c755;color:#fff;padding:10px 14px;border-radius:22px;text-decoration:none;box-shadow:0 2px 6px #0004;font-size:15px}
.home{position:fixed;left:14px;bottom:14px;background:#fff;color:#06c755;border:2px solid #06c755;padding:8px 14px;border-radius:22px;text-decoration:none;font-weight:bold;box-shadow:0 2px 6px #0004;font-size:15px}
header{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:12px}
.hbtn{background:#fff;color:#06c755;border-radius:16px;padding:5px 12px;font-size:14px;font-weight:bold;white-space:nowrap}
.legal{margin-top:8px;border:1px solid #f0c36d;background:#fff8e6;border-radius:6px;padding:8px 10px;font-size:14px;line-height:1.6}
.lv{display:inline-block;color:#fff;border-radius:10px;padding:0 8px;font-size:13px;margin-right:6px}
.lv-h{background:#d93025}.lv-m{background:#f29900}.lv-l{background:#5f6368}
details summary{cursor:pointer;color:#555;font-size:14px;margin-top:8px}
.warn{background:#fdecea;border-left:4px solid #d93025;padding:10px 14px;margin-bottom:16px;font-size:14px}
@media(max-width:640px){main{padding:10px}h1{font-size:17px}header{padding:12px 14px}.toc{columns:1}figure{padding:8px;margin-bottom:18px}.card img{height:140px}pre{font-size:12px}}
"""


def page(title, body, base=""):
    nav = f'<a class="hbtn" href="{base}index.html">← 主畫面</a>' if base else ""
    return f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>{html.escape(title)}</title><style>{CSS}</style></head><body>
<header>{nav}<h1>{html.escape(title)}</h1></header><main>{body}</main></body></html>"""


def notes_map(p):
    out = {}
    if not p.exists():
        return out
    for blk in re.split(r"\n(?=#\d+)", p.read_text(encoding="utf-8")):
        m = re.match(r"#(\d+)", blk)
        if m:
            out[int(m.group(1))] = blk.strip()
    return out


def main():
    albums = []
    for d in sorted(p for p in ALB.iterdir() if p.is_dir()):
        meta = json.loads((d / "album.json").read_text(encoding="utf-8")) if (d / "album.json").exists() else {}
        imgs = sorted(f.name for f in d.iterdir() if f.suffix.lower() in IMG)
        if not imgs:
            continue
        notes = notes_map(d / "notes.txt")
        legal = json.loads((d / "legal.json").read_text(encoding="utf-8")) if (d / "legal.json").exists() else {}
        title = meta.get("title", d.name)
        toc, figs = [], []
        for i, f in enumerate(imgs, 1):
            cap = Path(f).stem.replace("_", " ")
            toc.append(f'<a href="#i{i}">{html.escape(cap)}</a>')
            m = re.match(r"(\d+)_", f)
            note = notes.get(int(m.group(1))) if m else None
            extra = ""
            lg = legal.get(str(int(m.group(1)))) if m else None
            if lg:
                lvl, law, why, dfn = lg
                c = "h" if "高" in lvl else ("m" if "中" in lvl else "l")
                extra += (f'<div class="legal"><span class="lv lv-{c}">風險 {html.escape(lvl)}</span><b>{html.escape(law)}</b><br>'
                          f'理由：{html.escape(why)}<br>可能抗辯：{html.escape(dfn)}</div>')
            if note:
                extra += f"<details><summary>原文與重點</summary><pre>{html.escape(note)}</pre></details>"
            figs.append(f'<figure id="i{i}"><figcaption>{html.escape(cap)}</figcaption>'
                        f'<a href="{f}" target="_blank"><img loading="lazy" src="{f}" alt="{html.escape(cap)}"></a>{extra}</figure>')
        warn = ('<div class="warn">⚖️ 法律分析由 AI 依文字內容初步判斷，<b>不是法律意見</b>，是否構成犯罪須由律師或法院認定。'
                '相關條文：刑法§309 公然侮辱、§310 誹謗（Ⅲ 能證明為真實者不罰）、§311③ 對可受公評之事適當評論不罰；'
                '民事上另可能涉及民法§184、§195 名譽權侵害賠償。</div>') if legal else ""
        body = (warn + f'<div class="desc">{html.escape(meta.get("desc", ""))}<br>共 {len(imgs)} 張，點圖片可開原圖。</div>'
                f'<div class="toc">{"".join(toc)}</div>{"".join(figs)}<a class="home" href="../../index.html">🏠 主畫面</a><a class="top" href="#">▲ 頂端</a>')
        (d / "index.html").write_text(page(title, body, "../../"), encoding="utf-8")
        albums.append((meta.get("order", 99), d.name, title, meta.get("desc", ""), imgs[0], len(imgs)))
    cards = "".join(
        f'<a class="card" href="albums/{s}/index.html"><img loading="lazy" src="albums/{s}/{cover}">'
        f'<div><h2>{html.escape(t)}</h2><p>{n} 張｜{html.escape(desc)}</p></div></a>'
        for _, s, t, desc, cover, n in sorted(albums))
    (ROOT / "index.html").write_text(page("太陽帝國 LINE 群組紀錄", f'<div class="cards">{cards}</div>'), encoding="utf-8")
    print(f"built {len(albums)} albums")


if __name__ == "__main__":
    main()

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
*{box-sizing:border-box}body{margin:0;font-family:"Microsoft JhengHei","PingFang TC","Noto Sans TC",sans-serif;background:#f4f5f7;color:#222}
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
.top{position:fixed;right:18px;bottom:18px;background:#06c755;color:#fff;padding:8px 12px;border-radius:20px;text-decoration:none}
"""


def page(title, body, base=""):
    return f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>{html.escape(title)}</title><style>{CSS}</style></head><body>
<header><a href="{base}index.html"><h1>{html.escape(title)}</h1></a></header><main>{body}</main></body></html>"""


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
        title = meta.get("title", d.name)
        toc, figs = [], []
        for i, f in enumerate(imgs, 1):
            cap = Path(f).stem.replace("_", " ")
            toc.append(f'<a href="#i{i}">{html.escape(cap)}</a>')
            m = re.match(r"(\d+)_", f)
            note = notes.get(int(m.group(1))) if m else None
            extra = f"<pre>{html.escape(note)}</pre>" if note else ""
            figs.append(f'<figure id="i{i}"><figcaption>{html.escape(cap)}</figcaption>'
                        f'<a href="{f}" target="_blank"><img loading="lazy" src="{f}" alt="{html.escape(cap)}"></a>{extra}</figure>')
        body = (f'<div class="desc">{html.escape(meta.get("desc", ""))}<br>共 {len(imgs)} 張，點圖片可開原圖。</div>'
                f'<div class="toc">{"".join(toc)}</div>{"".join(figs)}<a class="top" href="#">▲ 頂端</a>')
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

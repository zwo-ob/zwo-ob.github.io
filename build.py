"""data/ と pages/ から _site/ にサイトを作る。使い方: pip install -r requirements.txt && python build.py"""
import hashlib, re, shutil, sys
from pathlib import Path
import jinja2, markdown, yaml

R = Path(__file__).parent
OUT = R / "_site"
load = lambda n: yaml.safe_load((R / "data" / f"{n}.yml").read_text(encoding="utf-8"))
errors = []

# 公開してはいけないファイルが混ざっていたら止める
approved = set((R / "assets/programs/approved.txt").read_text(encoding="utf-8").split("\n"))
for f in R.rglob("*"):
    rel = f.relative_to(R).as_posix()
    if not f.is_file() or rel.startswith((".git/", "_site/")):
        continue
    if f.suffix.lower() in (".xml", ".zip", ".sql", ".csv", ".xlsx", ".docx"):
        errors.append(f"公開リポジトリに置けない種類のファイルです: {rel}")
    if f.suffix.lower() == ".pdf" and rel.split("/")[-1] not in approved:
        errors.append(f"確認済み一覧 (assets/programs/approved.txt) にないPDFです: {rel}")

site, ob, school, contests = map(load, ("site", "ob_concerts", "school_concerts", "contests"))
for items, p in ((ob, "ob"), (school, "school")):
    items.sort(key=lambda c: c["number"])
    for c in items:
        for key, d, exts in (("cover", "covers", "jpg png"), ("program", "programs", "jpg png")):
            for x in exts.split():
                f = f"assets/{d}/{p}-{c['number']:02d}.{x}"
                if (R / f).exists():
                    c[key] = f
contests.sort(key=lambda y: y["year"])
for y in contests:
    y["decade"] = y["year"] // 10 * 10

nav = [("index.html", "ホーム"), ("news.html", "お知らせ"), ("about.html", "OB会について"), ("join.html", "入会・支援"), ("ob-concerts.html", "OB演奏会"),
       ("school-concerts.html", "現役演奏会"), ("contests.html", "コンクール"), ("other-records.html", "ほかの記録")]
env = jinja2.Environment(loader=jinja2.FileSystemLoader(R / "templates"), autoescape=True, undefined=jinja2.ChainableUndefined)
shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir()
shutil.copytree(R / "assets", OUT / "assets", ignore=shutil.ignore_patterns("approved.txt", ".gitkeep"))
# 見た目を変えたとき、閲覧側に残った古い style.css が使われないようにする
css_version = hashlib.sha256((R / "assets/style.css").read_bytes()).hexdigest()[:8]
base = dict(css_version=css_version, site=site, nav=nav, ob=ob, school=school, contests=contests)
for p in sorted((R / "pages").glob("*.md")):
    _, head, body = p.read_text(encoding="utf-8").split("---\n", 2)
    meta = yaml.safe_load(head)
    body = body.replace("{{email}}", site["email_display"])
    for name, url in site["short_urls"].items():
        body = body.replace("{{" + name + "}}", url)
    html = jinja2.utils.markupsafe.Markup(markdown.markdown(body, extensions=["tables", "sane_lists", "toc", "attr_list"]))
    f = p.stem + ".html"
    items = {"ob": ob, "school": school}.get(meta.get("items"))
    (OUT / f).write_text(env.get_template(meta.get("template", "base.html")).render(**base, **{k: v for k, v in meta.items() if k not in ("items", "template")}, items=items, body=html, file=f), encoding="utf-8")
(OUT / "index.html").write_text(env.get_template("index.html").render(**base, file="index.html"), encoding="utf-8")
(OUT / ".nojekyll").touch()
# 検索エンジンに全ページを知らせる一覧。ページを増やすと自動で加わる
SITE = "https://zwo-ob.github.io/"
urls = [SITE] + [SITE + f.name for f in sorted(OUT.glob("*.html")) if f.name != "index.html"]
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
# 短いURL。GitHub Pagesでは /form-join で form-join.html が開くので、そこからフォームへ移す。検索結果には出さない
for name, url in site["short_urls"].items():
    f = OUT / f"{name}.html"
    if not re.fullmatch(r"[a-z0-9-]+", name) or f.exists():
        errors.append(f"短いURLに使えない名前です: {name}")
    elif not url.startswith("https://"):
        errors.append(f"短いURLの移り先は https:// で始めてください: {name}")
    else:
        f.write_text(env.get_template("redirect.html").render(url=url, site=site), encoding="utf-8")
shutil.copytree(R / "static", OUT, dirs_exist_ok=True)  # そのままの形で一番上に置くファイル

# サイト内のリンク切れを調べる
for f in OUT.glob("*.html"):
    for u in re.findall(r'(?:href|src)="([^"]+)"', f.read_text(encoding="utf-8")):
        if re.match(r"https?:|mailto:", u):
            continue
        name, _, anchor = u.partition("#")
        name = name.split("?")[0]
        t = OUT / name if name else f
        if not t.exists():
            errors.append(f"リンク切れ: {f.name} → {u}")
        elif anchor and f'id="{anchor}"' not in t.read_text(encoding="utf-8"):
            errors.append(f"リンク切れ: {f.name} → {u}")
if errors:
    sys.exit("\n".join(errors))
print("完了:", len(list(OUT.glob("*.html"))), "ページ")

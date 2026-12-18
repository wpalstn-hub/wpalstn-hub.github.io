"""Build the static site into an output folder.

usage: python3 build_site.py <site_src_dir> <blog_md_dir> <out_dir> <site_url>
site_url has no trailing slash, e.g. https://name.github.io/repo
"""
import re
import shutil
import sys
from datetime import date
from pathlib import Path

import markdown

src, md_dir, out, site_url = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4].rstrip("/")

GUIDES = [
    ("blog1_33_refund.md", "33-refund.html",
     "3.3% 떼고 받은 프리랜서의 5월 종합소득세 환급·납부액 계산 순서와 월 100·200·300만원 예시. 장부 기준과 단순경비율 기준 비교."),
    ("blog2_tax_calendar.md", "tax-calendar-2027.html",
     "2027년 프리랜서·1인사업자 세금 신고 일정(1월 부가세, 2월 사업장현황신고, 5월 종합소득세, 7월 부가세, 11월 중간예납)과 준비 체크리스트."),
]

TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · 프리랜서 세금노트</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=IBM+Plex+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../style.css">
</head>
<body>
<header class="site-head">
  <a class="site-name" href="../">프리랜서 세금노트</a>
  <nav class="site-nav" aria-label="글 목록">
    <a href="../">환급 계산기</a>
    <a href="33-refund.html">3.3% 환급 계산법</a>
    <a href="tax-calendar-2027.html">2027 세금 일정</a>
  </nav>
</header>
<main class="article">
{body}
<hr>
<p>내 숫자로 바로 계산해 보려면 <a href="../">프리랜서 3.3% 환급 계산기</a>를 쓰세요. 수입과 경비만 넣으면 장부 기준과 단순경비율 기준의 5월 정산액을 나란히 보여줍니다.</p>
</main>
<footer class="site-foot"><p>프리랜서 세금노트는 일반적인 계산 구조를 안내합니다. 실제 신고는 홈택스나 세무 전문가를 통해 확인하세요.</p></footer>
</body>
</html>
"""

if out.exists():
    shutil.rmtree(out)
(out / "guide").mkdir(parents=True)

for name in ("index.html", "style.css", "calc.js"):
    text = (src / name).read_text(encoding="utf-8").replace("{{SITE_URL}}", site_url)
    (out / name).write_text(text, encoding="utf-8")
# IndexNow key file (32 hex chars + .txt) must stay at the site root
for key_file in src.glob("*.txt"):
    if re.fullmatch(r"[0-9a-f]{32}\.txt", key_file.name):
        shutil.copy(key_file, out / key_file.name)

pages = [site_url + "/"]
for md_name, html_name, desc in GUIDES:
    md = (md_dir / md_name).read_text(encoding="utf-8")
    md = re.sub(r"^> 추천 태그:.*\n", "", md, flags=re.M)  # blog-only tag line
    title = re.search(r"^# (.+)$", md, flags=re.M).group(1).strip()
    md = md.replace("구매 링크: https://wpalstn.gumroad.com/l/cqeywo",
                    "[세금장부 시트 자세히 보기 ($11)](https://wpalstn.gumroad.com/l/cqeywo)")
    body = markdown.markdown(md, extensions=["tables", "sane_lists"])
    body = body.replace("<table>", '<div class="table-scroll"><table>').replace("</table>", "</table></div>")
    body = body.replace("<li>[ ] ", "<li>")
    url = f"{site_url}/guide/{html_name}"
    pages.append(url)
    (out / "guide" / html_name).write_text(
        TEMPLATE.format(title=title, desc=desc, url=url, body=body), encoding="utf-8")

today = date.today().isoformat()
(out / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in pages)
    + "</urlset>\n", encoding="utf-8")
(out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {site_url}/sitemap.xml\n", encoding="utf-8")
(out / ".nojekyll").write_text("", encoding="utf-8")
print("built", len(pages), "pages into", out)

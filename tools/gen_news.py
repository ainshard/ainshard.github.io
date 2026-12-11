#!/usr/bin/env python3
"""seo.db(seo_posts) 읽기전용 → data/news.json (서비스 글 최신 6건). 블로그 발행은 하지 않음."""
import json, sqlite3, sys, pathlib
DB = sys.argv[1] if len(sys.argv) > 1 else "/home/ubuntu/blog_bot/seo.db"
out = pathlib.Path(__file__).resolve().parent.parent / "data" / "news.json"
c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
rows = c.execute("select log_no,title,post_date,kind from seo_posts where active=1 and ignored=0 and kind in ('매트리스','패브릭소파','가죽소파','카페트','소파') order by post_date desc limit 6").fetchall()
posts = [{"title": t, "date": d, "kind": k, "url": f"https://blog.naver.com/home_care_solution/{n}"} for n, t, d, k in rows]
out.write_text(json.dumps({"posts": posts}, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(posts), "posts ->", out)

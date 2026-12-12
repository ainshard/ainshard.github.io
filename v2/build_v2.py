#!/usr/bin/env python3
"""v2 prototype: copy the LD blocks and verification metas from the live index.html into _src.html."""
import re, pathlib
here = pathlib.Path(__file__).parent
live = (here.parent / 'index.html').read_text(encoding='utf-8')
src = (here / '_src.html').read_text(encoding='utf-8')
ld = '\n'.join(re.findall(r'<script type="application/ld\+json">.*?</script>', live, flags=re.S))
ver = '\n'.join(re.findall(r'<meta name="(?:business-profile|naver-site)-verification"[^>]*>', live))
# v2 wording asked by the client 2026-12-12; the live site keeps its own until v2 ships
ld = ld.replace('고온 스팀 추가금은 0원입니다.', '스팀 추가금은 없습니다(모든 케어에 스팀청소가 포함됩니다).')
out = src.replace('<!--LD-->', ld).replace('<!--VERIFY-->', ver)
(here / 'index.html').write_text(out, encoding='utf-8')
print('ok', len(out), 'LD', ld.count('ld+json'))

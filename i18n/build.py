"""Builds one page per language from index.html and support.html.

Run `python3 i18n/build.py` after changing index.html, support.html or any i18n/*.txt.
Each i18n/<lang>.txt holds the same lines, in the same order, as i18n/en.txt.
Vietnamese comes from the data-vi attributes and data-lang="vi" blocks in the pages.
"""
import html, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://numickgame.github.io/'
# url folder: (html lang, own name, direction)
L = {'': ('en', 'English'), 'es': ('es', 'Español'), 'pt': ('pt-BR', 'Português (Brasil)'), 'fr': ('fr', 'Français'),
     'de': ('de', 'Deutsch'), 'it': ('it', 'Italiano'), 'ru': ('ru', 'Русский'), 'tr': ('tr', 'Türkçe'), 'ar': ('ar', 'العربية'),
     'hi': ('hi', 'हिन्दी'), 'id': ('id', 'Bahasa Indonesia'), 'th': ('th', 'ไทย'), 'vi': ('vi', 'Tiếng Việt'), 'ja': ('ja', '日本語'),
     'ko': ('ko', '한국어'), 'zh': ('zh-Hans', '简体中文'), 'zh-tw': ('zh-Hant', '繁體中文')}
rd = lambda p: (R / p).read_text(encoding='utf-8')
EN = rd('i18n/en.txt').splitlines()
bad = []

def table(d):
    t = rd(f'i18n/{d}.txt').splitlines()
    assert len(t) == len(EN), f'{d}: {len(t)} lines, expected {len(EN)}'
    return dict(zip(EN, t))

def tr(d, T, en, vi=None):
    if d == '': return en
    if d == 'vi' and vi is not None: return vi
    m = re.fullmatch(r'(.+) privacy policy', en)
    if m: return T['{g} privacy policy'].replace('{g}', m[1])
    if en not in T: bad.append(en); return en
    return T[en]

def head(s, d, page):
    url = SITE + (d + '/' if d else '') + page
    s = re.sub(r'<html lang="[^"]*"[^>]*>', f'<html lang="{L[d][0]}"' + (' dir="rtl"' if d == 'ar' else '') + '>', s)
    s = re.sub(r'(og:url" content=")[^"]*', lambda m: m[1] + url, s)
    s = re.sub(r'\n<!--langs-->.*?<!--/langs-->', '', s, flags=re.S)
    alt = ''.join(f'<link rel="alternate" hreflang="{v[0]}" href="{SITE}{k + "/" if k else ""}{page}">\n' for k, v in L.items())
    s = s.replace('\n</head>', f'\n<!--langs--><link rel="canonical" href="{url}">\n{alt}<link rel="alternate" hreflang="x-default" href="{SITE}{page}"><!--/langs-->\n</head>')
    return s

def picker(s, d, page, langs=None):
    o = ''.join(f'<option value="/{k + "/" if k else ""}{page}" lang="{v[0]}"{" selected" if k == d else ""}>{v[1]}</option>' for k, v in L.items() if langs is None or k in langs)
    return re.sub(r'<button id="lang">.*?</button>|<select id="lang".*?</select>', lambda m: f'<select id="lang" aria-label="Language">{o}</select>', s, flags=re.S)

def absolute(s, d):
    here = f'/{d}/' if d else '/'
    def f(m):
        a, u = m[1], m[2]
        if re.match(r'(https?:|mailto:|/|#|data:)', u): return m[0]
        if u.startswith('index.html'): return f'{a}="{here}{u[10:]}"'
        if u == 'support.html': return f'{a}="{here}support.html"'
        if u == 'terms.html' and d == 'vi': return f'{a}="/vi/terms.html"'
        return f'{a}="/{u}"'
    return re.sub(r'\b(href|src|srcset)="([^"]*)"', f, s)

def strings(s, d, T):
    def f(m):
        en, vi = html.unescape(m[3]), html.unescape(m[4])
        return f'<{m[1]}{m[2]}>{html.escape(tr(d, T, en, vi), quote=False)}</{m[1]}>'
    return re.sub(r'<(\w+)((?: [^<>]*?)?) data-en="([^"]*)" data-vi="([^"]*)">[^<]*</\1>', f, s)

def block(s, d, T, want):
    """keep one data-lang block, translated"""
    a, b = re.search(r'<div data-lang="en">(.*?)</div><div data-lang="vi" hidden>(.*?)</div></div>\n</main>', s, re.S).groups()
    body = b if d == 'vi' else a
    if d not in ('', 'vi'):
        def f(m):
            raw = m[2]; t = html.unescape(raw).strip()
            if not t or t in NAMES or '@' in t or t == '.': return m[0]
            return m[1] + raw.replace(raw.strip(), html.escape(tr(d, T, t), quote=False)) + '<'
        body = re.sub(r'(>)([^<]+)<', f, body)
        if d in ('ja', 'zh', 'zh-tw', 'th'): body = re.sub(r'</a>\.</p>', '</a></p>', body)
        if d == 'hi': body = body.replace('</a>.</p>', '</a></p>')
    return re.sub(r'<div data-lang="en">.*?</div></div>\n</main>', lambda m: body + '</div>\n</main>', s, flags=re.S)

home, sup, terms = rd('index.html'), rd('support.html'), rd('terms.html')
NAMES = {html.unescape(x) for x in re.findall(r'<h2>([^<]*)</h2>', home)}
for d in L:
    T = {} if d in ('', 'vi') else table(d)
    if d: (R / d).mkdir(exist_ok=True)
    for page, src in (('', home), ('support.html', sup)) + ((('terms.html', terms),) if d == 'vi' else ()):
        langs = ('', 'vi') if page == 'terms.html' else None
        s = picker(src, d, page, langs)
        if page != 'terms.html': s = head(s, d, page)
        if d == '':   # the English pages stay the editable source
            (R / (page or 'index.html')).write_text(s, encoding='utf-8', newline=''); continue
        if page: s = block(s, d, T, page)
        else:
            s = re.sub(r'(<section class="game.*?</section>)', lambda m: re.sub(r'(<img [^>]*alt=")[^"]*', lambda k: k[1] + re.search(r'<h2>([^<]*)', m[1])[1], m[1]), s, flags=re.S)
            pitch = tr(d, T, EN[4], html.unescape(re.search(re.escape(EN[4]) + r'" data-vi="([^"]*)', home)[1]))
            s = re.sub(r'((?:name="description"|property="og:description") content=")[^"]*', lambda m: m[1] + html.escape(pitch), s)
        if page == 'support.html':
            t = tr(d, T, 'Support', 'Hỗ trợ')
            s = re.sub(r'<title>[^<]*', f'<title>{t} | Numick Games', s); s = re.sub(r'(og:title" content=")[^"]*', lambda m: m[1] + t + ' | Numick Games', s)
        if page == 'terms.html':
            s = re.sub(r'<html lang="[^"]*"', '<html lang="vi"', s); s = re.sub(r'<title>[^<]*', '<title>Điều khoản sử dụng | Numick Games', s)
        s = absolute(strings(s, d, T), d)
        (R / d / (page or 'index.html')).write_text(s, encoding='utf-8', newline='')
terms2 = picker(terms, '', 'terms.html', ('', 'vi'))
(R / 'terms.html').write_text(terms2, encoding='utf-8', newline='')
urls = [SITE + (d + '/' if d else '') + p for d in L for p in ('', 'support.html')] + [SITE + 'terms.html', SITE + 'vi/terms.html']
(R / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n', encoding='utf-8')
if bad: sys.exit('Missing translations: ' + repr(sorted(set(bad))))
print('ok', len(L), 'languages')

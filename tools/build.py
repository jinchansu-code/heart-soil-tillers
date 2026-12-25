import json, re, html, sys

B = '/tmp/build/'
BOOKS = [
    ('p', '참가자책자', '참가자 책자', '마음밭 갈기 4주 · 모두'),
    ('g', '기경자노트', '기경자 노트', '리더 과정 5–13주'),
    ('l', '인도자안내', '인도자 안내', '4주 기경 모임을 이끄는 분'),
    ('o', '12주과정_운영안내', '과정 운영 안내', '담임목사용'),
]
GREEN, BROWN, MUTED = '3E5C3A', '8A6A45', '6B6B6B'

def esc(s):
    return html.escape(s, quote=True)

def ptext(b):
    return b['text'] if b['t'] == 'p' else ''

def has_text(blocks):
    for b in blocks:
        if b['t'] == 'p' and b['text'].strip():
            return True
        if b['t'] == 'tbl':
            for r in b['rows']:
                for c in r:
                    if has_text(c['blocks']):
                        return True
    return False

# 개정판(2026-12)에서 쓰는 칸이 새로 끼어든 단원의 칸 이름표.
# 새 문서의 순서대로, 숫자는 처음 판에서 쓰던 칸 번호이고 'n1'은 새로 생긴 칸이다.
# 이미 휴대폰에 저장된 답이 다른 칸으로 옮겨 가지 않게 하려면 숫자를 바꾸지 말 것.
R = lambda a, b: list(range(a, b + 1))
IDS = {
    'l9': [1, 2, 3, 'n1', 4],
    'g6': R(1, 4) + ['n1', 5, 6, 7, 8, 'n2', 9] + R(10, 14) + [15, 16, 'n3', 17] + R(18, 25),
    'g7': R(1, 10) + ['n1', 11, 'n2', 12, 13, 'n3', 14, 'n4'] + R(16, 21) + ['n5', 22] + R(23, 32),
    'g12': [1, 2, 3, 'n1'] + R(6, 13),
    'g14': [1, 2, 3, 'n1'] + R(6, 13),
    'g16': [1, 2, 3, 'n1'] + R(6, 13),
    'o4': [1, 2, 4, 'n1', 'n2', 5, 'n3'],
}
NO_INPUT = {'o3'}  # 빈칸이 '위와 같음'을 뜻하는 일정표
FIX = [('이 과정는', '이 과정은')]  # 원본 오타

class Page:
    def __init__(self, pid):
        self.pid = pid
        self.n = 0
    def fid(self):
        self.n += 1
        ids = IDS.get(self.pid)
        return f'{self.pid}.{ids[self.n - 1] if ids else self.n}'

def inline(b, pg):
    txt = b['text']
    if re.search(r'_{3,}|.☐', txt):
        parts = re.split(r'(_{3,}|☐)', txt)
        out = []
        for part in parts:
            if part == '☐':
                out.append(f'<input type="checkbox" class="ick" data-f="{pg.fid()}" aria-label="표시">')
            elif re.fullmatch(r'_{3,}', part):
                w = min(max(len(part) // 2, 4), 30)
                out.append(f'<input class="blank" data-f="{pg.fid()}" style="width:{w}ch" aria-label="빈칸">')
            else:
                out.append(esc(part))
        return ''.join(out)
    out = []
    for t, pr in b['runs']:
        s = esc(t).replace('\n', '<br>')
        if pr.get('b') and not b['b']:
            s = f'<b>{s}</b>'
        out.append(s)
    return ''.join(out)

def para(b, pg, in_cell=False):
    t = b['text']
    if not t.strip():
        return ''
    sz = b['sz'] or 21
    c = b['c']
    if t.lstrip().startswith('☐'):
        label = esc(t.lstrip()[1:].strip())
        return f'<label class="ck"><input type="checkbox" data-f="{pg.fid()}"><span>{label}</span></label>'
    if '\t' in t and len(t.split('\t')[0]) <= 6:
        who, rest = t.split('\t', 1)
        return f'<p class="dl"><b>{esc(who)}</b><span>{esc(rest)}</span></p>'
    if c == GREEN and b['b'] and sz >= 25:
        return f'<h3 class="h2">{esc(t)}</h3>'
    if c == GREEN and b['b'] and sz >= 22:
        return f'<p class="big">{esc(t)}</p>'
    if c == BROWN and b['b'] and sz >= 22:
        return f'<h4>{inline(b, pg)}</h4>'
    if c == BROWN and sz >= 20 and not b['b']:
        return f'<p class="note">{inline(b, pg)}</p>'
    if c == BROWN and b['b']:
        return f'<p class="lead">{inline(b, pg)}</p>'
    if c == MUTED:
        cls = 'ref' if sz <= 18 else 'muted'
        if b['jc'] == 'right' or (sz <= 18 and len(t) < 60 and re.search(r'\d+:\d+|White|편', t)):
            cls = 'ref'
        return f'<p class="{cls}">{inline(b, pg)}</p>'
    if c == GREEN:
        return f'<p class="gq">{inline(b, pg)}</p>'
    cls = []
    if b['jc'] == 'center':
        cls.append('c')
    if b['b'] and in_cell:
        cls.append('bl')
    if re.match(r'^[A-Z“"]', t) and re.search(r'[a-z]{3}', t) and not re.search(r'[가-힣]', t):
        cls.append('en')
    ca = f' class="{" ".join(cls)}"' if cls else ''
    return f'<p{ca}>{inline(b, pg)}</p>'

def blocks_html(bs, pg, in_cell=False):
    return ''.join(para(b, pg, in_cell) if b['t'] == 'p' else table(b, pg) for b in bs)

SHD = {'E6EDE1': 'g', 'ECF1E7': 'g2', 'F5F1E8': 's'}

def cell_html(c, pg, many_cols):
    if not has_text(c['blocks']):
        if pg.pid in NO_INPUT:
            return ''
        if pg.pid == 'g19':  # 1~5점을 적는 칸
            return f'<input class="blank" inputmode="numeric" maxlength="1" data-f="{pg.fid()}" style="width:4ch" aria-label="1에서 5점">'
        rows = 1 if many_cols else 3
        return f'<textarea data-f="{pg.fid()}" rows="{rows}" aria-label="쓰기"></textarea>'
    txt = ''.join(ptext(b) for b in c['blocks']).strip()
    if txt == '☐':
        return f'<input type="checkbox" data-f="{pg.fid()}" aria-label="표시">'
    return blocks_html(c['blocks'], pg, True)

def table(b, pg):
    rows = b['rows']
    ncol = max(sum(c['span'] for c in r) for r in rows)
    if not has_text([b]):
        if ncol == 1:
            if len(rows) < 3:
                return f'<textarea data-f="{pg.fid()}" rows="{2 * len(rows) + 1}" aria-label="쓰기"></textarea>'
            return ''.join(f'<textarea data-f="{pg.fid()}" rows="1" aria-label="쓰기"></textarea>' for _ in rows)
        body = ''.join('<tr>' + ''.join(f'<td colspan="{c["span"]}"><textarea data-f="{pg.fid()}" rows="2" aria-label="쓰기"></textarea></td>' for c in r) + '</tr>' for r in rows)
        return f'<div class="scroll"><table class="grid">{body}</table></div>'
    if ncol == 1:
        out = []
        for r in rows:
            c = r[0]
            k = SHD.get(c['shd'], '')
            if not has_text(c['blocks']):
                out.append(f'<textarea data-f="{pg.fid()}" rows="3" aria-label="쓰기"></textarea>')
            else:
                out.append(f'<div class="box {k}">{blocks_html(c["blocks"], pg, True)}</div>')
        return ''.join(out)
    first = rows[0]
    head = all(c['shd'] for c in first) or all(all(bb.get('b') for bb in c['blocks'] if bb['t'] == 'p' and bb['text'].strip()) for c in first if has_text(c['blocks']))
    trs = []
    for i, r in enumerate(rows):
        tag = 'th' if (i == 0 and head and len(rows) > 1) else 'td'
        cells = []
        for c in r:
            k = SHD.get(c['shd'], '') if tag == 'td' else ''
            cl = f' class="{k}"' if k else ''
            sp = f' colspan="{c["span"]}"' if c['span'] > 1 else ''
            inner = '' if (tag == 'th' and not has_text(c['blocks'])) else cell_html(c, pg, ncol > 1)
            cells.append(f'<{tag}{cl}{sp}>{inner}</{tag}>')
        trs.append('<tr>' + ''.join(cells) + '</tr>')
    return f'<div class="scroll"><table>{"".join(trs)}</table></div>'

def is_h1(b):
    return b['t'] == 'p' and b['c'] == GREEN and b['b'] and (b['sz'] or 0) >= 36 and (b['sz'] or 0) < 60

pages = []
seen_about = False
for key, fn, name, sub in BOOKS:
    bl = json.load(open(B + fn + '.json'))
    idx = [i for i, b in enumerate(bl) if is_h1(b)]
    for n, i in enumerate(idx):
        end = idx[n + 1] if n + 1 < len(idx) else len(bl)
        title = bl[i]['text'].strip()
        # kicker = last short non-empty paragraph before h1
        kick = ''
        j = i - 1
        while j >= 0 and bl[j]['t'] == 'p' and not bl[j]['text'].strip():
            j -= 1
        if j >= 0 and bl[j]['t'] == 'p' and len(bl[j]['text'].strip()) < 30 and not is_h1(bl[j]):
            kick = bl[j]['text'].strip()
        body = bl[i + 1:end]
        # drop trailing kicker of next page
        if n + 1 < len(idx):
            k = len(body) - 1
            while k >= 0 and body[k]['t'] == 'p' and not body[k]['text'].strip():
                k -= 1
            if k >= 0 and body[k]['t'] == 'p' and len(body[k]['text'].strip()) < 30:
                body = body[:k]
        pid = f'{key}{len([p for p in pages if p["book"] == key]) + 1}'
        pg = Page(pid)
        h = blocks_html(body, pg)
        for a, b in FIX:
            h = h.replace(a, b)
        assert pid not in IDS or pg.n == len(IDS[pid]), (pid, pg.n)
        pages.append({'id': pid, 'book': key, 'kick': kick, 'title': title, 'html': h, 'nf': pg.n, 'about': title == '전인적 소그룹이란?'})

for p in pages:
    print(p['id'], p['kick'], '|', p['title'], p['nf'], len(p['html']), file=sys.stderr)

json.dump(pages, open(B + 'pages.json', 'w'), ensure_ascii=False)

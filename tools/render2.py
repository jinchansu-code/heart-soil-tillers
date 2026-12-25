import json, re, sys, html, os
V = sys.argv[1]
PURL, LURL, CURL = (sys.argv[2:] + ['', '', ''])[:3]
P = {p['id']: p for p in json.load(open('/tmp/build/pages.json'))}
esc = lambda s: html.escape(s, quote=True)

def split(h, pat):
    parts = re.split(pat, h)
    pre = parts[0]
    tabs = [(re.sub('<[^>]+>', '', parts[i]).strip(), parts[i + 1]) for i in range(1, len(parts), 2)]
    return pre, tabs

H2 = r'<h3 class="h2">(.*?)</h3>'
BIG = r'<p class="big">(.*?)</p>'

def page_tabs(pid, first='읽기'):
    pre, tabs = split(P[pid]['html'], H2)
    sub = ''
    m = re.fullmatch(r'\s*<p class="muted">([^<]{1,40})</p>\s*', pre)
    if m:
        sub, pre = m.group(1), ''
    out = []
    if re.sub('<[^>]+>', '', pre).strip():
        out.append((first, pre))
    for n, h in tabs:
        # 긴 제목은 탭 이름만 줄이고, 뒷부분은 본문 첫 줄로 살린다
        if n.startswith('매주 모임은 이렇게 흘러갑니다 — '):
            n, rest = n.split(' — ', 1)
            h = f'<p class="muted">{rest}.</p>' + h
        out.append((n, h))
    return sub, out

# check tables from p8, per week
p8pre, p8weeks = split(P['p8']['html'], BIG)
last = p8weeks[-1]
cut = last[1].find('<h3 class="h2">')
p8after = last[1][cut:]
p8weeks[-1] = (last[0], last[1][:cut])
check_tab = [('저녁 점검', p8pre + f'<p class="big">{n}</p>' + h) for n, h in p8weeks]

WEEKQ = [
    ('무엇이 내 마음을 밟고 지나갔나? 내가 닫아건 자리는 어디인가?', '삭개오 (눅 19장)'),
    ('어릴 때 내려 버린 결론은 무엇인가?', '사마리아 여인 (요 4장)'),
    ('내 마음 한가운데 누가 앉아 있나?', '마르다와 마리아 (눅 10장)'),
    ('나는 무엇에 붙어 있는가?', '베드로의 회복 (요 21장)'),
]

units, groups = [], []
def unit(uid, kick, title, tabs, sub='', mem=None, n=None):
    units.append(dict(id=uid, kick=kick, title=title, sub=sub, mem=mem, n=n, tabs=[t for t, _ in tabs], html=[h for _, h in tabs]))
    return uid

def single(uid, pid, kick=None, title=None):
    sub, tabs = page_tabs(pid)
    return unit(uid, kick if kick is not None else P[pid]['kick'], title or P[pid]['title'], tabs, sub)

def week_tabs(i):
    pid = f'p{4 + i}'
    sub, tabs = page_tabs(pid)
    names = {'이번 주 한 걸음': '한 걸음', '삶으로 — 석 달 한 걸음': '석 달 한 걸음'}
    tabs = [(names.get(n, n), h) for n, h in tabs]
    return sub, tabs + [check_tab[i]]

KICKS = ['첫째 주', '둘째 주', '셋째 주', '넷째 주']
if V == 'p':
    g1 = [single('intro1', 'p1'), single('intro2', 'p2'), single('intro3', 'p3')]
    g2 = []
    for i in range(4):
        sub, tabs = week_tabs(i)
        g2.append(unit(f'w{i+1}', KICKS[i], P[f'p{4+i}']['title'], tabs, sub, mem=dict(l='이번 주 질문 · 예수님의 만남: ' + WEEKQ[i][1], x=WEEKQ[i][0]), n=i + 1))
    _, aft = split(p8after, H2)
    g3 = [unit('after', '네 주 다음에는', '가꾸기 모임으로', aft)]
    groups = [('처음이라면', g1, 'intro'), ('4주 과정', g2, 'lesson'), ('그다음', g3, 'intro')]
    META = dict(kicker='전인적 소그룹 4주 · 참가자 책자', title='마음밭 갈기', brand='마음밭 갈기', range='길가밭 · 돌밭 · 가시밭 · 옥토 — 네 번의 만남',
                motto=dict(x='또 새 영을 너희 속에 두고 새 마음을 너희에게 주되 너희 육신에서 굳은 마음을 제거하고 부드러운 마음을 줄 것이며', r='에스겔 36:26'),
                key='mbg2-p', admin=False, share=True, meet=False)
    title = '마음밭 갈기 참가자 책자'
    search = "전인적 소그룹 '마음밭 갈기' 4주 모임의 온라인 참가자 책자입니다. 길가밭, 돌밭, 가시밭, 옥토를 한 주씩 탭으로 나눠 읽고, 세 걸음 질문에 답을 적고 마친 부분을 표시하면 진도가 보입니다. 답은 이 기기에만 저장되며 백업 코드로 옮길 수 있고, 남색과 주황색의 휴대폰용 읽기 화면입니다."
if V == 'l':
    g1 = [single('l1', 'l1'), single('l2', 'l2', '함께 붙들 정의'), single('l3', 'l3'), single('l4', 'l4')]
    g2 = []
    for i in range(4):
        sub, tabs = week_tabs(i)
        lsub, ltabs = page_tabs(f'l{5+i}', '인도자 안내')
        lt = [('인도자 안내', ''.join(f'<h3 class="h2">{esc(n)}</h3>' + h if n != '인도자 안내' else h for n, h in ltabs))]
        g2.append(unit(f'w{i+1}', KICKS[i] + ' · 회기별 안내', P[f'p{4+i}']['title'], lt + tabs, sub, mem=dict(l='이번 주 질문 · 예수님의 만남: ' + WEEKQ[i][1], x=WEEKQ[i][0]), n=i + 1))
    g3 = [single('l9', 'l9'), single('l10', 'l10')]
    groups = [('처음이라면', g1, 'intro'), ('4주 기경 모임 · 회기별 안내와 참가자 책자', g2, 'lesson'), ('네 주 다음에는', g3, 'intro')]
    META = dict(kicker='인도자용 · 4주 기경 모임', title='마음밭 갈기 인도자용', brand='마음밭 갈기 · 인도자', range='회기별 안내 · 참가자 책자 · 모임 진행',
                motto=dict(x='너희가 자기를 위하여 공의를 심고 인애를 거두라 너희 묵은 땅을 기경하라 지금이 곧 여호와를 찾을 때니', r='호세아 10:12'),
                key='mbg2-l', admin=True, share=False, meet=True, note='인도자용: 매 주 첫 탭이 인도자 안내이고, 그 뒤는 참가자 책자와 같은 내용입니다.',
                links=[l for l in [dict(u=PURL, t='참가자 책자 열기', s='참가자에게 보내는 링크와 같은 화면') if PURL else None, dict(u=CURL, t='12주 리더 과정 열기', s='기경자 노트와 과정 운영 안내') if CURL else None] if l])
    title = '마음밭 갈기 인도자용'
    search = "전인적 소그룹 '마음밭 갈기' 4주 모임을 이끄는 인도자를 위한 온라인 안내서입니다. 매 주 인도자 안내와 참가자 책자를 탭으로 나눠 읽고 메모하며, 회기 순서와 시간을 화면에 띄우는 진행 타이머와 짝 타이머가 있습니다. 남색과 주황색의 휴대폰용 읽기 화면입니다."
if V == 'c':
    g4 = [single('g1', 'g1'), single('g3', 'g3')]
    for k, pid in zip(range(5, 9), ['g4', 'g5', 'g6', 'g7']):
        g4.append(single(f'k{k}', pid))
        units[-1]['n'] = k
    g4.append(single('g8', 'g8'))
    names = ['길가밭', '돌밭', '가시밭', '옥토']
    for j, k in enumerate(range(9, 13)):
        a, b = f'g{9 + 2*j}', f'g{10 + 2*j}'
        _, ta = page_tabs(a, '길잡이')
        _, tb = page_tabs(b, '돌아보기')
        g4.append(unit(f'k{k}', P[a]['kick'], f'함께 갈기 · {names[j]}', [('길잡이', ''.join(h for _, h in ta)), ('돌아보기', ''.join(h for _, h in tb))], '참가자 책자 ' + str(j + 1) + '주 · 인도자 안내 ' + str(j + 1) + '주', n=k))
    g4.append(single('k13', 'g17'))
    units[-1]['n'] = 13
    pre, wk = split(P['g18']['html'], BIG)
    g5 = [unit('g18', '매일', '저녁 2분 밭 점검표 (5–12주)', [(n.split(' · ')[0], pre + f'<p class="big">{n}</p>' + h) for n, h in wk]), single('g19', 'g19')]
    g6 = [single(f'o{i}', f'o{i}') for i in [1, 3, 4, 5, 6, 7, 8, 9]]
    groups = [('기경자 노트 · 12주 과정', g4, 'lesson'), ('매일 점검과 부록', g5, 'intro'), ('담임목사용 · 과정 운영 안내', g6, 'intro')]
    META = dict(kicker='마음밭 갈기 · 12주 리더 과정', title='기경자 노트', brand='마음밭 갈기 · 12주', range='1–4주 내 밭 갈기 · 5–8주 기경자 되기 · 9–12주 함께 갈기',
                motto=dict(x='너희가 자기를 위하여 공의를 심고 인애를 거두라 너희 묵은 땅을 기경하라 지금이 곧 여호와를 찾을 때니', r='호세아 10:12'),
                key='mbg2-c', admin=True, share=False, meet=True, note='1–4주는 참가자 책자로 직접 참여합니다. 이 교재는 5주부터 시작합니다.',
                links=[l for l in [dict(u=PURL, t='참가자 책자 열기 (1–4주)', s='1–4주는 참가자로 이 책자를 씁니다') if PURL else None, dict(u=LURL, t='인도자용 열기 (9–12주)', s='함께 갈기 때 쓰는 회기별 안내') if LURL else None] if l])
    title = '마음밭 갈기 12주 리더 과정'
    search = "전인적 소그룹 '마음밭 갈기'를 이끌 리더(기경자)를 기르는 12주 과정의 온라인 교재입니다. 5–8주 기경자 되기, 9–12주 함께 갈기의 길잡이와 돌아보기, 저녁 점검표, 담임목사용 과정 운영 안내를 탭으로 나눠 읽고 메모합니다. 남색과 주황색의 휴대폰용 읽기 화면입니다."

OGD = {'p': '길가밭 · 돌밭 · 가시밭 · 옥토 — 네 번의 만남. 답은 내 휴대폰에만 저장됩니다.', 'l': '4주 기경 모임 회기별 안내와 모임 진행 타이머', 'c': '기경자 노트 · 12주 리더 과정'}
OUT = os.environ.get('OUT')
# group list for JS
G = [dict(name=n, kind=k, units=u) for n, u, k in groups]
U = []
body = []
for u in units:
    for i, h in enumerate(u['html']):
        body.append(f'<section class="tab" id="t-{u["id"]}-{i}" hidden>{h}</section>')
    U.append({k: u[k] for k in ('id', 'kick', 'title', 'sub', 'mem', 'n', 'tabs')})

tpl = open('/tmp/build/tpl2.html').read()
js = lambda o: json.dumps(o, ensure_ascii=False).replace('<', '\\u003c')
out = (tpl.replace('__TITLE__', esc(title)).replace('__SEARCH__', esc(search)).replace('__OGD__', esc(OGD.get(V, '')))
       .replace('__BRAND__', esc(META['brand'])).replace('__META__', js(META)).replace('__UNITS__', js(U)).replace('__GROUPS__', js(G))
       .replace('__BODY__', '\n'.join(body)))
assert not re.search(r'__[A-Z]+__', out)
name = '/mnt/project-files/maeumbat/' + {'p': 'participant', 'l': 'leader', 'c': 'course12'}[V] + '/index.html'
name = OUT or name
os.makedirs(os.path.dirname(name), exist_ok=True)
open(name, 'w').write(out)
print(name, len(out), len(units), sum(len(u['tabs']) for u in units))
for u in units:
    print(' ', u['id'], u['kick'], '|', u['title'], u['tabs'], file=sys.stderr)

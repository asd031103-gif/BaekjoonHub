"""프로그래머스 SQL 풀이 기록을 프로필용 ERD 카드(sql.svg)와 배지(badge.json·today.json)로 만들고 README 목록을 갱신한다.
백준허브(BaekjoonHub)가 올리는 `프로그래머스/<레벨>/<번호>. <제목>/*.sql` 구조를 읽는다 (레벨 폴더 이름은 1, lv1, level1 모두 인식).
푼 날짜는 그 .sql 파일이 처음 커밋된 날(한국 시간).
사용: python scripts/card.py
"""
import datetime as dt, glob, json, os, re, subprocess, random as _rnd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KST = dt.timezone(dt.timedelta(hours=9))
TODAY = dt.datetime.now(KST).date()

N1, N2, N3, N4 = '#ffb347', '#ff9a1f', '#ff7a00', '#e85d00'  # 형광 주황 (프로필 공통)
LV = {1: N1, 2: N2, 3: N3, 4: N4, 5: '#b84500'}
GRN = '#2fe37a'
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono','Apple SD Gothic Neo','Malgun Gothic','Noto Sans KR',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,'Apple SD Gothic Neo','Malgun Gothic','Noto Sans KR',sans-serif"

# ── 데이터 ──
def added(path):
    out = subprocess.run(['git', '-c', 'core.quotePath=false', 'log', '--diff-filter=A', '--format=%cI', '--', path],
                         cwd=ROOT, capture_output=True, text=True, encoding='utf-8').stdout.split()
    return dt.datetime.fromisoformat(out[-1]).astimezone(KST).date() if out else TODAY

solved = []  # (레벨, 번호, 제목, 상대경로, 날짜)
for f in glob.glob(os.path.join(ROOT, '**', '*.sql'), recursive=True):
    rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
    parts = rel.split('/')
    if len(parts) < 3: continue
    lvm = re.fullmatch(r'(?:lv|level)?\.?\s*(\d)', parts[-3], re.I)
    pm = re.match(r'(\d+)\.\s*(.+)', parts[-2])
    if not lvm or not pm: continue
    solved.append((int(lvm.group(1)), int(pm.group(1)), pm.group(2), rel, added(rel)))
solved.sort(key=lambda s: (s[4], s[0], s[1]))
total = len(solved)
by = {k: sum(1 for s in solved if s[0] == k) for k in range(1, 6)}
days = {s[4] for s in solved}
streak, cur = 0, TODAY
if cur not in days: cur -= dt.timedelta(days=1)
while cur in days: streak += 1; cur -= dt.timedelta(days=1)
today_n = sum(1 for s in solved if s[4] == TODAY)

for name, label, msg in (('badge.json', 'Programmers SQL', str(total)), ('today.json', 'Today', str(today_n))):
    json.dump({'schemaVersion': 1, 'label': label, 'message': msg, 'color': 'FF8C00'}, open(os.path.join(ROOT, name), 'w'))

# ── 그리기 ──
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def t(x, y, s, col, w=400, sz=12, an='start', f=MONO): return f'<text x="{x}" y="{y}" fill="{col}" style="font:{w} {sz}px {f}" text-anchor="{an}">{esc(s)}</text>'
def r(x, y, w, h, col, rx=0, ex=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{col}"{ex}/>'
def curve(x1, y1, x2, y2): mx = (x1 + x2) / 2; return f"M{x1} {y1}H{mx}V{y2}H{x2}"
def flowdot(path, dur): return f'<circle r="3" fill="{N3}"><animateMotion dur="{dur}s" repeatCount="indefinite" path="{path}"/></circle>'
def table(x, y, w, name, rows, accent, meta=''):
    h = 36 + len(rows) * 22
    keyed = any(row[0] for row in rows)
    s = r(x, y, w, h, '#fff', 10, ' stroke="#f2dcc2" stroke-width="1"') + r(x, y, w, 3, accent, 1.5)
    s += f'<path d="M{x} {y + 34}H{x + w}" stroke="#f6e8d8"/>'
    s += r(x + 14, y + 12, 10, 10, accent, 3) + t(x + 32, y + 22, name, '#6e6259', 600, 13, f=SANS)
    if meta: s += t(x + w - 14, y + 22, meta, '#c0b3a3', 400, 10.5, 'end')
    for k, (kind, a, b, lv) in enumerate(rows):
        cy = y + 34 + k * 22 + 12
        if kind: s += r(x + 14, cy - 7, 24, 14, '#fff0dc' if kind == 'PK' else '#f1f3f5', 4) + t(x + 26, cy + 3.5, kind, N4 if kind == 'PK' else '#6e7781', 700, 9, 'middle')
        s += t(x + (46 if keyed else 16), cy + 4, a, '#1f2328', 400, 12)
        if lv: s += ''.join(r(x + 62 + i * 9.5, cy - 3.5, 7, 7, LV[lv], 1.8) for i in range(min(by[lv], 14)))
        s += t(x + w - 14, cy + 4, b, '#a0a8b0', 400, 11, 'end')
    return s

body = t(28, 30, '-- schema: programmers_yubin', N3, 700, 14) + t(826, 30, f'{total} rows · {streak}d streak', '#8b949e', 400, 11, 'end')
body += table(40, 50, 220, 'solution', [('PK', 'id', 'int', 0), ('', 'title', 'varchar', 0), ('FK', 'level_id', 'int', 0), ('', 'query', 'text', 0), ('', 'solved_at', 'date', 0)], N3, '5 cols')
body += table(350, 50, 260, 'levels', [('', f'Lv.{k}', str(by[k]), k) for k in range(1, 6)], N4, f'{total} solved')
body += table(690, 50, 140, 'today', [('', 'solved', f'+{today_n}', 0), ('', 'streak', f'{streak}d', 0)], N1, 'live')
p1 = curve(260, 140, 350, 104); p2 = curve(610, 104, 690, 104)
body += f'<path d="{p1}" fill="none" stroke="{N2}" stroke-width="1.5"/><path d="{p2}" fill="none" stroke="{N1}" stroke-width="1.5" stroke-dasharray="3 4"/>'
body += flowdot(p1, 2.4) + flowdot(p2, 1.6)
body += f'<path d="M262 134l8 6l-8 6M272 134v12" stroke="{N2}" stroke-width="1.5" fill="none"/><path d="M342 98v12M346 98v12" stroke="{N2}" stroke-width="1.5"/>'
body += r(694, 138, 8, 8, GRN, 4) + t(708, 146, 'auto-synced', '#8b949e', 400, 11)

SNOW = ('#f2f8ff', '#dcecff', '#a9cdf0')
def snow_caps(x0, x1, y, seed):
    rr = _rnd.Random(seed); o = ''; x = x0 + rr.uniform(0, 6)
    while x < x1 - 6:
        if rr.random() < .35: x += rr.choice([14, 18, 24, 30]); continue
        w = rr.choice([6, 8, 9, 11, 13, 16, 20]); h = rr.choice([3.5, 4, 4.5, 5, 5.5]); w = min(w, x1 - x)
        o += f'<rect x="{x:.1f}" y="{y - h + 1:.1f}" width="{w:.1f}" height="{h}" rx="2" fill="{SNOW[rr.randint(0, 1)]}" stroke="{SNOW[2]}" stroke-width=".9"/>'
        x += w + rr.choice([0, 0, 1, 3, 6, 10, 16])
    return o
body += ''.join(snow_caps(X0 + 4, X0 + Wd - 4, 50, X0) for X0, Wd in ((40, 220), (350, 260), (690, 140)))

svg = '<svg xmlns="http://www.w3.org/2000/svg" width="854" height="206" viewBox="0 0 854 206">' + body + '</svg>'
open(os.path.join(ROOT, 'sql.svg'), 'w', encoding='utf-8').write(svg)

# ── README 목록 ──
lv_txt = ' · '.join(f'Lv.{k}: {by[k]}' for k in range(1, 6) if by[k])
rows = [f'**총 {total}문제**' + (f' · {lv_txt}' if lv_txt else ''), '']
if solved:
    rows += ['| # | 문제 | 난이도 | 푼 날짜 | 풀이 |', '|---|---|---|---|---|']
    for i, (lv, no, title, rel, d) in enumerate(solved, 1):
        rows.append(f'| {i} | [{title}](https://school.programmers.co.kr/learn/courses/30/lessons/{no}) | Lv.{lv} | {d} | [{os.path.basename(rel)}](<{rel}>) |')
else:
    rows.append('아직 푼 문제가 없습니다.')
rp = os.path.join(ROOT, 'README.md')
src = open(rp, encoding='utf-8').read()
src = re.sub(r'(<!-- SOLVED:START -->).*?(<!-- SOLVED:END -->)', lambda m: m.group(1) + '\n' + '\n'.join(rows) + '\n' + m.group(2), src, flags=re.S)
open(rp, 'w', encoding='utf-8', newline='\n').write(src)
print(total, by, f'streak={streak}', f'today={today_n}')

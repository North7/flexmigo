#!/usr/bin/env python3
"""每個動作 × 每組肌肉都要有交代，不能有空白。用法：python3 tools/check_muscles.py [walker]
起因（2027-01-01）：走路的內收肌從第一版就是空的，沒有人發現。空白現在會擋住部署（.github/workflows/cloudflare.yml）。
算「有交代」：實測或推算的大小（m）、很低（uv）、算不準並寫明原因（na）、只被拉長（so）。只有時機、沒有大小也沒有等級不算。"""
import json, os, re, sys

W = sys.argv[1] if len(sys.argv) > 1 else 'walker'
app = open(os.path.join(W, 'app.js'), encoding='utf-8').read()
walk = json.load(open(os.path.join(W, 'walk.json'), encoding='utf-8'))
groups = {g['key']: g['zh'] for g in walk['groups'] if g['key'] != 'head'}
ids = list(dict.fromkeys(re.findall(r"\{id:'(\w+)'[^{}]*?zh:'", app)))
bad = []
for m in ids:
    f = os.path.join(W, m + '.json')
    act = json.load(open(f, encoding='utf-8')).get('act', {}) if os.path.exists(f) else {}
    for g in walk['groups']:                       # 走路和深蹲的資料放在 walk.json
        if g.get(m):
            act.setdefault(g['key'], g[m])
    for k, zh in groups.items():
        d = act.get(k)
        if not d:
            bad.append((m, zh, '空白'))
        elif not (d.get('m') or d.get('uv') or d.get('so') or (d.get('na') and d.get('why'))):
            bad.append((m, zh, '只有時機，沒有大小'))
        elif d.get('calc') and not d.get('why'):
            bad.append((m, zh, '推算但沒寫依據'))
    if act and not any(d and d.get('tier') == '主力' for d in act.values()) and not any(d and d.get('st') for d in act.values()) and m not in ('walk', 'squat', 'mountain', 'savasana'):
        bad.append((m, '整個動作', '沒有主力，也沒有被拉長的肌肉'))
if len(ids) < 100:
    bad.append(('app.js', '', '只讀到 %d 個動作，清單格式可能改了' % len(ids)))
print('%d 個動作 × %d 組肌肉' % (len(ids), len(groups)))
if bad:
    from collections import Counter
    print('沒交代的 %d 格：' % len(bad), dict(Counter(b[2] for b in bad)))
    for b in bad[:60]:
        print('  ', *b)
    sys.exit(1)
print('每一格都有交代')

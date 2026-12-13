# Writes narration/lines.json (clip, start) from timing.json's narr list, keeping the texts.
import json
old = {n: txt for n, _, _, txt in json.load(open('narration/lines.json'))}
t = json.load(open('timing.json'))
L = [[n, s, 0, old[n]] for n, s in t['narr']]
open('narration/lines.json', 'w').write('[\n' + ',\n'.join(' ' + json.dumps(x, ensure_ascii=False) for x in L) + '\n]\n')
print(L)

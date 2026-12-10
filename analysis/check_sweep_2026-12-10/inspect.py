import sys, json, gzip
p, enc = sys.argv[1], sys.argv[2]
raw = open(p,'rb').read()
if enc == 'br':
    import brotli; raw = brotli.decompress(raw)
elif enc == 'gzip':
    raw = gzip.decompress(raw)
print('unpacked_bytes', len(raw))
j = json.loads(raw)
v = j.get('value', {})
print('top keys', list(j.keys()), 'value keys', list(v.keys()))
qi = v.get('queryInfo', {})
print('requestDT', (qi.get('note') or [{}]) if False else None)
def find(o, k):
    if isinstance(o, dict):
        for a,b in o.items():
            if a == k: yield b
            yield from find(b, k)
    elif isinstance(o, list):
        for x in o: yield from find(x, k)
print('requestDT', list(find(j,'requestDT'))[:2])
ts = v.get('timeSeries', [])
print('series', len(ts))
for s in ts:
    site = s['sourceInfo']['siteCode'][0]['value']
    var = s['variable']['variableCode'][0]['value']
    vals = s['values'][0]['value']
    want = sys.argv[3:] 
    if f'{site}:{var}' in want:
        for t in want:
            pass
        print(site, var, 'n', len(vals), 'last', vals[-1]['dateTime'], vals[-1]['value'], vals[-1].get('qualifiers'))
        for x in vals:
            if x['dateTime'].startswith(tuple(a.split('@')[1] for a in want if '@' in a)):
                print('  at', x['dateTime'], x['value'], x.get('qualifiers'))

import sys,hashlib
chunk,md5,n,target=sys.argv[1:5]
s=open(chunk,encoding='utf-8').read().rstrip('\n')
lines=[]; prev=None; pft=None
for i,ln in enumerate(s.split('\n')):
    f=ln.split('|')
    assert len(f)==5,ln
    t,dft,ms,gen,sig=f
    cur=[gen,sig]
    if prev is not None: cur=[p if x=='' else x for x,p in zip(cur,prev)]
    prev=cur; gen,sig=cur
    if dft=='null': ft='null'; pft=None
    elif dft.startswith('A'): ft=int(dft[1:]); pft=ft; ft=str(ft)
    else:
        pft=pft+3600000+int(dft); ft=str(pft)
    lines.append('{"t": "%s", "ft": %s, "ms": %s, "genLF": %s, "sigLF": %s}'%(t,ft,ms,gen,sig))
h=hashlib.md5('\n'.join(lines).encode()).hexdigest()
ok = h==md5 and len(lines)==int(n)
print('OK' if ok else 'MISMATCH', len(lines), h, md5)
if ok:
    open(target,'a',encoding='utf-8').write('\n'.join(lines)+'\n')

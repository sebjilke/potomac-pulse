import sys,hashlib
chunk,md5,n,target=sys.argv[1:5]
s=open(chunk,encoding='utf-8').read().rstrip('\n')
lines=[]; prev=None; plq=None; phs=None
for i,ln in enumerate(s.split('\n')):
    f=ln.split('|')
    assert len(f)==12,ln
    t,fin,lfq,porq,trvt,gf2lf,lqd,pqd,hd,out,rst,nh=f
    cur=[out,rst,nh]
    if prev is not None: cur=[p if x=='' else x for x,p in zip(cur,prev)]
    prev=cur; out,rst,nh=cur
    if lqd=='null': lfqT='null'; plq=None
    elif lqd.startswith('A'): plq=int(lqd[1:]); lfqT=str(plq)
    else: plq=plq+(3600000 if lqd=='' else int(lqd)); lfqT=str(plq)
    if pqd=='null': porqT='null'
    else: porqT=str(plq-(3300000 if pqd=='' else int(pqd)))
    if hd=='null': hs='null'; phs=None
    elif hd.startswith('A'): phs=int(hd[1:]); hs=str(phs)
    else: phs=phs+int(hd); hs=str(phs)
    vals=['"%s"'%t,fin,lfq,out,rst,lfqT,porq,trvt,gf2lf,porqT,hs,nh]
    keys=['t','fin','lfq','out','rst','lfqT','porq','trvt','gf2lf','porqT','histts','nohist']
    lines.append('{'+', '.join('"%s": %s'%(k,v) for k,v in zip(keys,vals))+'}')
h=hashlib.md5('\n'.join(lines).encode()).hexdigest()
ok = h==md5 and len(lines)==int(n)
print('OK' if ok else 'MISMATCH', len(lines), h, md5)
if ok:
    open(target,'a',encoding='utf-8').write('\n'.join(lines)+'\n')

import sys,hashlib
chunk,md5,n,target=sys.argv[1:5]
s=open(chunk,encoding='utf-8').read().rstrip('\n')
d,c=s.split('\n---\n',1) if '\n---\n' in s else ('',s[4:] if s.startswith('---\n') else s)
dic={}
for ln in d.split('\n'):
    if ln:
        k,v=ln.split('|',1); dic[k]=v
lines=[]; prev=None; plfT=None
keys=['t','u','fin','iss','lfT','lfq','out','pts','why','http','porT','porq']
for i,ln in enumerate(c.split('\n')):
    f=ln.split('|')
    assert len(f)==12,ln
    t,fin,lfq,porq,lfTd,porTd,u,iss,out,pts,why,http=f
    cur=[u,iss,out,pts,why,http]
    if prev is not None:
        cur=[p if x=='' else x for x,p in zip(cur,prev)]
    prev=cur
    u,iss,out,pts,why,http=cur
    pts_o=dic[pts] if pts.startswith('@P') else pts
    lfT=int(lfTd) if i==0 else plfT+(3600000 if lfTd=='' else int(lfTd))
    plfT=lfT
    porT='null' if porTd=='null' else str(lfT-(3300000 if porTd=='' else int(porTd)))
    vals=['"%s"'%t,u,fin,iss,str(lfT),lfq,out,pts_o,why,http,porT,porq]
    lines.append('{'+', '.join('"%s": %s'%(k,v) for k,v in zip(keys,vals))+'}')
h=hashlib.md5('\n'.join(lines).encode()).hexdigest()
ok = h==md5 and len(lines)==int(n)
print('OK' if ok else 'MISMATCH', len(lines), h, md5)
if ok:
    open(target,'a',encoding='utf-8').write('\n'.join(lines)+'\n')

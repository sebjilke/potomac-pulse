import sys,hashlib
chunk,md5,n,target=sys.argv[1:5]
s=open(chunk,encoding='utf-8').read().rstrip('\n')
lines=[]
for ln in s.split('\n'):
    f=ln.split('|')
    assert len(f)==8,ln
    i,ca,h,cat,tt,pc,per,ps=f
    d='{"source": "NWS", "horizon": %s, "createdAt": %s, "targetTime": %s, "predictedCFS": %s, "travelApplied": true, "persistenceCFS": %s, "predictedStage": %s}'%(h,cat,tt,pc,per,ps)
    lines.append('{"d": %s, "id": "%s", "created_at": "%s"}'%(d,i,ca))
h=hashlib.md5('\n'.join(lines).encode()).hexdigest()
ok = h==md5 and len(lines)==int(n)
print('OK' if ok else 'MISMATCH', len(lines), h, md5)
if ok:
    open(target,'a',encoding='utf-8').write('\n'.join(lines)+'\n')

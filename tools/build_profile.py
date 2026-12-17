"""Build gradient/elevation profile JSON from BVE map files (read-only input)."""
"""Usage: python tools/build_profile.py src/_data/profile.json <path-to>/Scenarios/JRE_Shinkansen/Map"""
import re, json, sys
M=(sys.argv[2] if len(sys.argv)>2 else 'Map').rstrip('/')+'/'
def events(path, varmap={}):
    cur=None; ev=[]
    for ln in open(path, encoding='utf-8', errors='replace'):
        s=ln.split('#')[0].split('//')[0].strip()
        for st in [x.strip() for x in s.split(';') if x.strip()]:
            m=re.match(r'^\$(\w+)\s*=\s*([-0-9.]+)$',st)
            if m: varmap[m.group(1)]=float(m.group(2)); continue
            if re.fullmatch(r'[-0-9.+\s$\w]+',st) and '(' not in st and not re.search(r'[A-Za-z]{2,}\.',st):
                expr=re.sub(r'\$(\w+)',lambda m:str(varmap[m.group(1)]),st)
                try: cur=float(eval(expr)); continue
                except Exception: pass
            sl=st.lower()
            m=re.match(r'gradient\.begin\(\s*([-0-9.]+)\s*\)',sl)
            if m: ev.append((cur,'G',float(m.group(1)))); continue
            if sl.startswith('gradient.begintransition'): ev.append((cur,'T',None)); continue
            if sl.startswith('gradient.end'): ev.append((cur,'G',0.0)); continue
            m=re.match(r'curve\.begin\(\s*([-0-9.]+)',sl)
            if m: ev.append((cur,'C',float(m.group(1)))); continue
            if sl.startswith('curve.end'): ev.append((cur,'C',0.0)); continue
    return ev
ot=[e for e in events(M+'Joetsu/Omiya_Takasaki.txt') if e[0] is not None and e[0]<109000]
tn=events(M+'Hokuriku/Takasaki_Nagano.txt')
nc=[e for e in events(M+'Hokuriku/NaganoCenter/6toK2/6toK2.txt',{}) if e[0] is not None]
# gradient state just before 109000 from Omiya_Takasaki
g0=0.0
for d,k,v in ot:
    if k=='G': g0=v
gev=[(d,k,v) for d,k,v in tn+nc if k in 'GT']
gev.sort(key=lambda e:e[0])
# Build piecewise-linear gradient function g(d): T at d1 starts linear ramp to next G value at d2
pts=[(109000.0,g0)]; g=g0; pend=None
for d,k,v in gev:
    if k=='T': pend=d
    else:
        if pend is not None and pend<d: pts.append((pend,g)); pts.append((d,v))
        else: pts.append((d,g)); pts.append((d,v))
        g=v; pend=None
END=237340.0
pts.append((END,g))
# integrate elevation, sample every 100 m
def grad_at(x):
    for (a,ga),(b,gb) in zip(pts,pts[1:]):
        if a<=x<=b: return ga if b==a else ga+(gb-ga)*(x-a)/(b-a)
    return pts[-1][1]
step=10.0; x=109000.0; z=0.0; samples=[]
while x<=END:
    if int(round(x))%100==0: samples.append([round(x),round(z,2),round(grad_at(x),2)])
    z+=grad_at(x+step/2)/1000*step; x+=step
# gradient segments (constant parts) for the band chart
segs=[]
for (a,ga),(b,gb) in zip(pts,pts[1:]):
    if b>a and ga==gb: segs.append([round(a),round(b),ga])
# merge adjacent equal
m=[]
for s in segs:
    if m and m[-1][2]==s[2] and abs(m[-1][1]-s[0])<1: m[-1][1]=s[1]
    else: m.append(s)
# curves (own track Takasaki_Nagano)
cev=sorted([(d,v) for d,k,v in tn if k=='C' and d is not None])
curves=[]; 
for (a,r),(b,_) in zip(cev,cev[1:]):
    if r!=0 and b>a: curves.append([round(a),round(b),r])
out={"source":"Map/Hokuriku/Takasaki_Nagano.txt, Map/Hokuriku/NaganoCenter/6toK2/6toK2.txt (Gradient), Map/Joetsu/Omiya_Takasaki.txt (initial gradient)",
     "origin":109800,"_origin_note":"高崎の停止位置付近の距離程。km表示 = (距離程-origin)/1000",
     "railAnchor":108.25,"_railAnchor_note":"高崎側の高低差0 mに対するレール面標高の推定値（国土地理院 DEM との照合による。実測標高での確認ではない）",
     "samples":samples,"segments":m,"curves":curves}
json.dump(out,open(sys.argv[1],'w'),separators=(',',':'))
zs=[s[1] for s in samples]
print('n',len(samples),'zmin',min(zs),'zmax',max(zs),'final',zs[-1])
print('max grad',max(s[2] for s in m),'min',min(s[2] for s in m))
for s in m:
    if abs(s[2])>=25: print('steep',s, 'len',s[1]-s[0])
def zat(d): return min(samples,key=lambda s:abs(s[0]-d))[1]
for n,d in [('Takasaki',109800),('Annaka',128150),('Karuizawa',151460),('Sakudaira',169060),('Ueda',193860),('Nagano',227200),('Depot',237340)]: print(n,zat(d))
print('curves',len(curves),'min radius',min(abs(c[2]) for c in curves))

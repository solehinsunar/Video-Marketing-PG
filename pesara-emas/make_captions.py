import json, sys
W=json.load(open(sys.argv[1])); END=float(sys.argv[2])
m=[]
for w in W:
    t=w['w']
    if m and (t.startswith('-') or t.startswith(',000')):
        m[-1]['w']+=t; m[-1]['e']=w['e']; continue
    m.append(dict(w))
fix={"Uang":"Wang","calangkan":"cadangkan","uang":"Wang","account":"akaun","goal":"Gold","public":"Public","membelbagaikan":"mempelbagaikan"}
for w in m:
    base=w['w'].strip(',.?'); tail=w['w'][len(base):]
    if base in fix: w['w']=fix[base]+tail
for i,w in enumerate(m):
    if w['w']=='Wang' and m[i+1]['w']=='emas': m[i+1]['w']='Emas'
    if w['w']=='misi': w['w']='Misi'; m[i+1]['w']='Bebas'; m[i+2]['w']='Hutang'
    if w['w']=='update': w['w']='letak'; m[i+1]['w']='link di bio'
    if w['w']=='Muhammad': w['w']='Mohd'; m[i+1]['w']='Zulkifli'; m[i+2]['w']='Shafie'
HL={'RM150,000.','emas','emas.','emas,','Emas','pesara','ilmu.','ilmu,','ilmu','panik.','jual.','naik','turun.','naik,','turun,','kekayaan','panjang.','trend.','Kenapa?','bulat-bulat.','Gold','Wang','Misi','Bebas','Hutang','kenapa','apa','milikilah','kecemasan.','kesihatan','harian,','Zulkifli','Shafie'}
groups=[];cur=[]
for i,w in enumerate(m):
    cur.append(w)
    gap=(m[i+1]['s']-w['e']) if i+1<len(m) else 9
    if len(cur)>=3 or w['w'][-1] in '.,?' or gap>0.3 or i==len(m)-1:
        groups.append(cur);cur=[]
G=[]
for gi,g in enumerate(groups):
    s=g[0]['s']; e=groups[gi+1][0]['s'] if gi+1<len(groups) else g[-1]['e']+0.4
    e=min(e,g[-1]['e']+0.6)
    G.append({"s":round(s,2),"e":round(e,2),"w":[{"t":x['w'].upper().strip(','),"s":round(x['s'],2),"hl":x['w'] in HL} for x in g]})
out=[]
for g in G:
    if out and out[-1]['w'][-1]['t'][-1] not in '.?' and (g['e']-g['s']<0.55 or len(g['w'])==1) and len(out[-1]['w'])<5:
        out[-1]['w']+=g['w']; out[-1]['e']=g['e']
    else: out.append(g)
out[-1]['e']=END
COLD=float(sys.argv[3]) if len(sys.argv)>3 else 0
out=[g for g in out if g['s']>=COLD-0.1]
open('captions-data.js','w').write("window.CAPTIONS="+json.dumps(out,ensure_ascii=False)+";\n")
print(' | '.join(' '.join(x['t'] for x in g['w']) for g in out[:4]),' ... ',' | '.join(' '.join(x['t'] for x in g['w']) for g in out[-16:]))

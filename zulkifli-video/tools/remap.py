import json,re
keep=json.load(open('keep.json')); d=json.load(open('transcript.json'))
fix={"Uang":"Wang","uang":"Wang","calangkan":"cadangkan","membelbagaikan":"mempelbagaikan","Muhammad":"Mohd","Zuhki":"Zulkifli","Frishab":"Shafie","Tuan":"Tn","goal":"Gold","public":"Public","account":"akaun"}
offs=[];c=0
for s,e in keep: offs.append(c); c+=e-s
def m(t):
    for (s,e),o in zip(keep,offs):
        if s-0.05<=t<=e+0.05: return round(o+min(max(t,s),e)-s,3)
    return None
out=[];i=0
for seg in d:
    for w in seg['words']:
        txt=w['w'].strip()
        if txt.startswith('-') and out: out[-1]['text']+=txt; out[-1]['end']=m(w['e']) or out[-1]['end']; continue
        core=re.sub(r'[^\w-]','',txt); 
        if core in fix: txt=txt.replace(core,fix[core])
        s=m(w['s']); e=m(w['e'])
        if s is None and e is None: continue
        if s is None: s=e-0.2
        if e is None or e<s: e=s+0.3
        out.append({"id":f"w{i}","text":txt,"start":s,"end":e}); i+=1
# clamp absurd long words (whisper stretching over pauses)
for k,w in enumerate(out):
    if w['end']-w['start']>0.9: w['end']=w['start']+0.6
json.dump(out,open('words_new.json','w'),ensure_ascii=False,indent=0)
print('total',round(c,2))
line=''
for w in out:
    line+=f"{w['text']}({w['start']}) "
    if w['text'][-1] in '.?': print(line); line=''
print(line)

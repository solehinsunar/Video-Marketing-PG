import json, subprocess, sys
SEG=[(102.15,105.80),(3.50,10.10),(10.45,16.25),(18.40,19.05),(19.75,24.90),(28.60,30.50),
(37.40,40.25),(40.68,46.40),(46.90,48.95),(49.80,58.75),(60.95,63.72),
(67.45,73.50),(73.90,77.00),(78.55,81.80),(85.60,95.10),(96.70,101.60),(108.60,115.10)]
f=[];v=[];a=[]
for i,(s,e) in enumerate(SEG):
    d=e-s
    f.append(f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d-0.03:.3f}:d=0.03[a{i}]")
cat="".join(f"[v{i}][a{i}]" for i in range(len(SEG)))
fc=";".join(f)+f";{cat}concat=n={len(SEG)}:v=1:a=1[v][a]"
subprocess.run(["ffmpeg","-v","error","-y","-i",sys.argv[1],"-filter_complex",fc,"-map","[v]","-map","[a]",
 "-c:v","libx264","-preset","fast","-crf","18","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","192k","-ar","48000",sys.argv[2]],check=True)
# remap words
tr=json.load(open(sys.argv[3])); out=[]; off=0
for s,e in SEG:
    for seg in tr:
        for w in seg['words']:
            mid=(w['s']+w['e'])/2
            if w['e']>s+0.08 and w['s']<e-0.05:
                out.append({"w":w['w'].strip(),"s":round(max(w['s'],s)-s+off,3),"e":round(min(w['e'],e)-s+off,3)})
    off+=e-s
# dedupe
seen=set(); fin=[]
for w in out:
    k=(w['w'],w['s'])
    if k not in seen: seen.add(k); fin.append(w)
json.dump(fin,open(sys.argv[4],"w"),ensure_ascii=False,indent=0)
print("total",round(off,2))

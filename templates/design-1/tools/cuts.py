import json
sil=[(1.88,3.61),(10.02,10.54),(13.77,14.18),(16.15,18.47),(18.99,19.83),(24.82,28.68),(30.41,33.69),(36.25,37.47),(40.15,40.77),(42.90,43.35),(46.33,47.02),(48.89,49.88),(54.74,55.17),(58.70,61.03),(63.64,67.57),(68.44,68.89),(73.41,73.99),(76.95,78.60),(81.75,85.70),(88.30,88.83),(93.25,93.72),(95.05,96.79),(101.53,102.18),(105.77,108.68),(115.04,117.3)]
# speech regions
sp=[]; t=3.61
for s,e in sil[1:]:
    sp.append([t,s]); t=e
# drop false start 33.69-36.25
sp=[r for r in sp if not (abs(r[0]-33.69)<0.01)]
PRE,POST=0.18,0.25
keep=[]
for a,b in sp:
    a2,b2=a-PRE,b+POST
    if keep and a2<=keep[-1][1]+0.4: keep[-1][1]=b2
    else: keep.append([a2,b2])
keep[0][0]=3.45
tot=0
for k in keep:
    k[0]=round(k[0],3);k[1]=round(k[1],3);tot+=k[1]-k[0]
json.dump(keep,open('keep.json','w'))
print(len(keep),'segments, total %.2fs'%tot)
for k in keep: print(k)

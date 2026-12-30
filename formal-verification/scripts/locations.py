"""Index entire manuscript blocks, including repeated claims and captions, against the registry."""
import csv
from pathlib import Path
base=Path(__file__).resolve().parents[1]
paper=base.parent/'release/first-return-v9/paper'
ranges={
'manuscript':[(23,25,'5 6'),(27,31,'53 57'),(32,33,'56'),(34,35,'5 6 7 14'),(36,37,'17 53'),(38,40,'54'),(41,42,'55 15'),(43,51,'1 2 3 4 5 6 7 8 10'),(52,54,'32 52'),(55,56,'8 12'),(57,64,'14 43'),(65,67,'14 27'),(68,70,'17 47 53'),(71,73,'53'),(74,75,'21 22 23 24 25 65'),(159,162,'17'),(163,172,'15 28 39'),(173,174,'15 49'),(175,180,'15 29'),(181,184,'16'),(185,999,'22 23 24 65')],
'resolution-abstract':[(1,999,'8 17 18 19 36 37 53')],
'sign-bound':[(1,17,'1'),(18,24,'1 31'),(25,27,'1 62'),(28,29,'8 53'),(30,46,'2 26 61')],
'symmetric-novel':[(1,33,'3 42'),(34,39,'1 3 61'),(40,999,'4 63')],
'crossing':[(1,13,'5 66'),(14,20,'5 39 66'),(21,30,'5'),(31,32,'40 41'),(33,35,'39'),(36,44,'6'),(45,54,'7'),(55,60,'7 39'),(61,999,'7 48')],
'empirical':[(1,5,'8 53'),(6,7,'57 48'),(8,10,'8 50'),(11,999,'8 51 64')],
'empirical-results':[(1,2,'8 34 38'),(3,4,'8 38'),(5,18,'8'),(19,22,'9 16'),(23,24,'9 33'),(25,34,'9'),(35,999,'9 14 34')],
'sensitivity':[(1,999,'18 19 20 51 64')],
'sensitivity-results':[(1,5,'18 19 36'),(6,7,'18 19 37 38'),(8,27,'18 19 37'),(28,999,'18 19 20')],
'population':[(1,6,'10 44 53'),(7,9,'10 35'),(10,11,'10 30'),(12,25,'10 58'),(26,27,'10 58'),(28,32,'5 12 48'),(33,46,'11 48 56'),(47,57,'12 60'),(58,59,'12 15'),(60,62,'12 59'),(63,999,'13')],
'numerics':[(1,5,'10 45'),(6,7,'30 44'),(8,13,'4 34 63'),(14,19,'10 11 12 45 48'),(20,22,'46'),(23,999,'47')],
'claim-table':[(1,999,' '.join(str(i) for i in range(1,21))+' 22 23 24 65')]}
if set(ranges)!={p.stem for p in paper.glob('*.tex')}:raise ValueError('source inventory changed')
seen=set()
with (base/'SOURCE_LOCATIONS.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['source','start','end','claims','verbatim_block'])
    for name,spans in ranges.items():
        lines=(paper/(name+'.tex')).read_text(encoding='utf8').splitlines()
        for a,b,ids in spans:
            excerpt='\n'.join(lines[a-1:b])
            if not excerpt.strip():raise ValueError((name,a,b))
            seen.update(map(int,ids.split()))
            writer.writerow([name+'.tex',a,min(len(lines),b),' '.join('C'+i.zfill(3) for i in ids.split()),excerpt])
        for j,line in enumerate(lines,1):
            if not line.strip() or (name=='manuscript' and (j<23 or 76<=j<=158)):continue
            if sum(a<=j<=b for a,b,_ in spans)!=1:raise ValueError((name,j))
if seen!=set(range(1,67)):raise ValueError(set(range(1,67))-seen)
print('Indexed',len(ranges),'TeX files and',len(seen),'claim groups. Excludes preamble and bibliography.')


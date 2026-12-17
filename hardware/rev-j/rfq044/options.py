"""Derive the optional J7 assembly files and cost scenarios from the full R044 snapshot."""
import csv
from pathlib import Path
base=Path(__file__).resolve().parent
def read(name):
    with (base/name).open() as f:
        return list(csv.reader(f))
def save(name,rows):
    with (base/name).open('w') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)

omit=set('C52 C86 C87 C88 C89 C90 R75 R76 R77 R78 R79 R80 J3 U46 U47 U50 Y2'.split())
head,*bom=read('JLC-BOM.csv')
reduced=[head]
kept=set()
for mpn,refs,fp,code in bom:
    subset=[r for r in refs.split(',') if r not in omit]
    if subset:
        reduced.append([mpn,','.join(subset),fp,code])
        kept.add(code)
head,*poses=read('JLC-CPL.csv')
assert omit <= {p[0] for p in poses}
cpl=[head]+[p for p in poses if p[0] not in omit]
assert sorted(r for x in reduced[1:] for r in x[1].split(','))==sorted(x[0] for x in cpl[1:])
assert len(cpl)==191
save('J7-BOM.csv',reduced)
save('J7-CPL.csv',cpl)
prices={x[0]:x for x in read('Batch-prices.csv')[1:]}
assert set(prices)=={x[3] for x in bom}
out=[['Assembly','Boards','JLC USD','JLC per board USD','TI amplifiers incl one spare USD','Mixed USD','Mixed per board USD','Max added costs to break even USD']]
for name,codes in [('Full',set(prices)),('J7 only',kept)]:
    for size,index in [(2,5),(5,8),(10,11)]:
        total=sum(float(prices[c][index]) for c in codes)
        ti=3.495*(size*3+1)
        mixed=total-float(prices['C36752877'][index])+ti
        out.append([name,size,*[round(x,4) for x in (total,total/size,ti,mixed,mixed/size,total-mixed)]])
save('Options.csv',out)

"""Create review-only R026 fabrication and placement files using KiCad CLI."""
import math, csv, hashlib, json, os, subprocess, tempfile, zipfile
from pathlib import Path
from collections import defaultdict

here = Path(__file__).resolve().parent
root = here.parent
board = root/'026'/'Rev-J-026.kicad_pcb'
cli = os.getenv('KICAD_CLI', 'kicad-cli')
layers = 'F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts'

def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))

def write(name, headers, data):
    with (here/name).open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(headers)
        writer.writerows(data)

def run(*args):
    subprocess.run([cli, *args], check=True)

def export(tmp):
    sch = board.with_suffix('.kicad_sch')
    run('sch','erc','--format','json','-o',tmp/'erc.json',sch)
    run('pcb','drc','--schematic-parity','--refill-zones','--format','json','-o',tmp/'drc.json',board)
    drc = json.loads((tmp/'drc.json').read_text())
    erc = json.loads((tmp/'erc.json').read_text())
    assert not any(sheet['violations'] for sheet in erc['sheets'])
    assert not (drc['violations'] or drc['unconnected_items'] or drc['schematic_parity'])
    out = tmp/'plots'
    out.mkdir()
    run('pcb','export','gerbers','--check-zones','--layers',layers,'--no-protel-ext','-o',str(out)+'/',board)
    run('pcb','export','drill','--excellon-separate-th','--excellon-oval-format','route','-o',str(out)+'/',board)
    run('pcb','export','pos','--units','mm','--format','csv','--exclude-dnp','-o',tmp/'pos.csv',board)
    assert len(list(out.glob('*.gbr'))) == 13 and len(list(out.glob('*.drl'))) == 2
    for plot in out.glob('*.gbr'):
        assert plot.read_text().strip().endswith('M02*'), plot
    return out

def spec(ref, value):
    if ref in ('R1','R110','R210'):
        return '1 mOhm 1% 2 W. Verify hot derating, gain drift, Kelvin pickup and termination'
    if ref=='L40':
        return 'WE-MAPI 4020 only. Check hot inductance and peak current including delay'
    if ref=='C44':
        return '50 V X7R 10% check effective C and ripple injection'
    if ref in ('R52','R53','R55'):
        return ('0.1%' if ref=='R53' else '1%')+' verify working voltage >=75 V, pulse and hot derating'
    if ref=='RT1':
        return 'Specify beta, tolerance and operating range'
    if ref.startswith('R'):
        precision = ref in 'R50 R51 R54 R64 R65 R69 R70 R84 R85 R86 R87 R120 R121 R122 R123 R124 R125 R126 R130 R131 R132 R133 R134 R137'.split()
        if value=='0R':
            return 'Jumper. Check current'
        if ref=='R10':
            return '1% check voltage and hot power at max bus'
        return '0.1% low TCR. Check ratio and drift' if precision else '1%'
    if ref.startswith('C'):
        if '100V' in value:
            return '100 V ceramic. Require bias curve, ripple and height'
        if value in ('22p','1n C0G'):
            return 'C0G. Verify capacitance tolerance and loading'
        return 'X5R or X7R. Verify voltage margin and effective capacitance'
    if ref.startswith('L'):
        return 'Verify Isat, Irms, DCR and height'
    if ref.startswith('Y'):
        return 'Confirm pinout, frequency tolerance, voltage or load and ESR'
    if ref.startswith('D'):
        return 'Check polarity, ratings and exact package'
    if ref=='J3':
        return '0.60 mm shield stakes. Check wetting and retention'
    if ref in ('U5','U103','U203'):
        return 'DGK 20 V/V only. U5 requires new R64/R65/R137 ladder'
    if ref=='U45':
        return '16 Mbit single image. Verify EP, rotation and programmer'
    return 'Verify full suffix, pin 1, lands and stock'

def build(tmp):
    plots = export(tmp)
    parts = {r['Reference']:r for r in rows(root/'Parts.csv') if r['Variant']=='026'}
    place = {r['Reference']:r for r in rows(root/'026'/'Placement.csv')}
    pos = rows(tmp/'pos.csv')
    fitted = {k for k,p in parts.items() if p['Assembly']=='Proposed'}
    assert len(pos)==len(fitted)==214 and {p['Ref'] for p in pos}==fitted
    assert set(place)-set(parts)=={'TP'+str(i) for i in range(1,15)}
    assert {r for r,p in parts.items() if p['Assembly']=='DNP'}=={'JP1'}
    sources = {}
    for row in rows(here/'candidates.csv'):
        for r in row['References'].split():
            assert r in fitted and r not in sources, r
            sources[r] = (row['MPN'],row['Catalog'])
    assert sources.keys()==fitted and all(m and c.startswith('C') and c[1:].isdigit() for m,c in sources.values())
    inventory={}
    excluded=[]
    for row in rows(here/'Availability.csv'):
        refs=row['References'].split()
        assert [int(row[k]) for k in ('Per board','5 boards','10 boards')]==[len(refs)*n for n in (1,5,10)]
        if row['Catalog']=='C44231310':
            assert set(refs)=={'U101','U201','U301'} and row['Status']=='GaN excluded'
            excluded.append(row)
        else:
            base=max(10*len(refs),int(row['Assembly minimum']))
            need=base+int(row['Fixed loss'])+math.ceil(base*float(row['Loss fraction']))+1
            stock=int(row['JLC reported stock'])
            assert row['Status']=='InStock' and row['Retrieved UTC'] and stock>=need, refs
            assert int(row['Screen quantity'])==need and int(row['Surplus'])==stock-need
        for ref in refs:
            assert ref not in inventory
            inventory[ref]=(row['MPN'],row['Catalog'])
    assert inventory==sources and len(excluded)==1 and excluded==list(rows(here/'Supply-review.csv'))
    assert sources['J3']==('USB4105-GF-A-060','C3025063')
    assert sources['U5']==sources['U103']==sources['U203']==('INA241A2IDGKR','C36752877')
    for ref,value,code in [('R64','2k37','C281776'),('R137','2k37','C281776'),('R65','1k5','C281775')]:
        assert (parts[ref]['Value'],sources[ref][1])==(value,code)
    for ref,value,code in [('R132','54k9','C852841'),('R133','54k9','C852841'),('R134','1k','C852624')]:
        assert (parts[ref]['Value'],sources[ref][1])==(value,code)
    assert sources['L40'][0]=='74438356220'
    assert [parts[k]['Value'] for k in ('L40','R52','R55')]==['22uH','75k','43k']
    groups = defaultdict(list)
    cpl = []
    for p in pos:
        r = p['Ref']
        part, xy = parts[r], place[r]
        assert p['Val']==part['Value'] and p['Package']==part['Footprint'].split(':')[1], r
        assert p['Side']=={'B':'bottom','F':'top'}[xy['Face']]
        assert abs(float(p['PosX'])-100-float(xy['X mm']))<.00001, r
        assert abs(float(p['PosY'])+100+float(xy['Y mm']))<.00001, r
        assert abs((float(p['Rot'])-float(xy['Rotation deg (top view)'])+180)%360-180)<.0001,r
        mpn,code = sources.get(r,('',''))
        groups[p['Val'],p['Package'],mpn,code,spec(r,p['Val'])].append(r)
        cpl.append([r,p['PosX']+'mm',p['PosY']+'mm',p['Side'].title(),round(float(p['Rot'])%360,6)])
    bom = [[m or v,','.join(sorted(rs)),foot,c,len(rs),v,s] for (v,foot,m,c,s),rs in sorted(groups.items())]
    write('Quote-BOM.csv',['Comment','Designator','Footprint','LCSC Part #','Quantity','CAD value','Review'],bom)
    write('Quote-CPL.csv',['Designator','Mid X','Mid Y','Layer','Rotation'],sorted(cpl))
    assert {r for row in bom for r in row[1].split(',')} == fitted
    assert sum(row[4] for row in bom)==len(fitted)==len(cpl)
    imports=defaultdict(list)
    for mpn,refs,foot,code,*_ in bom:
        imports[mpn,foot,code].extend(refs.split(','))
    assert len({code for _,_,code in imports})==len(imports)
    write('JLC-BOM.csv',['Comment','Designator','Footprint','LCSC Part #'],
          [[mpn,','.join(sorted(refs)),foot,code] for (mpn,foot,code),refs in sorted(imports.items())])
    write('Match.csv',['MPN','Designator','Footprint','Quantity','CAD value','Review'],
          [r[:3]+r[4:] for r in bom if not r[3]])
    with zipfile.ZipFile(here/'Gerbers-only.zip','w',zipfile.ZIP_DEFLATED) as artwork:
        for f in sorted(plots.iterdir()):
            artwork.write(f,f.name)
    write('Excluded.csv',['Ref','Reason'],[[r,parts[r]['Assembly'] if r in parts else 'Probe pad'] for r in sorted(place.keys()-fitted)])
    print('BOM lines, placements, top, coded lines, coded placements:',len(bom),len(cpl),sum(r[3]=='Top' for r in cpl),sum(bool(r[3]) for r in bom),sum(r[4] for r in bom if r[3]))
    with zipfile.ZipFile(here/'R026-QUOTE-ONLY.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(plots.iterdir()):
            z.write(f,'Gerbers/'+f.name)
        for name in ['README.md','Availability.csv','Supply-review.csv','Sourcing.md','Gerbers-only.zip','JLC-BOM.csv','Match.csv','Quote-BOM.csv','Quote-CPL.csv','Excluded.csv','candidates.csv']:
            z.write(here/name,name)
        for file in ['Pilot.md','Rail-budget.csv','Test-points.csv','Buck.md','Buck-screen.csv']:
            z.write(root/file,file)
        z.writestr('PCB-SHA256.txt',hashlib.sha256(board.read_bytes()).hexdigest()+'  '+board.name+'\n')

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as folder:
        build(Path(folder))

"""Create review-only R044 fabrication and placement files using KiCad CLI."""
import math, csv, re, json, os, subprocess, tempfile, zipfile
from pathlib import Path
import runpy

here = Path(__file__).resolve().parent
root = here.parent
board = root/'044'/'Rev-J-044.kicad_pcb'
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

import cmath
def build(tmp):
    plots=export(tmp)
    drill=next(plots.glob('*-PTH.drl')).read_text()
    assert min(map(float,re.findall(r'T\d+C([\d.]+)',drill)))==.30
    assert board.read_text().count('(thickness 0.035)')>=6
    parts={r['Reference']:r for r in rows(root/'Parts.csv') if r['Variant']=='044' and r['Assembly']=='Proposed'}
    sources={ref:r['LCSC Part #'] for r in rows(here/'JLC-BOM.csv') for ref in r['Designator'].split(',')}
    assert len(parts)==214 and parts.keys()==sources.keys()
    assert all(sources['U'+n+'01']=='C22453052' for n in '123')
    assert all(sources['U'+n+'02']=='C548572' for n in '123')
    offsets={r['Code']:int(r['CCW']) for r in rows(here/'Offsets.csv')}
    cpl=[]
    review=[]
    for p in rows(tmp/'pos.csv'):
        ref=p['Ref']
        code=sources[ref]
        assert parts[ref]['Value']==p['Val'] and parts[ref]['Footprint'].split(':')[1]==p['Package']
        bottom=p['Side']=='bottom'
        a=float(p['Rot'])%360
        local=offsets.get(code,0)
        rot=round(((180-a if bottom else a)+local)%360,6)
        xy=complex(float(p['PosX']),float(p['PosY']))
        # Centre the two through-hole connector housings using F.Fab extents.
        xy+=dict(J4=2-2.45j,J1=4).get(ref,0)*cmath.exp(1j*math.radians(a))
        cpl.append([ref,f'{xy.real:.6f}mm',f'{xy.imag:.6f}mm',p['Side'].title(),rot])
        review.append([ref,code,p['Side'],a,local,rot,'check pin 1' if ref[0] in 'UDYJ' else 'check axis'])
    assert len(cpl)==214 and {r[0] for r in cpl}==set(parts)
    write('JLC-CPL.csv',['Designator','Mid X','Mid Y','Layer','Rotation'],sorted(cpl))
    write('Angles.csv',['Ref','Code','Side','CAD','Offset','CPL','Review'],sorted(review))
    with zipfile.ZipFile(here/'Gerbers-only.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(plots.iterdir()):
            z.write(f,f.name)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as folder:
        build(Path(folder))
        runpy.run_path(str(here/'options.py'))

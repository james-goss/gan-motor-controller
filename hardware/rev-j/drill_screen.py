"""KiCad Python. Screen through via drills against surface mount copper lands."""
import csv
from pathlib import Path

import pcbnew as pcb

root = Path(__file__).resolve().parent
with (root/'Drill-screen.csv').open('w', newline='') as stream:
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(['Variant','Pad','Drill mm','X mm','Y mm','Drill edge gap mm'])
    for v in ('026','044'):
        b = pcb.LoadBoard(str(root/v/f'Rev-J-{v}.kicad_pcb'))
        vias = [(t.GetPosition(),t.GetDrillValue()) for t in b.GetTracks()
                if isinstance(t,pcb.PCB_VIA)]
        for fp in sorted(b.GetFootprints(),key=lambda f:f.GetReference()):
            ref = fp.GetReference()
            for pad in fp.Pads():
                if pad.GetAttribute()!=pcb.PAD_ATTRIB_SMD:
                    continue
                land = pcb.SHAPE_POLY_SET()
                pad.TransformShapeToPolygon(land,fp.GetLayer(),0,1000,pcb.ERROR_OUTSIDE)
                gap,i = min((land.Distance(pos)-dia/2,i)
                            for i,(pos,dia) in enumerate(vias))
                monitored = (ref in ('R110', 'R210')
                             or (ref == 'C2' and pad.GetNumber() == '1')
                             or (v == '044' and ref == 'U301' and pad.GetNumber() == '5'))
                if monitored:
                    assert gap >= 200000, (v,ref,gap)
                elif gap > 0:
                    continue
                pos,dia = vias[i]
                writer.writerow([v,ref+'.'+pad.GetNumber(),dia/1e6,
                                 pos.x/1e6,pos.y/1e6,round(gap/1e6,4)])

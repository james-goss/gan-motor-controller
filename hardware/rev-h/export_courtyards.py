"""Run with KiCad 10 Python to refresh the geometric snapshots for verify.py."""
from pathlib import Path
import pcbnew as pcb, json
def xy(z):return [round(i/1e6-100,6) for i in [z.x,z.y]]
for var in ('026','044'):
    folder=Path(__file__).resolve().parent/var
    board=pcb.LoadBoard(str(folder/f'Rev-H-{var}.kicad_pcb'))
    parts={}
    for f in board.GetFootprints():
        poly=f.GetCourtyard(pcb.B_CrtYd if f.IsFlipped() else pcb.F_CrtYd)
        paths=[]
        for i in range(poly.OutlineCount()):
            ln=poly.COutline(i)
            paths.append([xy(ln.CPoint(j)) for j in range(ln.PointCount())])
        parts[f.GetReference()]=dict(loc=xy(f.GetPosition()),pts=paths,back=f.IsFlipped(),rot=f.GetOrientationDegrees()%360,models=len(f.Models()),pads=[(q.GetNumber(),xy(q.GetPosition()),q.GetSize().x/1e6,q.GetSize().y/1e6) for q in f.Pads() if q.GetDrillSize().x])
    (folder/'courtyards.json').write_text(json.dumps(parts))

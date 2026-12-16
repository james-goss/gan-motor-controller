"""KiCad Python. Sample actual six-layer pads, tracks, windows and planes."""
import json
from pathlib import Path
import pcbnew as pcb
from export_phase import polygons, extract

def review(v):
    b = pcb.LoadBoard(str(Path(__file__).resolve().parent / v / f'Rev-H-{v}.kicad_pcb'))
    ls = [pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.In3_Cu, pcb.In4_Cu, pcb.B_Cu]
    def shape(q, layer):
        s = pcb.SHAPE_POLY_SET()
        q.TransformShapeToPolygon(s, layer, 0, 1500, pcb.ERROR_OUTSIDE)
        return polygons(s)
    items = []
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            for i,l in enumerate(ls):
                if pad.IsOnLayer(l):
                    items.append((fp.GetReference()+'.'+pad.GetNumber(),i,pad.GetNetname(),shape(pad,l)))
    for t in b.GetTracks():
        if isinstance(t,pcb.PCB_VIA):
            items.append(('via',-1,t.GetNetname(),shape(t,ls[0])))
        else:
            items.append(('track',ls.index(t.GetLayer()),t.GetNetname(),shape(t,t.GetLayer())))
    for z in b.Zones():
        if z.GetZoneName().startswith('SW_WINDOW'):
            items.append(('window',1,'',polygons(z.Outline())))
        elif not z.GetIsRuleArea():
            items.append(('zone',ls.index(z.GetLayer()),z.GetNetname(),polygons(z.GetFilledPolysList(z.GetLayer()))))
    return [extract(v),items]

if __name__=='__main__':
    print(json.dumps({v:review(v) for v in ('026','044')}))

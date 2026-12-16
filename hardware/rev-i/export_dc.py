"""Export DC sheet paths from KiCad 10, including tracks, pads and plated holes."""
import json
from pathlib import Path
from export_phase import pcb, polygons

def extract(v):
    board = pcb.LoadBoard(str(Path(__file__).parent / v / f'Rev-I-{v}.kicad_pcb'))
    layers = [pcb.F_Cu,pcb.In1_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.In4_Cu,pcb.B_Cu]
    def sheets():
        return [[] for _ in layers]
    paths = {}
    for key, src, dest in [('VIN','J1','R1'),('BUS','R1','bridges'),('GND','J1','bridges')]:
        copper, start, end, vias = sheets(), sheets(), sheets(), []
        def matches(q):
            return q.GetNetname().split('/')[-1] == key
        def add(obj, target):
            for j, layer in enumerate(layers):
                if obj.IsOnLayer(layer):
                    shape = pcb.SHAPE_POLY_SET()
                    obj.TransformShapeToPolygon(shape,layer,0,2000,0)
                    target[j].extend(polygons(shape))
        for z in board.Zones():
            if matches(z) and not z.GetIsRuleArea():
                for j, layer in enumerate(layers):
                    if z.IsOnLayer(layer):
                        copper[j].extend(polygons(z.GetFilledPolysList(layer)))
        for f in board.GetFootprints():
            ref = f.GetReference()
            for p in f.Pads():
                if matches(p):
                    if ref==src:
                        add(p,start)
                    elif ref==dest or dest=='bridges' and ref in ['U101','U201','U301']:
                        add(p,end)
                    else:
                        add(p,copper)
        for t in board.GetTracks():
            if matches(t):
                if isinstance(t,pcb.PCB_VIA):
                    vias.append([*[x/1e6-100 for x in t.GetPosition()],t.GetDrillValue()/1e6,
                                  t.GetWidth(pcb.F_Cu)/1e6])
                else:
                    add(t,copper)
        paths[key] = dict(net=key,copper=copper,contacts=[start,end],vias=vias)
    return paths

if __name__ == '__main__':
    print(json.dumps({v:extract(v) for v in ['026','044']}))

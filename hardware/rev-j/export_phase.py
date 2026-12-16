"""KiCad 10 Python. Export filled power zones, contacts and drills to stdout."""
from pathlib import Path
import json
import pcbnew as pcb

def ring(chain):
    return [[x / 1e6 - 100 for x in chain.CPoint(j)] for j in range(chain.PointCount())]

def polygons(shape):
    return [[ring(shape.COutline(i))] + [ring(shape.CHole(i, j))
            for j in range(shape.HoleCount(i))] for i in range(shape.OutlineCount())]

def extract(v):
    b = pcb.LoadBoard(str(Path(__file__).resolve().parent / v / f'Rev-J-{v}.kicad_pcb'))
    fp = {f.GetReference(): f for f in b.GetFootprints()}
    layers = [pcb.F_Cu, pcb.In2_Cu, pcb.In3_Cu, pcb.B_Cu]
    def connection(src, dst):
        pads = [[q for q in fp[ref].Pads() if q.GetNumber() == str(pin)]
                for ref, pin in [src, dst]]
        net = pads[0][0].GetNetname()
        assert all(q.GetNetname() == net for group in pads for q in group)
        copper = [[], [], [], []]
        for z in b.Zones():
            if z.GetIsRuleArea() or z.GetNetname() != net:
                continue
            layer = z.GetLayer()
            copper[layers.index(layer)].extend(polygons(z.GetFilledPolysList(layer)))
        contacts = []
        for group in pads:
            terminal = [[], [], [], []]
            for q in group:
                for j, layer in enumerate(layers):
                    if q.IsOnLayer(layer):
                        shape = pcb.SHAPE_POLY_SET()
                        q.TransformShapeToPolygon(shape, layer, 0, 1000)
                        terminal[j].extend(polygons(shape))
            contacts.append(terminal)
        vias = []
        for t in b.GetTracks():
            if t.GetNetname() != net:
                continue
            # The high-impedance amplifier branches take no motor current.
            # Exclude their 0.15 mm traces and PH_U and PH_W crossovers from the sheet mesh.
            if not isinstance(t, pcb.PCB_VIA):
                assert t.GetWidth() == 150000 and net.startswith("/Current sensing/")
                continue
            if t.GetDrillValue() == 200000:
                assert net.startswith("/Current sensing/")
                continue
            assert t.GetDrillValue() == 300000
            vias.append([*[x / 1e6 - 100 for x in t.GetPosition()],
                         t.GetDrillValue() / 1e6, t.GetWidth(pcb.F_Cu) / 1e6])
        return dict(net=net, copper=copper, contacts=contacts, vias=vias)
    results = {}
    for i, ph in enumerate('UVW', 1):
        bridge, shunt, lug = (f'U{i}01', 5), ('R110' if i == 1 else 'R210'), (f'J{i}01', 1)
        results[ph] = ([connection(bridge, (shunt, 1)), connection((shunt, 2), lug)]
                       if i != 2 else [connection(bridge, lug)])
    return results

if __name__ == "__main__":
    print(json.dumps({v: extract(v) for v in ['026','044']}))

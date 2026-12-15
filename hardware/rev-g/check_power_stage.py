"""KiCad 10 Python. Check filled copper after refilling both Rev G boards."""
from pathlib import Path
import pcbnew as pcb

root = Path(__file__).resolve().parent
for variant in ("026", "044"):
    board = pcb.LoadBoard(str(root / variant / f"Rev-G-{variant}.kicad_pcb"))
    board.BuildConnectivity()
    network = board.GetConnectivity()
    parts = {fp.GetReference(): fp for fp in board.GetFootprints()}

    def node(ref, pin):
        return parts[ref].FindPadByNumber(str(pin))

    def connected(ref, pin):
        pad = node(ref, pin)
        return {q.m_Uuid.AsString() for q in network.GetConnectedItems(pad)
                if isinstance(q, pcb.PAD)} | {pad.m_Uuid.AsString()}

    def verify(ref, pin, expected):
        actual = connected(ref, pin)
        for target, number in expected:
            pads = [q for q in parts[target].Pads() if q.GetNumber() == str(number)]
            assert pads and all(q.m_Uuid.AsString() in actual for q in pads), (
                variant, ref, pin, target, number)

    # Check the complete CAN pair at the connector, termination and transceiver.
    # U54 supervises V33. U55 monitors the gate supply and bus. Both
    # open drains drive MR. U56 adds the independent reverse threshold.
    verify("U6", 6, [("U54", 1), ("U56", 1), ("U10", "A8")])
    verify("U54", 3, [("U55", 1), ("U55", 6), ("R135", 2)])
    verify("U54", 5, [("U54", 6), ("R135", 1), ("U55", 5), ("U56", 5), ("L42", 2)])
    verify("U55", 3, [("R130", 2), ("R131", 1)])
    verify("U55", 4, [("R133", 2), ("R134", 1)])
    verify("R132", 1, [("R1", 2)])
    verify("R132", 2, [("R133", 1)])
    verify("R130", 1, [("TP2", 1)])
    verify("U56", 3, [("U5", 5)])
    verify("U56", 4, [("R136", 2), ("R137", 1)])
    for signal, pins, chip, esd in (("DP", ("A6", "B6"), 28, (1, 6)),
                                     ("DM", ("A7", "B7"), 27, (3, 4))):
        verify("U46", chip, [("J3", pin) for pin in pins]+[("U47", pin) for pin in esd])
        net = node("U46", chip).GetNetname()
        assert net.endswith("/"+signal)
        assert all(t.GetLayer() == pcb.F_Cu and not isinstance(t, pcb.PCB_VIA)
                   for t in board.GetTracks() if t.GetNetname() == net)
    # All six open drains can clear the latch even with no configured FPGA.
    for amp, comp, avg in (("U103", "U51", "R125"), ("U203", "U52", "R126")):
        verify(amp, 5, [(comp, 2), (comp, 5), (avg, 1)])
        assert parts[amp].GetValue() == "INA241A2"
    verify("R125", 2, [("R126", 2), ("U53", 2), ("U53", 5)])
    for i, inputs in enumerate([[("U51",3),("U52",3)], [("U53",3)],
                                [("U53",6)], [("U51",6),("U52",6)]]):
        verify(f"R{120+i}", 2, [(f"R{121+i}", 1)] + inputs)
    verify("U4", 3, [("R64",2), ("R65",1)])
    verify("U6", 5, [("U7",1)])
    assert parts["U5"].GetValue() == "INA241A3"
    for pin, transceiver in [(1, 7), (2, 6)]:
        verify("J4", pin, [("JP1", pin), ("U48", transceiver)])
    verify("J1", 2, [("J4", 3), ("U48", 2), ("U48", 9)])

    # The two sides of each shunt must stay distinct. Check DC branches including DNP lands.
    for ref in ("R1", "R110", "R210"):
        assert node(ref, 1).GetNetname() != node(ref, 2).GetNetname()
        assert connected(ref, 1).isdisjoint(connected(ref, 2))
    for ref, pin in (("R1", 1), ("R1", 2)):
        net = node(ref, pin).GetNetname()
        verify(ref, pin, [(r, q.GetNumber()) for r, fp in parts.items()
                          for q in fp.Pads() if q.GetNetname() == net])
    verify("J1", 2, [(ref, 2) for ref in ("D1", "C1", "C2", "C3", "C4", "C40")])
    verify("R1", 1, [("J1", 1), ("D1", 1), ("U5", 8)])
    verify("R1", 2, [("U5", 1), ("TP1", 1)])
    verify("U6", 6, [("U4", 1), ("R127", 2)] + [(f"U{i}", pin) for i in (51,52,53) for pin in (1,7)])
    verify("U5", 5, [("U49", 5), ("U4", 4), ("TP10", 1)])
    assert not any(t.GetLayer() in (pcb.In1_Cu, pcb.In4_Cu) for t in board.GetTracks() if not isinstance(t, pcb.PCB_VIA))
    switching = set()
    for i in (1, 2, 3):
        gate, terminal, shunt = f"U{i}01", f"J{i}01", f"R{i}10"
        verify("R1", 2, [(gate, 7)])
        pgnd = (6, 17, 18) if variant == "026" else (6, 17)
        verify("J1", 2, [(gate, j) for j in pgnd])
        for j in (4, 5, 6, 9, 10):
            verify("R1", 2, [(f"C{i}{j:02}", 1)])
            verify("J1", 2, [(f"C{i}{j:02}", 2)])
        verify(gate, 15, [(f"C{i}01", 2), (f"C{i}02", 2)])
        verify(gate, 11, [(f"C{i}03", 2)])
        assert node(gate, 11).GetNetname() != node(gate, 5).GetNetname()
        assert node(gate, 15).GetNetname() != node(gate, 6).GetNetname()
        if i != 2:
            shunt = "R110" if i == 1 else "R210"
            verify(shunt, 1, [(gate, 5)])
            verify(shunt, 2, [(terminal, 1)])
        else:
            verify(terminal, 1, [(gate, 5)])
        switching.update([node(gate, 5).GetNetname(), node(terminal, 1).GetNetname(),
                          node(gate, 11).GetNetname()])
    assert len(switching) == 8

    # Verify both sense taps on the physical board as well as the schematic.
    sense_nets = set()
    for phase, adc_pin, shunt, amp in (("U", 1, "R110", "U103"), ("W", 8, "R210", "U203")):
        assert node("U20", adc_pin).GetNetname().endswith("/ADC_" + phase)
        for pad, pin, prefix in ((1, 8, "/SW_"), (2, 1, "/PH_")):
            net = node(shunt, pad).GetNetname()
            verify(shunt, pad, [(amp, pin)])
            sense_nets.add(net)
            assert net.endswith(prefix + phase) and node(amp, pin).GetNetname() == net

    # Verify the two eight-via output patterns are mirror images across the shaft.
    def output_pattern(ref):
        net = node(ref, 2).GetNetname()
        points = []
        for via in board.GetTracks():
            if not isinstance(via, pcb.PCB_VIA) or via.GetNetname() != net:
                continue
            if via.GetDrillValue() == 200000:
                assert ref == "R110"  # PH_U sense crossover
                continue
            assert via.GetDrillValue() == 300000
            x, y = [c/1e6 - 100 for c in via.GetPosition()]
            points.append(complex(x, y))
        return points

    u = output_pattern("R110")
    w = output_pattern("R210")
    assert len(u) == len(w) == 8 and all(min(abs(x+y.conjugate()) for y in w) < .001 for x in u)
    # Require the additional copper while keeping power and ground clear of it.
    expected = {node(f"U{i}01", 5).GetNetname() for i in (1, 2, 3)}
    expected.update(node(r, 2).GetNetname() for r in ("R110", "R210"))
    for layer in (pcb.In2_Cu, pcb.In3_Cu, pcb.B_Cu):
        actual = {z.GetNetname() for z in board.Zones() if not z.GetIsRuleArea()
                  and z.GetLayer() == layer and z.GetNetname() in switching
                  and z.GetFilledPolysList(layer).Area() > 0}
        assert actual == expected, (variant, layer, actual)
    # Compare projected switching lands and polygons to all unrelated inner fills.
    internal = (pcb.In1_Cu, pcb.In2_Cu, pcb.In3_Cu, pcb.In4_Cu)
    planes = [z for z in board.Zones() if not z.GetIsRuleArea()
              and z.GetLayer() in internal and z.GetNetname() not in switching]
    assert {z.GetLayer() for z in planes} == set(internal)

    def clear_of_planes(shape, name):
        for plane in planes:
            overlap = pcb.SHAPE_POLY_SET()
            overlap.BooleanIntersection(shape, plane.GetFilledPolysList(plane.GetLayer()))
            assert overlap.Area() == 0, (variant, name, plane.GetZoneName(), overlap.Area() / 1e12)

    # Narrow sense branches extend beyond the high-current windows.
    # Report their plane overlap separately and retain the power geometry checks.
    sense_area = {}
    for track in board.GetTracks():
        if not isinstance(track, pcb.PCB_VIA) and track.GetNetname() in switching:
            shape = pcb.SHAPE_POLY_SET()
            track.TransformShapeToPolygon(shape, track.GetLayer(), 0, 1000, pcb.ERROR_OUTSIDE)
            if track.GetNetname() in sense_nets and track.GetWidth() == 150000:
                for plane in planes:
                    overlap = pcb.SHAPE_POLY_SET()
                    overlap.BooleanIntersection(shape, plane.GetFilledPolysList(plane.GetLayer()))
                    key = plane.GetZoneName()
                    sense_area[key] = sense_area.get(key, 0) + overlap.Area() / 1e12
            else:
                clear_of_planes(shape, track.GetNetname())
    print(variant, "sense track projected overlap by plane (mm², segment sum)",
          {k: round(a, 3) for k, a in sense_area.items() if a})
    for zone in board.Zones():
        if not zone.GetIsRuleArea() and zone.GetNetname() in switching:
            clear_of_planes(zone.GetFilledPolysList(zone.GetLayer()), zone.GetZoneName())
    for ref, fp in parts.items():
        if ref not in ("U101", "U201", "U301", "R110", "R210", "J101", "J201", "J301",
                       "C103", "C203", "C303"):
            continue
        for pad in fp.Pads():
            if pad.GetNetname() in switching:
                shape = pcb.SHAPE_POLY_SET()
                pad.TransformShapeToPolygon(shape, fp.GetLayer(), 0, 1000)
                clear_of_planes(shape, (ref, pad.GetNumber()))
    print(variant, "CAN, DC link, phase connectivity, local returns and inner plane windows passed")

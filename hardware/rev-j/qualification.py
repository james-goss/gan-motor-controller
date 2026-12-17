"""Pre-test estimates only. No hardware data or supplier guarantees are implied."""
import csv
from pathlib import Path
from itertools import product

root = Path(__file__).parent
def rows(name):
    with (root/name).open() as f:
        return list(csv.DictReader(f))

def surge(pack, local_uF, lead_uH, delay_us, amps, step_ns=50):
    # Abrupt motor current injection for 1 ms. Reverse-blocked supply.
    # Board and remote brake capacitances separated by a lossy cable.
    # Ideal hysteretic brake switch with an assumed turn-on delay.
    dt = step_ns*1e-9
    bus = remote = peak = pack
    i = joules = elapsed = max_i = 0.
    brake = False
    for _ in range(round(.001/dt)):
        if remote <= pack+.75:
            brake = False
        if remote >= pack+2.50:
            elapsed += dt
            if elapsed >= delay_us*1e-6:
                brake = True
        else:
            elapsed = 0.
        dump = remote/1.8 if brake else 0.
        joules += remote*dump*dt
        max_i = max(max_i, dump)
        i += dt*(bus-remote-.02*i)/(lead_uH*1e-6)
        bus += dt*(amps-i)/(local_uF*1e-6)
        remote += dt*(i-dump)/800e-6
        peak = max(bus,peak)
    return peak,max_i,joules

with (root/'Regen-screen.csv').open('w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow('pack_V local_uF lead_uH delay_us regen_A peak_bus_V peak_brake_A brake_J_1ms refinement_delta_V'.split())
    for args in product([30,36,42],[20,40],[.2,1,5,15],[2,20,100],[10,15]):
        peak,current,heat=surge(*args)
        fine=surge(*args,step_ns=25)[0]
        out.writerow([*args,round(peak,3),round(current,3),round(heat,5),round(abs(peak-fine),4)])

dc={r['variant']:float(r['watts_at_15A']) for r in rows('DC-loss.csv') if r['mesh_mm']=='0.075'}
with (root/'Thermal-budget.csv').open('w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow('variant bus_V dc_A phase_Arms drive_W input_path_W unmodelled_allowance_W budget_W max_K_per_W_for_30K'.split())
    for r in rows('Thermal.csv'):
        if (r['assumed_K_W'],r['assumed_tau_s'],r['step_s'])!=('3','5','inf'):
            continue
        if float(r['A_phase_RMS'])!=15:
            continue
        v=r['variant']
        for other in [0,2,4]:
            total=float(r['subtotal_W'])+dc[v]+other
            out.writerow([v,r['bus_V'],15,15,r['subtotal_W'],dc[v],other,round(total,4),round(30/total,3)])

"""Validate the Rev I to J net delta, routing reports and nominal divider math."""
import csv
import json
from pathlib import Path

root = Path(__file__).resolve().parent
old = root.parent / "rev-i"

def rows(file):
    with file.open() as stream:
        return list(csv.DictReader(stream))

def pins(folder, variant):
    return {(r['Reference'], r['Pin']): r['KiCad net'] for r in rows(folder/'Pins.csv')
            if r['Variant'] == variant}

# v1 firmware has no assigned top-level port conventions. Names here are proposals.
mapping = [('B','D8','R6',14), ('A','D7','R7',13), ('CLK','C6','R8',12),
           ('CS','D11','R9',11), ('DI','C7','R10',10)]
for v in ('026','044'):
    a,b = pins(old,v),pins(root,v)
    changes = [('V_H','M4','R12')] if v=='026' else [('V_L','M3','R11'),('W_L','M2','R13')]
    expected_delta={(ref,str(pin)) for ref,n in dict(C42=2,C43=2,C44=2,C45=2,R52=2,R53=2,R54=2,R55=2,U40=9,C50=2,L40=1,D5=2).items() for pin in range(1,n+1)} if v=='026' else set()
    assert {k for k in a.keys() | b.keys() if a.get(k)!=b.get(k)} == expected_delta | {
        ('U10',ball) for _,src,dst in changes for ball in (src,dst)}
    for signal,src,dst in changes:
        assert a['U10',src]==b['U10',dst]=='/PWM.'+signal
        assert b['U10',src].startswith('unconnected-') and a['U10',dst].startswith('unconnected-')
    constraints=(root/v/'pwm.xdc').read_text().splitlines()
    assert len(constraints)==7
    for phase,gate in zip('UVW',('U102','U202','U302')):
        for side,pin in [('H','1'),('L','5')]:
            signal=phase+'_'+side
            ball,=[k for (ref,k),net in b.items() if ref=='U10' and net=='/PWM.'+signal]
            assert b[gate,pin]=='/PWM.'+signal
            assert any('PACKAGE_PIN '+ball+' ' in line and 'pwm_'+signal.lower()+']' in line for line in constraints)
    assert [b['U10',k] for k in ('M6','N5','M5')]==['GND','GND','V33']
    for pin,ball in [('1','L11'),('2','H15'),('5','H14'),('6','F5')]:
        assert b['U45',pin]==b['U10',ball]
    assert all(b['U45',pin]=='V33' for pin in ('3','7','8'))
    assert b['U45','4']==b['U45','9']=='GND'
    def population(folder):
        groups=rows(folder/v/'Assembly-groups.csv')
        refs=set()
        for g in groups:
            keys=g['References'].split()
            assert len(keys)==int(g['Qty'])==int(g['Front'])+int(g['Back'])
            assert refs.isdisjoint(keys)
            refs.update(keys)
        return refs
    if v=='026':
        assert population(root)==(population(old)-{'D5'}) | set('C42 C43 C44 C45 R52 R53 R54 R55'.split())
        for net,terminals in {
            'BUS':'C40.1 C42.1 R52.1 R53.1 U40.2',
            'GATE5':'C41.1 C44.1 L40.2 R50.1',
            'GND':'C40.2 C41.2 C42.2 C43.2 R51.2 R54.2 U40.1 U40.9',
            'Net-(C44-Pad2)':'C44.2 C45.1 R55.2',
            'Net-(U40-BST)':'C50.1 U40.7',
            'Net-(U40-FB)':'C45.2 R50.2 R51.1 U40.5',
            'Net-(U40-RON)':'R52.2 U40.4',
            'Net-(U40-SW)':'C50.2 L40.1 R55.1 U40.8',
            'Net-(U40-UVLO)':'R53.2 R54.1 U40.3',
            'Net-(U40-VCC)':'C43.1 U40.6'
        }.items():
            assert all(b[tuple(t.split('.'))]==net for t in terminals.split()),net
    else:
        assert population(root)==population(old)
    assert len(population(root))==(214 if v=="026" else 207)
    for signal, released, ball, pin in mapping:
        name='/ADC.'+signal
        assert b['U10',released].startswith('unconnected-')
        assert b['U10',ball]==b['U20',str(pin)]==name
    for ball in ('J14','M12','P9'):
        assert b['U10',ball]=='V33'
    for ref,nets in {'U51':['V33','IU',None,'HI','LO','IU','IW','HI','LO',None,'IW','GND']+['OC_OK']*4+['GND'],
                     'U53':['V33','AVG',None,'VHI','VLO','AVG','I_BUS','LIMIT','REV_LIMIT',None,'I_BUS','GND']+['OC_OK']*4+['GND'],
                     'U55':['OC_OK','GND','GATE_DIV','BUS_DIV','V33','OC_OK'],
                     'R65':['LIMIT','REV_LIMIT'],
                     'R66':['ARM','GND'],'R67':['RUN','GND'],'R68':['ENABLE','GND'],
                     'U6':['ARM','V33','TRIPPED','GND','ARMED','OC_OK','V33','V33'],
                     'U7':['ARMED','RUN','GND','ENABLE','V33']}.items():
        for i,expected in enumerate(nets,1):
            net=b[ref,str(i)]
            assert (net.split('/')[-1]==expected if expected else net.startswith('unconnected-')), (ref,i)
    drc=json.loads((root/v/'DRC.json').read_text())
    erc=json.loads((root/v/'ERC.json').read_text())
    assert not any(drc[k] for k in ('violations','unconnected_items','schematic_parity'))
    assert not any(sheet['violations'] for sheet in erc['sheets'])
    traces={r['Net']:r for r in rows(root/'Route-lengths.csv') if r['Variant']==v}
    for n in ['/ADC.'+m[0] for m in mapping]+['/USB and JTAG/DP','/USB and JTAG/DM']:
        assert traces[n]['Vias']=='0' and traces[n]['Track sum mm']==traces[n]['L1 mm']
    assert float(traces['/ADC.CLK']['L1 mm']) < 4
    assert all(float(r[k])==0 for r in traces.values() for k in ('L2 mm','L5 mm'))
    parts={r['Reference']:r['Value'] for r in rows(root/'Parts.csv') if r['Variant']==v}
    bank = {k for k,x in parts.items() if x=='10u 100V'}
    assert len(bank)==10
    assert all(row['Assembly']=='Proposed' for row in rows(root/'Parts.csv')
               if row['Variant']==v and row['Reference'] in bank)
    assert parts['U45']=='W25Q16JVUXIQ'
    assert parts['U40']==('LM5017SD/NOPB' if v=='026' else 'LMR16006X') and parts['D1']=='SMBJ43A'
    assert all('100V' in parts[k] for (k,i),net in b.items()
               if k.startswith('C') and net=='BUS')
    assert ('D5' not in parts) if v=='026' else parts['D5']=='100V Schottky 1A'
    def r(i):
        return float(parts['R'+str(i)].replace('k','.'))
    assert parts['U51']==parts['U53']=='TLV9024' and parts['U55']=='TPS3700'
    assert (r(10),r(69),r(70),r(132),r(133),r(134))==((82,240,10,54.9,54.9,1) if v=="026" else (82,240,10,549,549,10))
    assert r(125)==r(126)
    print(v,'net delta, ADC, rails, fault chain, routing and KiCad reports passed')
    print('Nominal GATE5 (before ripple offset), V33, CORE (V)',*(round(ref*(1+r(i)/r(i+1)),4)
          for i,ref in [(50,1.225 if v=="026" else .765),(84,.8),(86,.8)]))
    print('Gate rising / bus upper (V)',round(.4*(1+r(130)/r(131)),3),
          round(.4*(1+(r(132)+r(133))/r(134)),3))
    assert r(64)==r(137)==(2.37 if v=="026" else 2.49) and r(65)==(1.5 if v=='026' else 7.5)
    assert parts['U5']==('INA241A2' if v=='026' else 'INA241A3')
    assert parts['R1']=='1m 2512 DC link'
    sensitivity=.020 if v=='026' else .050
    limit=3.3*r(65)/(r(64)+r(65)+r(137))/(2*sensitivity)
    assert round(limit,2)==19.83
    assert abs(1.65+15*sensitivity-(1.95 if v=='026' else 2.40)) < .0001
    print('Nominal bus limits (A) ±',round(limit,3))
    ladder=[r(i) for i in range(120,125)]
    print('Phase comparator references (V)',*(round(3*sum(ladder[i:])/sum(ladder),3)
          for i in range(1,5)))

# Keep the separate 0.20 mm screen strict, including the identities of residual gaps.
import re
for v in ('026','044'):
    gaps=[r for r in rows(root/'Clearance.csv') if r['Variant']==v]
    expected={(ref,pair) for ref in ('U5','U103','U203') for pair in ((1,2),(7,8))}
    for gap in gaps:
        pads=[re.fullmatch(r'Pad (\d+) \[.*\] of (U\d+) on B.Cu',gap[k]) for k in ('Item A','Item B')]
        assert all(pads) and pads[0][2]==pads[1][2] and float(gap['Gap mm'])>=.15, gap
        expected.remove((pads[0][2],tuple(sorted(int(p[1]) for p in pads))))
    assert not expected,expected
    returns=rows(root/'Return-screen.csv')
    usb=[r for r in returns if r['variant']==v and r['net'] in ['/USB and JTAG/DM','/USB and JTAG/DP']]
    assert len(usb)==2 and all(float(r['off_plane_mm2'])==0 for r in usb)
    print(v,'USB outer returns and six known package gaps checked')

"""Validate the Rev H to I net delta, routing reports and nominal divider math."""
import csv
import json
from pathlib import Path

root = Path(__file__).resolve().parent
old = root.parent / "rev-h"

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
    removed = set("U4 C132 C96 R136 U54 C130 U52 R135 U56 C78".split())
    assert {k for k,i in a}-{k for k,i in b}==removed
    def population(folder):
        groups=rows(folder/v/'Assembly-groups.csv')
        refs=set()
        for g in groups:
            keys=g['References'].split()
            assert len(keys)==int(g['Qty'])==int(g['Front'])+int(g['Back'])
            assert refs.isdisjoint(keys)
            refs.update(keys)
        return refs
    assert population(root)==population(old)-removed
    assert len(population(root))==207
    for k,n in a.items():
        if k[0] in removed|{'U51','U53','U55','R65'}:continue
        assert b[k]==(n.split('/')[-1] if n in ('/Current sensing/VHI','/Current sensing/VLO','/Current sensing/AVG') else n), k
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
    assert parts['U40']=='LMR16006X' and parts['D1']=='SMBJ43A'
    assert all('100V' in parts[k] for (k,i),net in b.items()
               if k.startswith('C') and net=='BUS')
    assert parts['D5']=='100V Schottky 1A'
    def r(i):
        return float(parts['R'+str(i)].replace('k','.'))
    assert parts['U51']==parts['U53']=='TLV9024' and parts['U55']=='TPS3700'
    assert (r(10),r(69),r(70),r(132),r(133),r(134))==(82,240,10,549,549,10)
    assert r(125)==r(126)
    print(v,'net delta, ADC, rails, fault chain, routing and KiCad reports passed')
    print('Nominal GATE5, V33, CORE (V)',*(round(ref*(1+r(i)/r(i+1)),4)
          for i,ref in [(50,.765),(84,.8),(86,.8)]))
    print('Gate rising / bus upper (V)',round(.4*(1+r(130)/r(131)),3),
          round(.4*(1+(r(132)+r(133))/r(134)),3))
    assert r(64)==r(137)==2.49 and r(65)==7.5
    print('Nominal bus limits (A) ±',round(3.3*r(65)/(r(64)+r(65)+r(137))/.1,3))
    ladder=[r(i) for i in range(120,125)]
    print('Phase comparator references (V)',*(round(3*sum(ladder[i:])/sum(ladder),3)
          for i in range(1,5)))

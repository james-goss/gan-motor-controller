"""Screen existing fills with a tighter comparison rule in a disposable copy."""
import csv
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parent
nets = ['BUS','/Power input/VIN','/Current sensing/PH_*','/Current sensing/SW_*',
        'Net-(J201-PHASE)','Net-(U40-SW)','Net-(U40-BST)','Net-(D5-K)','Net-(U40-CB)','Net-(U*01-HB)',
        '/Phase * half-bridge/HS_*']
condition = ' || '.join(f"A.NetName == '{name}'" for name in nets)
rule = f'''
(rule "10S bus and switch nodes"
 (condition "{condition}")
 (constraint clearance (min 0.20mm)))
'''
with (root/'Clearance.csv').open('w',newline='') as out:
    w = csv.writer(out,lineterminator='\n')
    w.writerow(['Variant','Gap mm','Item A','Item B','X mm','Y mm'])
    for v in ('026','044'):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)/v
            shutil.copytree(root/v,folder)
            with next(folder.glob('*.kicad_dru')).open('a') as rules:
                rules.write(rule)
            report = folder/'screen.json'
            subprocess.run([os.environ.get('K','kicad-cli'),'pcb','drc','--format',
                            'json','-o',report,next(folder.glob('*.kicad_pcb'))],check=True)
            records = []
            for issue in json.loads(report.read_text())['violations']:
                desc = issue['description']
                assert issue['type']=='clearance' and '10S bus' in desc, desc
                a,b = issue['items']
                records.append([v,desc.split('actual ')[1].split()[0],a['description'],
                                b['description'],a['pos']['x'],a['pos']['y']])
            w.writerows(sorted(records))

from pathlib import Path
p=Path('work/v5/pcb.py')
s=p.read_text(encoding='utf-8-sig')
if 'Sensor-lead' not in s:
 s=s.replace("if k=='StickPlus2':ele.append(model('$'+'{KIPRJMOD}/Models/StickC-Plus2',26,8,.805))","""if k=='StickPlus2':
    ele.append(model('$'+'{KIPRJMOD}/Models/StickC-Plus2',26,8,.805))
    ele.append(model('$'+'{KIPRJMOD}/Models/Controller-lead',-65,-42,-6.995))""")
 s=s.replace("if k=='Module':ele.append(model('$'+'{KIPRJMOD}/Models/Rd-03D_V2',-21,10,.405))","""if k=='Module':
    ele.append(model('$'+'{KIPRJMOD}/Models/Rd-03D_V2',-21,10,.405))
    ele.append(model('$'+'{KIPRJMOD}/Models/Sensor-lead',-45,-42,-6.995))""")
 assert 'Sensor-lead' in s and 'Controller-lead' in s
 p.write_text(s,encoding='utf8')

import json,struct
for file in ['miami','maya']:
 b=open(file+'.glb','rb').read()
 print(b[:20])
 g=json.loads(b[20:20+int.from_bytes(b[12:16],'little')])
 print(g['asset'],g.get('extensionsRequired'))
 print('scenes',g['scenes'],'textures',[(i.get('name'),g['bufferViews'][i['bufferView']]['byteLength']) for i in g['images']][:40])
 print('meshes',[(m.get('name',i),sum(g['accessors'][p['attributes']['POSITION']]['count'] for p in m['primitives'])) for i,m in enumerate(g['meshes'])])
 print('mats',[m.get('name') for m in g['materials']])
 print('anims',[(a['name'],g['accessors'][a['samplers'][0]['input']]['max']) for a in g['animations']])
 print([(i,n.get('name'),n.get('mesh','')) for i,n in enumerate(g['nodes'])][:135])

import importlib.util,sys,subprocess,json,threading,http.server,contextlib,io
from pathlib import Path
sys.dont_write_bytecode=True
d=Path('outputs/Thermite-V5')
sp=importlib.util.spec_from_file_location('bench',d/'Firmware/bench.py')
b=importlib.util.module_from_spec(sp)
sp.loader.exec_module(b)
records=subprocess.check_output(['work/v5/build/decoder.exe','--json']).splitlines()
index=0
class Endpoint(http.server.BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  global index
  assert self.path=='/state'
  body=records[index%len(records)]
  index+=1
  self.send_response(200)
  self.send_header('Content-Type','application/json')
  self.send_header('Content-Length',str(len(body)))
  self.end_headers()
  self.wfile.write(body)
serv=http.server.HTTPServer(('127.0.0.1',0),Endpoint)
threading.Thread(target=serv.serve_forever,daemon=True).start()
try:
 b.HOST='127.0.0.1:'+str(serv.server_port)
 buf=io.StringIO()
 with contextlib.redirect_stdout(buf):
  assert b.run(4)
 assert index>=len(records)
 assert 'targets' not in buf.getvalue() and '-782' not in buf.getvalue() and '1713' not in buf.getvalue()
 r=f'PASS  Loopback HTTP to synthetic native decoder output. {index} responses including all {len(records)} fixtures. Summary omitted coordinates.'
 print(r)
 with (d/'Checks/Bench.txt').open('a',encoding='utf8') as f:f.write(r+'\n')
finally:
 serv.shutdown()
 serv.server_close()

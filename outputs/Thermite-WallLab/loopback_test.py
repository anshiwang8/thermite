"""Exercise the real polling client on a local fake instrument. No physical radio used."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import itertools
import json
import time
import numpy as np
import walllab
from scene import Capture

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def do_GET(self):
        j=next(self.server.sequence)
        if self.path=="/state":
            r=dict(ok=True,frame=j*100,age=10,targets=[[1,0,1600,0]] if 25<=j<=65 else [])
        elif self.path=="/csi":
            iq=[20+((k*j)%7) for k in range(100)]
            r=dict(ok=True,age=12,ch=1,mode=1,seq=j+1,iq=iq,rssi=-45)
        else:
            self.send_error(404)
            return
        blob=json.dumps(r).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(blob)))
        self.end_headers()
        self.wfile.write(blob)


def main():
    orig=walllab.ADDRESS
    with TemporaryDirectory() as tmp,HTTPServer(("127.0.0.1",0),Handler) as srv:
        srv.sequence=itertools.count()
        walllab.ADDRESS="127.0.0.1:"+str(srv.server_port)
        thread=Thread(target=srv.serve_forever,daemon=True)
        thread.start()
        try:
            dest=Path(tmp)
            radar=walllab.radar(walllab.poll("state",10,0),10,dest/"radar.json",500,3500)
            assert radar["status"]=="TRACK" and .25<radar["fraction"]<.65
            print("PASS synthetic track with zero radial speed",radar)
            csi=walllab.csi(walllab.poll("csi",10,0),10,dest/"pilot.npz")
            profile=Capture.read(dest/"pilot.npz")
            assert profile.x.shape==(csi["samples"],50) and np.isfinite(profile.x).all()
            print("PASS simulated channel samples",profile.x.shape)
            try:
                next(walllab.poll("missing",10,0))
            except RuntimeError as exc:
                assert "Missing" in str(exc)
                print("PASS unsupported endpoint rejected")
            else:
                raise AssertionError("Expected a missing endpoint error")
        finally:
            walllab.ADDRESS=orig
            srv.shutdown()
            thread.join()

if __name__=="__main__":
    main()

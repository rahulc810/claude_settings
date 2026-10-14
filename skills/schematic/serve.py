import http.server, socketserver, os, sys, urllib.parse
D = os.path.dirname(os.path.abspath(__file__)); PORT = int(sys.argv[1])
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*a,**k): super().__init__(*a, directory=D, **k)
    def do_POST(self):
        q = urllib.parse.urlparse(self.path)
        name = urllib.parse.parse_qs(q.query).get("name",["out.txt"])[0]
        name = os.path.basename(name)
        body = self.rfile.read(int(self.headers.get("Content-Length",0)))
        open(os.path.join(D,name),"wb").write(body)
        self.send_response(200); self.send_header("Content-Length","2"); self.end_headers(); self.wfile.write(b"ok")
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address = True
socketserver.TCPServer(("127.0.0.1",PORT), H).serve_forever()

# serves <dir> and stores what the page posts. recv.py <port> <dir> <store dir>
import sys,functools,os;from http.server import ThreadingHTTPServer as S,SimpleHTTPRequestHandler as H
st=os.path.abspath(sys.argv[3])
class Q(S):request_queue_size=128;daemon_threads=True
class N(H):
    def end_headers(s):s.send_header('Cache-Control','no-store');super().end_headers()
    def log_message(s,*a):pass
    def do_POST(s):
        b=s.rfile.read(int(s.headers['Content-Length']));open(os.path.join(st,os.path.basename(s.path)),'wb').write(b);s.send_response(200);s.end_headers();s.wfile.write(b'ok')
Q(('127.0.0.1',int(sys.argv[1])),functools.partial(N,directory=sys.argv[2])).serve_forever()

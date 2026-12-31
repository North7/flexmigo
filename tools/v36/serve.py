import sys,functools;from http.server import ThreadingHTTPServer as S,SimpleHTTPRequestHandler as H
class Q(S):request_queue_size=128;daemon_threads=True
class N(H):
    def end_headers(s):s.send_header('Cache-Control','no-store');super().end_headers()
    def log_message(s,*a):pass
Q(('127.0.0.1',int(sys.argv[1])),functools.partial(N,directory=sys.argv[2])).serve_forever()

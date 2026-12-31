import http.server,functools,sys
class S(http.server.ThreadingHTTPServer):request_queue_size=256;daemon_threads=True
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(s):s.send_header('Cache-Control','no-store');super().end_headers()
    def log_message(s,*a):pass
S(('127.0.0.1',8793),functools.partial(H,directory=sys.argv[1])).serve_forever()

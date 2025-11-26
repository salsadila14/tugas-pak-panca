# microdot.py - Microdot web framework for MicroPython
# Simplified version compatible with ESP32

import sys
import ure as re
import json

class Response:
    default_content_type = 'text/plain'

    def __init__(self, body='', status=200, headers=None):
        self.body = body
        self.status = status
        self.headers = headers or {}

    def write(self, conn):
        try:
            conn.write('HTTP/1.0 %s OK\r\n' % self.status)
            if 'Content-Type' not in self.headers:
                conn.write('Content-Type: %s\r\n' % self.default_content_type)
            for k, v in self.headers.items():
                conn.write('%s: %s\r\n' % (k, v))
            conn.write('\r\n')
            if isinstance(self.body, str):
                conn.write(self.body)
            else:
                conn.write(json.dumps(self.body))
        except:
            pass

def send_file(filename, content_type=None):
    try:
        with open(filename) as f:
            data = f.read()
        return Response(data, 200, {'Content-Type': content_type or 'text/html'})
    except:
        return Response("File not found", 404)

class Microdot:
    def __init__(self):
        self.routes = []

    def route(self, url, methods=['GET']):
        def decorator(f):
            self.routes.append((url, methods, f))
            return f
        return decorator

    def match(self, path):
        for route, methods, handler in self.routes:
            if route == path:
                return handler
        return None

    def run(self, host='0.0.0.0', port=80, debug=False):
        import socket

        addr = socket.getaddrinfo(host, port)[0][-1]
        s = socket.socket()
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(addr)
        s.listen(2)

        print('* Running on http://%s:%s' % (host, port))

        while True:
            conn, addr = s.accept()
            try:
                request = conn.recv(1024).decode()
                path = request.split(' ')[1]

                handler = self.match(path)
                if handler:
                    response = handler({})
                else:
                    response = Response("404 Not Found", 404)

                if isinstance(response, Response):
                    response.write(conn)
                else:
                    Response(str(response)).write(conn)

            except Exception as e:
                print("Error:", e)
            finally:
                conn.close()

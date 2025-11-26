# microdot_asyncio.py - Minimal async Microdot for MicroPython

import uasyncio as asyncio
import json

class Response:
    default_content_type = 'text/plain'

    def __init__(self, body='', status=200, headers=None):
        self.body = body
        self.status = status
        self.headers = headers or {}

async def send_response(writer, response):
    try:
        writer.write('HTTP/1.0 %s OK\r\n' % response.status)
        if 'Content-Type' not in response.headers:
            writer.write('Content-Type: %s\r\n' % Response.default_content_type)
        for k, v in response.headers.items():
            writer.write('%s: %s\r\n' % (k, v))
        writer.write('\r\n')
        await writer.drain()

        if isinstance(response.body, str):
            writer.write(response.body)
        else:
            writer.write(json.dumps(response.body))
        await writer.drain()
    except:
        pass

class Microdot:
    def __init__(self):
        self.routes = []

    def route(self, url):
        def decorator(func):
            self.routes.append((url, func))
            return func
        return decorator

    async def handle(self, reader, writer):
        try:
            request_line = await reader.readline()
            parts = request_line.decode().split()
            if len(parts) < 2:
                writer.close()
                return

            path = parts[1]
            for url, handler in self.routes:
                if url == path:
                    response = handler({})
                    await send_response(writer, response)
                    break
            writer.close()
        except:
            writer.close()

    def run(self, host='0.0.0.0', port=80):
        loop = asyncio.get_event_loop()
        loop.create_task(asyncio.start_server(self.handle, host, port))
        print('* Running on http://%s:%s' % (host, port))
        loop.run_forever()

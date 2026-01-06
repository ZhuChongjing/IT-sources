from http.server import HTTPServer, SimpleHTTPRequestHandler
import ssl
import json
from datetime import datetime
from pathlib import Path
import os

class CustomHTTPHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, server_instance=None, **kwargs):
        self.server_instance = server_instance
        super().__init__(*args, **kwargs)

    def send_cache_headers(self):
        # 添加禁止缓存的响应头
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate, max-age=0')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        self.send_header('Last-Modified', datetime.now().strftime('%a, %d %b %Y %H:%M:%S GMT'))

    def do_GET(self):
        print(self.path)
        if self.path == '/':
            self.path = '/index.html'
            
        if self.path == '/channels':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_cache_headers()  # 添加禁止缓存头
            self.end_headers()
            
            active_channels = [
                {
                    'id': ch.id,
                    'stream_name': ch.stream_name,
                    'host_name': ch.host_name,
                    'viewers': len(ch.viewers)
                }
                for ch in self.server_instance.live_server.channels
            ]
            
            self.wfile.write(json.dumps(active_channels).encode())
            return

        # 处理其他静态文件请求
        try:
            f = self.send_head()
            if f:
                try:
                    self.copyfile(f, self.wfile)
                finally:
                    f.close()
        except Exception as e:
            print(f"Error serving file: {e}")

    def send_head(self):
        """重写 send_head 方法以添加禁止缓存的响应头"""
        path = self.translate_path(self.path)
        try:
            f = open(path, 'rb')
        except OSError:
            self.send_error(404, "File not found")
            return None

        try:
            fs = os.fstat(f.fileno())
            self.send_response(200)
            
            # 根据文件扩展名设置正确的 Content-Type
            ext = os.path.splitext(path)[1]
            if ext in ['.html', '.htm']:
                ctype = 'text/html'
            elif ext == '.css':
                ctype = 'text/css'
            elif ext == '.js':
                ctype = 'application/javascript'
            else:
                ctype = self.guess_type(path)
                
            self.send_header("Content-type", ctype)
            self.send_header("Content-Length", str(fs[6]))
            self.send_cache_headers()  # 添加禁止缓存头
            self.end_headers()
            return f
        except:
            f.close()
            raise

    def translate_path(self, path):
        path = path.split('?', 1)[0]
        path = path.split('#', 1)[0]
        
        if not path.startswith('/web/'):
            path = '/web' + path
            
        current_dir = Path(__file__).parent.absolute()
        full_path = current_dir / path[1:]
        
        return str(full_path)

    def do_POST(self):
        if self.path == '/create_channel':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            channel = self.server_instance.live_server.find_empty_channel()
            if not channel:
                self.send_error(503, "No available channels")
                return
                
            channel.active = True
            channel.stream_name = data.get('stream_name', '')
            channel.host_name = data.get('host_name', '')
            channel.start_time = datetime.now().strftime('%H:%M:%S')
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_cache_headers()  # 添加禁止缓存头
            self.end_headers()
            self.wfile.write(json.dumps({'channel_id': channel.id}).encode())
            return
            
        return super().do_POST()

class WebServer:
    def __init__(self, live_server):
        self.live_server = live_server
        self.server = None

    def start(self, port):
        server_address = ('0.0.0.0', port)
        self.server = HTTPServer(
            server_address,
            lambda *args, **kwargs: CustomHTTPHandler(*args, server_instance=self, **kwargs)
        )

        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain('web/cert/cert.pem', 'web/cert/key.pem')
        self.server.socket = context.wrap_socket(self.server.socket, server_side=True)

        print(f'HTTPS服务器运行在 {port} 端口...')
        self.server.serve_forever()

    def stop(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None 
import tkinter as tk
from tkinter import ttk
import threading
from datetime import datetime
from ws_server import WebSocketServer
from web_server import WebServer
from pathlib import Path
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Channel:
    def __init__(self, channel_id: int):
        self.id = channel_id
        self.active = False
        self.stream_name = ''
        self.host_name = ''
        self.start_time = None
        self.host_ws = None
        self.viewers = set()
        self.buffer = bytearray()
        self.webm_header = None
        self.latest_frame = None
        self.last_heartbeat = None
        self.flag=True
        self.first_frame_received=None
        self.current_element = None  # 用于存储正在处理的不完整元素
        self.expected_size = 0       # 当前元素的预期总大小
        self.collected_size = 0      # 当前已收集的数据大小

    def reset(self) -> None:
        self.__init__(self.id)

    def viewer_count(self):
        return len(self.viewers)

    def add_viewer(self, websocket):
        self.viewers.add(websocket)
        logger.info(f"Channel {self.id}: New viewer added. Total viewers: {self.viewer_count}")

    def remove_viewer(self, websocket):
        self.viewers.remove(websocket)
        logger.info(f"Channel {self.id}: Viewer removed. Total viewers: {self.viewer_count}")

    def update_heartbeat(self):
        self.last_heartbeat = datetime.now()

class LiveStreamServer:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("直播服务器控制面板")
        self.channels = [Channel(i) for i in range(8)]

        self.ws_server = None
        self.https_server = None
        self.server_running = False

        self.ws_port = tk.StringVar(value="8765")
        self.https_port = tk.StringVar(value="8080")

        self.setup_gui()

    def setup_gui(self):
        port_frame = ttk.LabelFrame(self.root, text="端口配置")
        port_frame.pack(pady=5, padx=10, fill=tk.X)

        ttk.Label(port_frame, text="WebSocket端口:").grid(row=0, column=0, padx=5, pady=5)
        ttk.Entry(port_frame, textvariable=self.ws_port, width=10).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(port_frame, text="HTTPS端口:").grid(row=0, column=2, padx=5, pady=5)
        ttk.Entry(port_frame, textvariable=self.https_port, width=10).grid(row=0, column=3, padx=5, pady=5)

        control_frame = ttk.Frame(self.root)
        control_frame.pack(pady=5)

        self.server_btn = ttk.Button(control_frame, text="启动服务",
                                    command=self.toggle_server)
        self.server_btn.pack(padx=5)

        channels_frame = ttk.Frame(self.root)
        channels_frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        columns = ('频道ID', '状态', '直播名称', '主持人', '开始时间', '观众数')
        self.tree = ttk.Treeview(channels_frame, columns=columns, show='headings')

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)

        self.tree.pack(fill=tk.BOTH, expand=True)
        self.root.after(1000, self.update_ui)

    def update_ui(self):
        self.tree.delete(*self.tree.get_children())
        for ch in self.channels:
            status = '直播中' if ch.active else '空闲'
            viewers = len(ch.viewers) if ch.active else 0
            start_time = ch.start_time if ch.active else ''

            self.tree.insert('', 'end', values=(
                ch.id,
                status,
                ch.stream_name,
                ch.host_name,
                start_time,
                viewers
            ))
        self.root.after(1000, self.update_ui)

    def find_empty_channel(self):
        for channel in self.channels:
            if not channel.active:
                return channel
        return None

    def toggle_server(self):
        if not self.server_running:
            try:
                ws_port = int(self.ws_port.get())
                https_port = int(self.https_port.get())

                self.server_running = True
                self.server_btn.configure(text="关闭服务")

                # 创建并启动WebSocket服务器
                self.ws_server = WebSocketServer(self)
                self.ws_thread = threading.Thread(
                    target=self.ws_server.start,
                    args=(ws_port,),
                    daemon=True
                )
                self.ws_thread.start()

                # 创建并启动Web服务器
                self.web_server = WebServer(self)
                self.web_thread = threading.Thread(
                    target=self.web_server.start,
                    args=(https_port,),
                    daemon=True
                )
                self.web_thread.start()

            except ValueError:
                tk.messagebox.showerror("错误", "端口号必须是有效的数字")
        else:
            self.stop_servers()
            self.server_running = False
            self.server_btn.configure(text="启动服务")

    def stop_servers(self):
        if self.ws_server:
            self.ws_server.stop()
            self.ws_server = None

        if self.web_server:
            self.web_server.stop()
            self.web_server = None

    def on_closing(self):
        if self.server_running:
            self.stop_servers()
        self.root.destroy()

    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

if __name__ == '__main__':
    server = LiveStreamServer()
    server.run()
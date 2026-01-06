import binascii
from enum import IntEnum
import asyncio
import websockets
import ssl

from datetime import datetime
import logging
import json

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MessageType(IntEnum):
    CREATE_CHANNEL = 0x01  # 创建新频道
    CLOSE_CHANNEL = 0x02   # 关闭频道
    CHANNEL_LIST = 0x03    # 获取频道列表
    JOIN_CHANNEL = 0x04    # 加入频道
    LEAVE_CHANNEL = 0x05   # 离开频道
    HEARTBEAT = 0x06      # 心跳
    WEBM_DATA = 0x10      # WebM头部数据
    VIDEO_DATA = 0x11     # 视频帧数据
    VIEWERS_COUNT = 0x12  #观众数据
    ERROR = 0xFF          # 错误消息

class WebSocketServer:

    def __init__(self, live_server):
        self.live_server = live_server
        self.ws_server = None
        self.loop = None
        self.message_handlers = {
            MessageType.CREATE_CHANNEL: self._handle_create_channel,
            MessageType.CLOSE_CHANNEL: self._handle_close_channel,
            MessageType.JOIN_CHANNEL:self._handle_join_channel,
            MessageType.LEAVE_CHANNEL: self._handle_leave_channel,
            MessageType.VIDEO_DATA: self._handle_video_data,
            MessageType.HEARTBEAT: self._handle_heartbeat
        }
        self.heartbeat_check_task = None

    async def handle_websocket(self, websocket,path='/'):
        logging.info(f"New WebSocket connection from {websocket.remote_address}")
        try:
            async for message in websocket:
                await self._process_message(websocket, message)
        except websockets.exceptions.ConnectionClosed:
            logger.info("WebSocket connection closed")
            await self.handle_disconnect(websocket)
        except Exception as e:
            logger.error(f"Error handling websocket: {e}")
            await self._send_error(websocket)

    async def _process_message(self, websocket,message):
        if not isinstance(message, bytes) or len(message) < 2:
            logger.warning("Invalid message format")
            await self._send_error(websocket)
            return

        msg_type = message[0]
        cid = message[1]
        data = message[2:]
        handler = self.message_handlers.get(msg_type)
        if handler:
            try:
                await handler(websocket, cid, data)
            except Exception as e:
                logger.error(f"Error handling message type {msg_type}: {e}")
                await self._send_error(websocket)

    def _is_valid_channel(self, channel_id):
        return 0 <= channel_id < len(self.live_server.channels)

    async def _send_error(self, websocket):
        await websocket.send(bytes([MessageType.ERROR]))

    async def _handle_create_channel(self, websocket, cid, data):
        try:
            data_str = data.decode('utf-8')
            channel_info = json.loads(data_str)
            if not self._is_valid_channel(cid):
                cid =self.allocate_channel_id()
                if cid <0:
                    await self._send_error(websocket)
                    return

            channel = self.live_server.channels[cid]
            channel.active = True
            channel.stream_name = channel_info.get('stream_name', '')
            channel.host_name = channel_info.get('host_name', '')
            channel.start_time = datetime.now()
            channel.host_ws = websocket

            response = bytes([MessageType.CREATE_CHANNEL, cid])
            await websocket.send(response)
            logger.info(f"Channel {cid} / {channel.stream_name} created by {channel.host_name}")

        except json.JSONDecodeError:
            logger.error("Invalid channel creation data format")
            await self._send_error(websocket)
        except Exception as e:
            logger.error(f"Error creating channel: {e}")
            await self._send_error(websocket)

    #关闭直播
    async def _handle_close_channel(self,websocket,cid,data):
        channel = self.live_server.channels[cid]
        channel.active= False
        channel.stream_name = ''
        channel.host_name = ''
        channel.start_time = None
        channel.host_ws = None
        channel.buffer.clear()
        channel.webm_header = None
        channel.latest_frame = None
        channel.last_heartbeat = None
        logger.info(f"视频频道 {channel.id} 停止直播!")

    # 处理视频数据
    async def _handle_video_data(self, websocket, cid, data):
        channel = self.live_server.channels[cid]
        if not channel.webm_header:
            buffer = channel.buffer
            buffer.extend(data)
            ebml_start = buffer.find(b'\x1a\x45\xdf\xa3')
            if ebml_start == -1:return
            cluster_start = buffer.find(b'\x1f\x43\xb6\x75', ebml_start)
            if cluster_start == -1: return
            
            channel.webm_header = buffer[ebml_start:cluster_start]
            await self._broadcast_to_viewers(channel.id, bytes([MessageType.WEBM_DATA]) + channel.webm_header)
            logger.info(f"提取WebM头部成功：{cid} , {len(channel.webm_header)} 字节")
            data = buffer[cluster_start:]
            channel.buffer.clear()

        await self._broadcast_to_viewers(channel.id, bytes([MessageType.VIDEO_DATA]) + data)

    async def _broadcast_to_viewers(self, cid, message):
        channel = self.live_server.channels[cid]

        # 创建发送任务列表
        async def safe_send(viewer):
            try:
                await asyncio.wait_for(viewer.send(message), timeout=0.45)
                return None
            except Exception as e:
                logger.warning(f"发送失败: {str(e)}")
                return viewer  # 返回失败的viewer

        # 批量执行所有发送任务
        failed_viewers = await asyncio.gather(
            *(safe_send(viewer) for viewer in channel.viewers),
            return_exceptions=False
        )
        
        # 移除发送失败的viewers
        failed_viewers = set(v for v in failed_viewers if v is not None)
        if failed_viewers:
            channel.viewers -= failed_viewers
            logger.info(f"已移除 {len(failed_viewers)} 个断开的连接")
            await self._broadcast_to_viewers(channel.id,
                                             bytes([MessageType.VIEWERS_COUNT]) + bytes([len(channel.viewers)]))
            await channel.host_ws.send(bytes([MessageType.VIEWERS_COUNT, len(channel.viewers)]))

    async def _handle_heartbeat(self, websocket,cid,data=None):
        channel = self.live_server.channels[cid]
        channel.update_heartbeat()

    async def _handle_join_channel(self, websocket, cid,data=None):
        channel = self.live_server.channels[cid]
        channel.viewers.add(websocket)
        if channel.webm_header:
            await websocket.send(bytes([0x10]) + channel.webm_header)
        await self._broadcast_to_viewers(channel.id, bytes([MessageType.VIEWERS_COUNT]) + bytes([len(channel.viewers)]))
        await channel.host_ws.send(bytes([MessageType.VIEWERS_COUNT, len(channel.viewers)]))
        logger.info(f"Viewer joined channel {cid}")


    async def _handle_leave_channel(self, websocket, cid,data=None):
        channel = self.live_server.channels[cid]
        if websocket in channel.viewers:
            channel.viewers.remove(websocket)
        await self._broadcast_to_viewers(channel.id, bytes([MessageType.VIEWERS_COUNT]) + bytes([len(channel.viewers)]))
        await channel.host_ws.send(bytes([MessageType.VIEWERS_COUNT, len(channel.viewers)]))
        logger.info(f"Viewer left channel {cid}")

    async def check_channels_heartbeat(self):
        while True:
            try:
                current_time = datetime.now()
                for channel in self.live_server.channels:
                    if (channel.active and channel.last_heartbeat and 
                        (current_time - channel.last_heartbeat).total_seconds() > 2):
                        logger.warning(f"Channel {channel.id} heartbeat timeout")                        
                        await self._handle_close_channel(channel.host_ws, channel.id,None)
                await asyncio.sleep(1)  # 每秒检查一次
            except Exception as e:
                logger.error(f"Error checking heartbeat: {e}")
                await asyncio.sleep(1)

    def allocate_channel_id(self):
        for i, channel in enumerate(self.live_server.channels):
            if not channel.active:
                return i
        return -1
        


    def start(self, port: int) -> None:
        ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ssl_context.load_cert_chain('web/cert/cert.pem', 'web/cert/key.pem')
        
        async def start_server():
            try:
                self.ws_server = await websockets.serve(
                    self.handle_websocket,
                    '0.0.0.0',
                    port,
                    ssl=ssl_context
                )
                # 启动心跳检查任务
                self.heartbeat_check_task = asyncio.create_task(self.check_channels_heartbeat())
                logger.info(f"WebSocket server started on port {port}")
                await self.ws_server.wait_closed()
            except Exception as e:
                logger.error(f"Failed to start WebSocket server: {e}")
                raise

        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)

        try:
            self.loop.run_until_complete(start_server())
        except Exception as e:
            logger.error(f"WebSocket server error: {e}")
        finally:
            self.loop.close()

    def stop(self) -> None:
        """停止WebSocket服务器"""
        if self.heartbeat_check_task:
            self.heartbeat_check_task.cancel()
        if self.ws_server:
            logger.info("Stopping WebSocket server...")
            self.loop.call_soon_threadsafe(self.ws_server.close)
            self.ws_server = None

    def _parse_ebml_size(self, data):
        """解析EBML可变长度整数
        返回: (size, size_length)
        size: 解析出的大小值
        size_length: 大小字段占用的字节数
        如果数据不完整，返回 (-1, 0)
        """
        if not data:
            return -1, 0

        first_byte = data[0]
        length = 1
        value = first_byte

        # 获取长度标识（前导零的数量）
        mask = 0x80
        while length <= 8 and not (first_byte & mask):
            mask >>= 1
            length += 1

        if len(data) < length:
            return -1, 0

        # 清除长度标识位
        value &= (mask - 1)

        # 读取剩余字节
        for i in range(1, length):
            value = (value << 8) | data[i]

        return value, length

    def _is_vp8_keyframe(self, frame_data):
        """检查VP8帧是否为关键帧
        VP8帧格式:
        - 前3字节必须是 0x9d 0x01 0x2a
        - 第4个字节包含帧类型信息，最低位为0表示关键帧
        """
        try:
            # 确保数据足够长
            if len(frame_data) < 4:
                return False
            
            # 检查VP8帧头标识
            if frame_data[0:3] != b'\x9d\x01\x2a':
                return False
            
            # 检查帧类型（第4个字节的最低位）
            frame_tag = frame_data[3]
            is_keyframe = not (frame_tag & 0x01)  # 最低位为0表示关键帧
            
            if is_keyframe:
                logger.debug("检测到VP8关键帧")
            
            return is_keyframe
            
        except Exception as e:
            logger.error(f"检查VP8关键帧时出错: {e}")
            return False

    def _find_segment_header(self, data):
        """查找Segment头部"""
        return data.find(b'\x18\x53\x80\x67')

    def _validate_simple_block(self, data):
        """验证数据是否是有效的SimpleBlock"""
        try:
            if len(data) < 5:  # 最小需要 ID(1) + size(1) + track(1) + timecode(2)
                return False, 0

            # 检查ID
            if data[0] != 0xa3:
                return False, 0

            # 解析size
            block_size, size_length = self._parse_ebml_size(data[1:])
            if block_size == -1:
                return False, 0

            total_size = 1 + size_length + block_size
            if len(data) < total_size:
                return False, 0

            # 检查track number
            track_pos = 1 + size_length
            if data[track_pos] not in [0x81, 0x82]:
                return False, 0

            # 检查frame数据
            frame_start = track_pos + 3
            if frame_start + 3 >= len(data):
                return False, 0

            if not data[frame_start:frame_start+3] == VP8_START_CODE:
                return False, 0

            return True, total_size

        except Exception:
            return False, 0
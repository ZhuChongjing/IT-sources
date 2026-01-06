class LiveStream {
    constructor() {
        this.channelId = -1;
        this.viewers = 0;
        this.ws = null;
        this.mediaRecorder = null;
        this.startTime = null;
        this.durationInterval = null;
        this.heartbeatInterval = null;

        // DOM元素
        this.elements = {
            streamName: document.getElementById('streamName'),
            hostName: document.getElementById('hostName'),
            startButton: document.getElementById('startButton'),
            localVideo: document.getElementById('localVideo'),
            previewPanel: document.querySelector('.preview-panel'),
            status: document.querySelector('.status'),
            duration: document.getElementById('duration'),
            viewerCount: document.getElementById('viewerCount'),
            pauseButton: document.getElementById('pauseButton'),
            switchCameraButton: document.getElementById('switchCameraButton'),
            exitButton: document.getElementById('exitButton'),
            inputPanel: document.querySelector('.input-panel'),
            controlPanel: document.querySelector('.control-panel')
        };

        // 设置摄像头配置
        this.cameraConfig = {
            video: {
                facingMode: { exact: "environment" }  // 默认使用后置摄像头
            },
            audio: true
        };

        // 绑定事件
        this.elements.startButton.addEventListener('click', () => this.startStream());  //开始直播
        this.elements.pauseButton.addEventListener('click', () => this.togglePause());  //暂停直播
        this.elements.switchCameraButton.addEventListener('click', () => this.switchCamera()); //切换摄像头
        this.elements.exitButton.addEventListener('click', (e) => {
            alert('退出按钮被点击');
            e.preventDefault();
            this.stopStream();
        });
        // window.addEventListener('unload', () => this.cleanup());
        // window.addEventListener('beforeunload', () => this.cleanup());
    }

    async startStream() {
        const streamName = this.elements.streamName.value.trim();
        const hostName = this.elements.hostName.value.trim();

        if (!streamName || !hostName) {
            alert('请填写直播标题和主播名称');
            return;
        }

        try {
            // 只需要连接 WebSocket，其他操作会在获得频道 ID 后自动进行
            await this.connectWebSocket(streamName, hostName);
        } catch (error) {
            console.error('错误:', error);
            alert('启动直播失败: ' + error.message);
        }
    }

    async connectWebSocket(streamName, hostName) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            alert('WebSocket已连接');
            return Promise.resolve();
        }
        
        const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${location.hostname}:8765`;
        
        return new Promise((resolve, reject) => {
            try {
                this.ws = new WebSocket(wsUrl);
                
                const connectTimeout = setTimeout(() => {
                    if (this.ws.readyState !== WebSocket.OPEN) {
                        this.ws.close();
                        alert('WebSocket连接超时');
                        reject(new Error('WebSocket连接超时'));
                    }
                }, 5000);

                this.ws.onopen = () => {
                    clearTimeout(connectTimeout);
                    alert('WebSocket已连接，发送频道创建请求');

                    const createChannelMessage = {
                        stream_name: streamName,
                        host_name: hostName
                    };
                    
                    const jsonData = JSON.stringify(createChannelMessage);
                    const encoder = new TextEncoder();
                    const data = encoder.encode(jsonData);
                    const message = new Uint8Array(data.length + 2);
                    message[0] = 0x01;
                    message[1] = -1;
                    message.set(data, 2);
                    this.ws.send(message);
                };

                this.ws.onmessage = async (event) => {
                    const response = new Uint8Array(await event.data.arrayBuffer());
                    if (response[0] === 0x01) {
                       this.channelId = response[1];
                        
                        // 更新UI显示
                        this.elements.inputPanel.style.display = 'none';
                        this.elements.controlPanel.style.display = 'flex';
                        
                        // 启动心跳
                        this.startHeartbeat();

                        try {

                            const stream = await navigator.mediaDevices.getUserMedia(this.cameraConfig);


                            this.elements.localVideo.srcObject = stream;
                            this.elements.previewPanel.style.display = 'block';
                            

                            this.setupMediaRecorder(stream);

                        } catch (error) {
                            alert('获取摄像头失败: ' + error.message);
                            reject(error);
                            return;
                        }
                        
                        resolve();
                    }
                    else if(response[0] === 0x12){
                        this.viewers = response[1];
                        this.elements.viewerCount.innerHTML = '观众： ' + this.viewers;
                    }

                };

                this.ws.onclose = (event) => {
                    clearTimeout(connectTimeout);
                    alert('WebSocket连接已关闭');
                    reject(new Error('WebSocket连接已关闭'));
                };

                this.ws.onerror = (error) => {
                    clearTimeout(connectTimeout);
                    alert('WebSocket连接错误');
                    reject(new Error('连接直播服务器失败'));
                };
            } catch (error) {
                alert('发生错误: ' + error.message);
                reject(error);
            }
        });
    }

    // 将MediaRecorder设置逻辑抽取为单独的方法
    setupMediaRecorder(stream) {
        try {
            // 如果存在旧的 MediaRecorder，确保先停止它
            if (this.mediaRecorder) {
                this.mediaRecorder.stop();
                this.mediaRecorder = null;
            }

            this.mediaRecorder = new MediaRecorder(stream, {
                mimeType: 'video/webm;codecs=vp8,opus',
                videoBitsPerSecond: 1000000,  // 1Mbps
                audioBitsPerSecond: 128000    // 128kbps
            });

            // 清空之前可能存在的数据
            this.mediaRecorder.ondataavailable = null;
            
            // 重新设置数据处理函数
            this.mediaRecorder.ondataavailable = (event) => {
                if (event.data.size > 0 && this.ws && this.ws.readyState === WebSocket.OPEN) {
                    this.sendVideoData(event.data);
                }
            };

            this.mediaRecorder.start(500);
            this.startTime = Date.now();
            this.updateDuration();
            this.updateStatus(true);
        } catch (error) {
            alert('设置MediaRecorder失败: ' + error.message);
            throw error;
        }
    }

    async sendVideoData(data) {
        const reader = new FileReader();
        reader.onload = () => {
            const videoData = new Uint8Array(reader.result);
            // 确保消息格式为：[类型(1字节)][频道ID(1字节)][数据]
            if (videoData.length > 0) {
                const message = new Uint8Array(videoData.length + 2);
                message[0] = 0x11; // 视频数据类型标识
                message[1] = this.channelId;
                message.set(videoData, 2);
                this.ws.send(message);
            }
        };
        reader.readAsArrayBuffer(data);
    }

    stopStream() {
        
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            try {
                const exitMessage = new Uint8Array([0x02, this.channelId]);
                this.ws.send(exitMessage);
                
                setTimeout(() => {
                    this.closeStreamAndCleanup();
                }, 100);
            } catch (error) {
                alert('发送退出消息失败: ' + error.message);
                this.closeStreamAndCleanup();
            }
        } else {
            alert('WebSocket未连接或已关闭，直接清理');
            this.closeStreamAndCleanup();
        }
    }

    // 新增方法处理清理工作
    closeStreamAndCleanup() {
        // 2. 停止 MediaRecorder
        if (this.mediaRecorder) {
            if (this.mediaRecorder.state !== 'inactive') {
                this.mediaRecorder.stop();
            }
            this.mediaRecorder.ondataavailable = null;  // 清除事件处理器
            this.mediaRecorder = null;  // 清空引用
        }
        
        // 3. 停止所有视频轨道
        if (this.elements.localVideo.srcObject) {
            this.elements.localVideo.srcObject.getTracks().forEach(track => track.stop());
            this.elements.localVideo.srcObject = null;
        }
        
        // 4. 清理定时器
        clearInterval(this.durationInterval);
        if (this.heartbeatInterval) {
            clearInterval(this.heartbeatInterval);
            this.heartbeatInterval = null;
        }
        
        // 5. 重置状态和UI
        this.channelId = -1;
        this.updateStatus(false);
        this.elements.inputPanel.style.display = 'flex';
        this.elements.controlPanel.style.display = 'none';
        
        // 6. 最后关闭 WebSocket
        if (this.ws) {
            this.ws.close();
            this.ws = null;
        }
    }

    updateStatus(isOnline) {
        const status = this.elements.status;
        if (isOnline) {
            status.classList.replace('offline', 'online');
            status.textContent = '直播中';
        } else {
            status.classList.replace('online', 'offline');
            status.textContent = '未开播';
        }
    }

    updateDuration() {
        clearInterval(this.durationInterval);
        this.durationInterval = setInterval(() => {
            if (this.startTime) {
                const elapsed = Math.floor((Date.now() - this.startTime) / 1000);
                const hours = Math.floor(elapsed / 3600);
                const minutes = Math.floor((elapsed % 3600) / 60);
                const seconds = elapsed % 60;
                this.elements.duration.textContent = 
                    `时长: ${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
            }
        }, 1000);
    }

    async switchCamera() {
        // 保持原有分辨率等设置
        const currentSettings = this.elements.localVideo.srcObject.getVideoTracks()[0].getSettings();
        
        this.cameraConfig.video = {
            facingMode: this.cameraConfig.video.facingMode.exact === "environment" 
                ? { exact: "user" } 
                : { exact: "environment" },
            width: { ideal: currentSettings.width },
            height: { ideal: currentSettings.height }
        };
        
        try {
            const newStream = await navigator.mediaDevices.getUserMedia(this.cameraConfig);
            this.elements.localVideo.srcObject = newStream;
            
            // 更新MediaRecorder
            if (this.mediaRecorder) {
                this.mediaRecorder.stop();
                this.mediaRecorder = new MediaRecorder(newStream, {
                    mimeType: 'video/webm;codecs=vp8,opus'
                });
                this.mediaRecorder.ondataavailable = (event) => {
                    if (event.data.size > 0 && this.ws.readyState === WebSocket.OPEN) {
                        this.sendVideoData(event.data);
                    }
                };
                this.mediaRecorder.start(500);
            }
        } catch (error) {
            console.error('切换摄像头失败:', error);
            alert('切换摄像头失败: ' + error.message);
        }
    }

    togglePause() {
        if (this.mediaRecorder.state === 'recording') {
            this.mediaRecorder.pause();
            this.elements.pauseButton.textContent = '继续直播';
        } else if (this.mediaRecorder.state === 'paused') {
            this.mediaRecorder.resume();
            this.elements.pauseButton.textContent = '暂停直播';
        }
    }

    // 添加心跳相关方法
    startHeartbeat() {
        // 清除可能存在的旧心跳
        if (this.heartbeatInterval) {
            clearInterval(this.heartbeatInterval);
        }

        // 设置新的心跳
        this.heartbeatInterval = setInterval(() => {
            if (this.ws && this.ws.readyState === WebSocket.OPEN) {
                const heartbeatMessage = new Uint8Array([0x06, this.channelId,0]);
                this.ws.send(heartbeatMessage);
            }
        }, 1000);
    }

    cleanup() {
        if (this.heartbeatInterval) {
            clearInterval(this.heartbeatInterval);
            this.heartbeatInterval = null;
        }
        if (this.ws) {
            this.ws.close();
            this.ws = null;
        }
        if (this.elements.localVideo.srcObject) {
            this.elements.localVideo.srcObject.getTracks().forEach(track => track.stop());
        }
        if (this.mediaRecorder && this.mediaRecorder.state !== 'inactive') {
            this.mediaRecorder.stop();
        }
    }
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    window.liveStream = new LiveStream();
}); 
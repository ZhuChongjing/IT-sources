const clusterPattern = new Uint8Array([0x1f, 0x43, 0xb6, 0x75]);

class StreamViewer {    
    constructor() {
        this.ws = null;
        this.mediaSource = null;
        this.sourceBuffer = null;
        this.currentChannelId = null;
        this.webmHeader = null;
        this.hasFoundFirstCluster = false;
        this.videoDataQueue = [];
        this.lastPlayTime = 0;
        this.stallThreshold = 0.5;

        this.elements = {
            channelGrid: document.getElementById('channelGrid'),
            playerContainer: document.querySelector('.player-container'),
            remoteVideo: document.getElementById('remoteVideo'),
            currentChannel: document.getElementById('currentChannel'),
            viewerCount: document.getElementById('viewerCount')
        };

        this.initializeChannelList();
        this.connectWebSocket();
        this.startBufferMonitor();
        this.startVideoBufferProcessor();
    }

    async initializeChannelList() {
        await this.fetchChannels();
    }

    async fetchChannels() {
        try {
            const response = await fetch('/channels');
            const channels = await response.json();
            this.updateChannelGrid(channels);
        } catch (error) {}
    }

    updateChannelGrid(channels) {
        this.elements.channelGrid.innerHTML = '';
        channels.forEach(channel => {
            const card = this.createChannelCard(channel);
            this.elements.channelGrid.appendChild(card);
        });
    }

    createChannelCard(channel) {
        const card = document.createElement('div');
        card.className = `channel-card ${channel.active ? 'live' : ''}`;
        card.innerHTML = `
            <div class="channel-id">频道ID: ${channel.id}</div>
            <div class="channel-title">频道名称: ${channel.stream_name}</div>
            <div class="channel-host">主持人: ${channel.host_name}</div>
        `;
        card.onclick = () => this.handleChannelSelect(channel);
        return card;
    }

    handleChannelSelect(channel) {
        this.joinChannel(channel.id, channel.stream_name);
        this.elements.channelGrid.style.display = 'none';
        this.elements.playerContainer.style.display = 'block';
    }

    async joinChannel(channelId, channelName) {
        this.currentChannelId = channelId;
        await this.resetMediaSource();
        this.ws.send(new Uint8Array([0x04, channelId]));
    }

    async resetMediaSource() {
        this.mediaSource = new MediaSource();
        const url = URL.createObjectURL(this.mediaSource);
        this.elements.remoteVideo.src = url;

        await new Promise((resolve, reject) => {
            const timeout = setTimeout(() => {
                reject(new Error('MediaSource open timeout'));
            }, 5000);

            this.mediaSource.addEventListener('sourceopen', () => {
                clearTimeout(timeout);
                try {
                    this.sourceBuffer = this.mediaSource.addSourceBuffer('video/webm; codecs="vp8,opus"');
                    this.sourceBuffer.mode = 'sequence';
                    resolve();
                } catch (error) {
                    reject(error);
                }
            }, { once: true });
        });
    }

    connectWebSocket() {
        this.ws = new WebSocket(`wss://${location.hostname}:8765`);
        this.ws.onmessage = this.handleWebSocketMessage.bind(this);
    }

    async handleWebSocketMessage(event) {
        if (!(event.data instanceof Blob)) return;
        
        const data = new Uint8Array(await event.data.arrayBuffer());
        const type = data[0];
        
        switch(type) {
            case 0x10: this.handleWebmHeader(data); break;
            case 0x11: this.handleVideoData(data); break;
            case 0x12: this.handleViewers(data);break;
        }
    }

    async handleWebmHeader(data) {
        if (!this.sourceBuffer) return;
        this.webmHeader = data.slice(1);
        try {
            await this.resetMediaSource();
            if (this.sourceBuffer) {
                this.sourceBuffer.appendBuffer(this.webmHeader);
            }
        } catch (error) {}
    }

    handleVideoData(data) {
        if (!this.webmHeader || !this.sourceBuffer) return;
        let content = data.slice(1);
        if (!this.hasFoundFirstCluster) {
            const index = this.findLastPattern(content, clusterPattern);
            if (index === -1) return;
            content = content.slice(index);
            this.hasFoundFirstCluster = true;
        }
        this.videoDataQueue.push(content);
    }

    handleViewers(data){
        let viewers = data.slice(1);
        this.elements.viewerCount.innerHTML = '观众： ' + viewers;
    }

    findLastPattern(data, pattern) {
        for (let i = data.length - pattern.length; i >= 0; i--) {
            let found = true;
            for (let j = 0; j < pattern.length; j++) {
                if (data[i + j] !== pattern[j]) {
                    found = false;
                    break;
                }
            }
            if (found) return i;
        }
        return -1;
    }

    startBufferMonitor() {
        setInterval(() => {
            if (this.sourceBuffer && this.sourceBuffer.buffered.length > 0) {
                this.monitorAndAdjustPlayback();
            }
        }, 200);
    }

    monitorAndAdjustPlayback() {
        const video = this.elements.remoteVideo;
        const bufferedEnd = this.sourceBuffer.buffered.end(0);
        const bufferedSeconds = bufferedEnd - video.currentTime;
        
        if (!video.paused) {
            this.checkForStall(video, bufferedSeconds);
        }
        
        this.lastPlayTime = video.currentTime;
        
        if (bufferedSeconds > 1.0) {
            video.currentTime = bufferedEnd - 1.0;
        }
    }

    checkForStall(video, bufferedSeconds) {
        const timeDiff = video.currentTime - this.lastPlayTime;
        if (timeDiff < 0.01 && bufferedSeconds > this.stallThreshold) {
            const skipTo = video.currentTime + Math.min(bufferedSeconds / 2, 2.0);
            video.currentTime = skipTo;
        }
    }

    startVideoBufferProcessor() {
        setInterval(() => {
            if (this.videoDataQueue.length > 0 && this.sourceBuffer && !this.sourceBuffer.updating) {
                const content = this.videoDataQueue.shift();
                try {
                    this.sourceBuffer.appendBuffer(content);
                } catch (error) {
                    this.videoDataQueue.unshift(content);
                }
            }
        }, 50);
    }
}

document.addEventListener('DOMContentLoaded', () => {
    window.streamViewer = new StreamViewer();
});
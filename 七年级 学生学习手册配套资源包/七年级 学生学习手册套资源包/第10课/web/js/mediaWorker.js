let bufferQueue = [];
let isProcessing = false;

self.onmessage = function(e) {
    const {type, data} = e.data;
    
    switch(type) {
        case 'frame':
            bufferQueue.push(data);
            processNextFrame();
            break;
        case 'reset':
            bufferQueue = [];
            isProcessing = false;
            break;
    }
};

function processNextFrame() {
    if (bufferQueue.length === 0) {
        isProcessing = false;
        return;
    }
    
    const frame = bufferQueue.shift();
    self.postMessage({type: 'frame', data: frame}, [frame.buffer]);
    
    if (bufferQueue.length > 0) {
        processNextFrame();
    }
} 
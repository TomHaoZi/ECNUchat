'use strict';

const lanVideo = (() => {
  const sessions = new Map();
  const workerURL = new URL('/video-worker.js',location.origin).href;
  let registration;
  async function control() {
    const workers = navigator.serviceWorker;
    if (!workers) throw Error('当前浏览器不支持加密视频分段播放');
    if (workers.controller?.scriptURL === workerURL) return;
    await workers.register(workerURL,{scope:'/',updateViaCache:'none'});
    if (workers.controller?.scriptURL === workerURL) return;
    await new Promise((resolve,reject) => {
      function check() {
        if (workers.controller?.scriptURL === workerURL) { cleanup(); resolve(); }
      }
      function cleanup() { clearTimeout(timeout); workers.removeEventListener('controllerchange',check); }
      const timeout = setTimeout(() => { cleanup(); reject(Error('视频播放服务无法启动，请刷新后重试')); },12000);
      workers.addEventListener('controllerchange',check);
      check();
    });
  }
  async function open(size,mime,head,read,signal,onError) {
    if (!registration) registration = control().finally(() => { registration = null; });
    await registration;
    signal.throwIfAborted();
    const token = Array.from(crypto.getRandomValues(new Uint8Array(32)),n => n.toString(16).padStart(2,'0')).join('');
    const session = {size,mime,read,onError,last:{index:0,plain:head},requests:new Set()};
    sessions.set(token,session);
    signal.addEventListener('abort',() => {
      sessions.delete(token);
      session.last = session.read = null;
      for (const request of session.requests) request.abort();
    },{once:true});
    return '/_local_video/'+token;
  }
  navigator.serviceWorker?.addEventListener('message',async event => {
    if (event.source !== navigator.serviceWorker.controller || event.source?.scriptURL !== workerURL ||
        event.data?.type !== 'ecnu-video-read' || !event.ports[0]) return;
    const {token,range} = event.data, port = event.ports[0], session = sessions.get(token);
    const request = new AbortController();
    try {
      if (!session) { port.postMessage(null); return; }
      if (!range) { port.postMessage({size:session.size,mime:session.mime}); return; }
      const {start,end} = range, chunk = lanMedia.chunk, index = Math.floor(start/chunk);
      if (!Number.isSafeInteger(start) || !Number.isSafeInteger(end) || start < 0 || end <= start ||
          end > session.size || Math.floor((end-1)/chunk) !== index || session.requests.size >= 4) {
        port.postMessage(null); return;
      }
      session.requests.add(request);
      port.onmessage = () => request.abort();
      const plain = session.last?.index === index ? session.last.plain : await session.read(index,request.signal);
      request.signal.throwIfAborted();
      session.last = {index,plain};
      const bytes = plain.slice(start-index*chunk,end-index*chunk);
      port.postMessage(bytes,[bytes]);
    } catch (error) {
      port.postMessage(null);
      if (!request.signal.aborted) session?.onError(error);
    } finally { session?.requests.delete(request); port.close(); }
  });
  return {open};
})();

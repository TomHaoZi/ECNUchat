'use strict';

// Only this virtual path is handled. Ciphertext requests and all other traffic
// go directly through the browser's normal authenticated network stack.
const prefix = '/_local_video/';
const chunk = 1024 * 1024;
const baseHeaders = {'Cache-Control':'no-store', 'X-Content-Type-Options':'nosniff',
  'Cross-Origin-Resource-Policy':'same-origin', 'Referrer-Policy':'no-referrer'};
const rejected = status => new Response('视频不可用',{status,headers:{...baseHeaders,'Content-Type':'text/plain; charset=utf-8'}});
self.addEventListener('install',event => event.waitUntil(self.skipWaiting()));
self.addEventListener('activate',event => event.waitUntil(self.clients.claim()));

// Route each pull back to the WindowClient that issued this media request.
// Only that window can look up its capability. No keys or session registry
// survive in the worker, so a suspended worker can restart between seeks.
async function ask(client,token,range,signal) {
  signal.throwIfAborted();
  const {port1,port2} = new MessageChannel();
  let timer, cancel;
  try {
    return await new Promise((resolve,reject) => {
      cancel = () => { port1.postMessage('cancel'); reject(Error('Read cancelled')); };
      signal.addEventListener('abort',cancel,{once:true});
      timer = setTimeout(cancel,range ? 30000 : 3000);
      port1.onmessageerror = cancel;
      port1.onmessage = event => resolve(event.data);
      client.postMessage({type:'ecnu-video-read',token,range},[port2]);
    });
  } finally {
    clearTimeout(timer);
    signal.removeEventListener('abort',cancel);
    port1.close();
  }
}

function byteRange(value,size) {
  if (value === null) return {start:0,end:size-1};
  const match = /^bytes=(\d*)-(\d*)$/i.exec(value);
  if (!match || !match[1] && !match[2]) return null;
  const first = Number(match[1]), last = Number(match[2]);
  if (!Number.isSafeInteger(first) || !Number.isSafeInteger(last)) return null;
  if (!match[1]) return last ? {start:Math.max(0,size-last),end:size-1} : null;
  if (first >= size || match[2] && last < first) return null;
  // A native player commonly requests "bytes=N-". Serving one chunk at a
  // time lets it choose the next position without decrypting the whole file.
  const end = match[2] ? last : (Math.floor(first/chunk)+1)*chunk-1;
  return {start:first,end:Math.min(end,size-1)};
}

async function serve(event,url) {
  const request = event.request, token = url.pathname.slice(prefix.length);
  if (request.method !== 'GET' || request.destination !== 'video' || !event.clientId ||
      url.search || !/^[0-9a-f]{64}$/.test(token)) return rejected(404);
  const client = await self.clients.get(event.clientId);
  if (client?.type !== 'window') return rejected(404);
  const info = await ask(client,token,null,request.signal);
  if (!info || !Number.isSafeInteger(info.size) || info.size < 1 || info.size > 256*chunk ||
      !/^video\/(mp4|webm|ogg|quicktime|x-msvideo|mpeg)$/.test(info.mime)) return rejected(404);
  const range = request.headers.get('Range'), span = byteRange(range,info.size);
  const headers = {...baseHeaders, 'Accept-Ranges':'bytes', 'Content-Type':info.mime};
  if (!span) return new Response(null,{status:416,headers:{...headers,'Content-Range':'bytes */'+info.size}});
  headers['Content-Length'] = String(span.end-span.start+1);
  if (range !== null) headers['Content-Range'] = 'bytes '+span.start+'-'+span.end+'/'+info.size;

  const controller = new AbortController(), abort = () => controller.abort();
  request.signal.addEventListener('abort',abort,{once:true});
  if (request.signal.aborted) abort();
  const finish = () => { request.signal.removeEventListener('abort',abort); abort(); };
  let next = span.start;
  const body = new ReadableStream({
    async pull(stream) {
      const end = Math.min(span.end+1,(Math.floor(next/chunk)+1)*chunk);
      try {
        const bytes = await ask(client,token,{start:next,end},controller.signal);
        controller.signal.throwIfAborted();
        if (!(bytes instanceof ArrayBuffer) || bytes.byteLength !== end-next) throw Error('Unavailable video bytes');
        stream.enqueue(new Uint8Array(bytes));
        next = end;
        if (next > span.end) { stream.close(); finish(); }
      } catch (error) { stream.error(error); finish(); }
    },
    cancel:finish
  },{highWaterMark:0});
  return new Response(body,{status:range === null ? 200 : 206,headers});
}

self.addEventListener('fetch',event => {
  const url = new URL(event.request.url);
  if (url.origin === self.location.origin && url.pathname.startsWith(prefix)) {
    event.respondWith(serve(event,url).catch(() => rejected(404)));
  }
});

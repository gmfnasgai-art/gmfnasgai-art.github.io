(() => {
  const originalFetch = window.fetch.bind(window);
  window.fetch = async function(input, init) {
    const url = new URL(typeof input === 'string' || input instanceof URL ? input : input.url, document.baseURI);
    if (url.origin !== location.origin || !url.pathname.endsWith('/index.wasm')) return originalFetch(input, init);
    const packed = await originalFetch(new URL('engine-compressed.bin', document.baseURI), init);
    if (!packed.ok || !packed.body) throw new Error('Godot engine download failed: ' + packed.status);
    let body;
    if (typeof DecompressionStream === 'function') {
      try { body = packed.body.pipeThrough(new DecompressionStream('gzip')); }
      catch (_) { /* fall back to the bundled decoder */ }
    }
    if (!body) body = window.fflate.gunzipSync(new Uint8Array(await packed.arrayBuffer()));
    return new Response(body, {headers: {'Content-Type':'application/wasm','Content-Length':'39514754'}});
  };
})();

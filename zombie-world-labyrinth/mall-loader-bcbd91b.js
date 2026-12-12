// Reconstruct the versioned web export from stable public game assets.
(() => {
  const request = window.fetch.bind(window);
  const target = 'mall-current-bcbd91b.pck';
  const checked = async (file) => {
    const response = await request(new URL(file, document.baseURI));
    if (!response.ok) throw new Error('遊戲資源載入失敗：' + response.status);
    return new Uint8Array(await response.arrayBuffer());
  };
  const digest = async (data) => Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', data)), b => b.toString(16).padStart(2, '0')).join('');
  let assembled;
  window.fetch = async (input, init) => {
    const url = new URL(typeof input === 'string' || input instanceof URL ? input : input.url, document.baseURI);
    if (url.origin !== location.origin || !url.pathname.endsWith('/' + target)) return request(input,init);
    assembled ||= (async () => {
      const [base,delta] = await Promise.all([checked('mall-4619852.pck'), checked('mall-delta-bcbd91b.bin')]);
      const parsed = JSON.parse(new TextDecoder().decode(window.fflate.gunzipSync(delta)));
      if (parsed.sha !== 'e04bf0fa41613c337d484ae709f3012b54b25fff8c66926cd777f2ee9f379514' || await digest(base) !== parsed.base) throw new Error('遊戲版本核對失敗，請重新載入。');
      const output = new Uint8Array(parsed.size);
      let cursor = 0;
      for (const op of parsed.ops) {
        const part = typeof op === 'string' ? Uint8Array.from(atob(op), s => s.charCodeAt(0)) : base.subarray(op[0], op[0] + op[1]);
        output.set(part, cursor);
        cursor += part.length;
      }
      if (cursor !== parsed.size || await digest(output) !== parsed.sha) throw new Error('遊戲資料不完整，請重新載入。');
      return output;
    })().catch(error => { assembled = undefined; throw error; });
    const output = await assembled;
    return new Response(output, {headers:{'Content-Type':'application/octet-stream','Content-Length':String(output.length)}});
  };
})();

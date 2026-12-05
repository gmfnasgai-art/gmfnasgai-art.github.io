(() => {
  'use strict';
  const template = document.getElementById('frame-template');
  const stage = document.getElementById('play-stage');
  const frame = template.content.firstElementChild.cloneNode(true);
  const target = new URL(frame.getAttribute('src'), window.location.href);
  if (target.origin !== window.location.origin) {
    const warning = document.createElement('p');
    warning.className = 'play-noscript';
    warning.textContent = '目前無法載入遊戲。';
    stage.append(warning);
  } else {
    if (window.location.search) target.search = window.location.search;
    if (window.location.hash) target.hash = window.location.hash;
    frame.src = target.href;
    stage.append(frame);
  }

  const open = document.getElementById('settings-open');
  const dialog = document.getElementById('settings-dialog');
  const close = document.getElementById('settings-close');
  const fullscreen = document.getElementById('fullscreen-toggle');
  const status = document.getElementById('fullscreen-status');
  let previousFocus = open;
  let pointerFocus = null;
  const docRoot = document.documentElement;

  function fullscreenElement() {
    return document.fullscreenElement || document.webkitFullscreenElement || null;
  }
  function requestFull() {
    const request = docRoot.requestFullscreen || docRoot.webkitRequestFullscreen || docRoot.webkitRequestFullScreen;
    return request.call(docRoot);
  }
  function exitFull() {
    const exit = document.exitFullscreen || document.webkitExitFullscreen || document.webkitCancelFullScreen;
    return exit.call(document);
  }
  function canFullscreen() {
    if (typeof docRoot.requestFullscreen === 'function' && document.fullscreenEnabled !== false) return true;
    return (typeof docRoot.webkitRequestFullscreen === 'function' || typeof docRoot.webkitRequestFullScreen === 'function')
      && document.webkitFullscreenEnabled !== false;
  }
  function syncFullscreen() {
    fullscreen.hidden = !canFullscreen();
    fullscreen.textContent = fullscreenElement() ? '退出全螢幕' : '進入全螢幕';
  }

  // A mouse click transfers focus to the toolbar before the click event.
  // Keep focus in the iframe after closing if the player was just using it.
  open.addEventListener('pointerdown', () => {
    pointerFocus = document.activeElement === frame ? frame : open;
  });
  open.addEventListener('click', event => {
    if (dialog.open) return;
    previousFocus = event.detail > 0 && pointerFocus === frame ? frame : open;
    pointerFocus = null;
    syncFullscreen();
    status.textContent = fullscreen.hidden ? '這個瀏覽器不支援網頁全螢幕。' : '';
    dialog.showModal();
    close.focus();
  });
  close.addEventListener('click', () => dialog.close());
  dialog.addEventListener('close', () => {
    if (previousFocus.isConnected) previousFocus.focus({preventScroll: true});
    else open.focus({preventScroll: true});
  });
  fullscreen.addEventListener('click', async () => {
    try {
      if (fullscreenElement()) await exitFull();
      else await requestFull();
      status.textContent = '';
    } catch {
      status.textContent = '這次無法切換全螢幕，遊戲仍可繼續。';
    }
    syncFullscreen();
  });
  document.addEventListener('fullscreenchange', syncFullscreen);
  document.addEventListener('webkitfullscreenchange', syncFullscreen);
})();

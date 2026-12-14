/* Keep blind-mode game gestures within the canvas. No event is stopped or
   re-dispatched; Godot still sees every real touch and owns confirmation. */
(() => {
  const gameCanvas = document.getElementById('canvas');
  if (!gameCanvas) return;
  const body = document.body;
  Object.assign(document.documentElement.style, {overscrollBehavior: 'none'});
  if (body) Object.assign(body.style, {overscrollBehavior: 'none'});
  Object.assign(gameCanvas.style, {touchAction: 'none', overscrollBehavior: 'none',
    webkitTouchCallout: 'none', userSelect: 'none'});
  const avoidNativeGesture = event => { if (event.cancelable) event.preventDefault(); };
  for (const name of ['touchmove', 'touchend', 'gesturestart', 'gesturechange', 'gestureend', 'dblclick', 'contextmenu']) {
    gameCanvas.addEventListener(name, avoidNativeGesture, {capture:true, passive:false});
  }
})();

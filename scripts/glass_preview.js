// Offline material study. Only the backdrop is refracted. Text stays in the DOM.
const glassDemo = (() => {
  const sample = new Image();
  sample.src = 'data:image/jpeg;base64,__GLASS_IMAGE__';
  const width = 960, height = 540, lensWidth = 344, lensHeight = 116;
  const lensRadius = lensHeight / 2;
  const brightness = Array.from({length: 256}, (_, n) => s2l(n / 255));
  const position = {x: 558, y: 277};
  let material = 'lens', opacity = 70, photo = null;
  let backdrop, pixels, blurred, frame, theme, grab;

  function prepareBackdrop() {
    const source = photo || sample;
    if (!source.naturalWidth) return;
    backdrop = document.createElement('canvas');
    backdrop.width = width;
    backdrop.height = height;
    const ctx = backdrop.getContext('2d', {willReadFrequently: true});
    const scale = Math.max(width / source.naturalWidth, height / source.naturalHeight);
    const w = source.naturalWidth * scale, h = source.naturalHeight * scale;
    ctx.fillStyle = 'white';
    ctx.fillRect(0, 0, width, height);
    ctx.drawImage(source, (width - w) / 2, (height - h) / 2, w, h);
    pixels = ctx.getImageData(0, 0, width, height).data;
    // A reduced-resolution copy provides diffusion even without Canvas filters.
    const small = document.createElement('canvas');
    small.width = width / 12;
    small.height = height / 12;
    small.getContext('2d').drawImage(backdrop, 0, 0, small.width, small.height);
    const frost = document.createElement('canvas');
    frost.width = width;
    frost.height = height;
    const diffuse = frost.getContext('2d');
    diffuse.drawImage(small, 0, 0, width, height);
    blurred = diffuse.getImageData(0, 0, width, height).data;
  }

  function draw() {
    const canvas = $('#glassScene');
    if (!canvas || !backdrop) return;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(backdrop, 0, 0);
    const label = $('#glassLabel');
    const {x, y} = position;
    label.style.left = (100 * x / width) + '%';
    label.style.top = (100 * y / height) + '%';
    const data = ctx.createImageData(lensWidth, lensHeight);
    const tint = hex2rgb(theme.colors.bg).map(c => c * 255);
    const amount = material === 'solid' ? 1 : opacity / 100;
    const source = material === 'frost' ? blurred : pixels;
    const ink = lum(theme.colors.text_primary);
    $('#glassInk').textContent = theme.colors.text_primary;
    let minimum = Infinity;
    for (let v = 0; v < lensHeight; v++) {
      for (let u = 0; u < lensWidth; u++) {
        // Distance and normal from the capsule's center line.
        const dx = u - Math.max(lensRadius, Math.min(lensWidth - lensRadius, u));
        const dy = v - lensRadius;
        const distance = Math.hypot(dx, dy);
        const inset = lensRadius - distance;
        if (inset < 0) continue;
        const bevel = Math.max(0, 1 - inset / 19);
        const bend = material === 'lens' ? 21 * bevel ** 2 / Math.max(1, distance) : 0;
        const sx = x + Math.round(u - dx * bend);
        const sy = y + Math.round(v - dy * bend);
        const index = (sy * width + sx) * 4;
        const offset = (v * lensWidth + u) * 4;
        const gleam = material === 'lens' ? bevel ** 4 * (.13 + .48 * Math.max(0, (-dx - dy) / 82)) : 0;
        for (let k = 0; k < 3; k++) {
          const base = source[index + k] * (1 - amount) + tint[k] * amount;
          data.data[offset + k] = base + (255 - base) * gleam;
        }
        data.data[offset + 3] = 255;
        if (u >= 100 && u < 308 && v >= 17 && v < 99) {
          const light = .2126 * brightness[data.data[offset]] +
                        .7152 * brightness[data.data[offset + 1]] +
                        .0722 * brightness[data.data[offset + 2]];
          const ratio = (Math.max(light, ink) + .05) / (Math.min(light, ink) + .05);
          minimum = Math.min(minimum, ratio);
        }
      }
    }
    const layer = document.createElement('canvas');
    layer.width = lensWidth;
    layer.height = lensHeight;
    layer.getContext('2d').putImageData(data, 0, 0);
    ctx.save();
    ctx.shadowColor = 'rgba(34,22,8,.20)';
    ctx.shadowBlur = 16;
    ctx.shadowOffsetY = 7;
    ctx.drawImage(layer, x, y);
    ctx.restore();
    const advice = minimum >= 7 ? '達到投影正文目標' : '請移到較平整處，或提高底色覆蓋率';
    $('#glassScore').textContent = '文字區最低對比 ' + (Math.floor(minimum * 100) / 100).toFixed(2) + '∶1　' + advice;
    $('#glassOpacityValue').textContent = Math.round(amount * 100) + '%';
  }

  function move(x, y) {
    position.x = Math.round(Math.max(12, Math.min(width - lensWidth - 12, x)));
    position.y = Math.round(Math.max(12, Math.min(height - lensHeight - 12, y)));
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(draw);
  }

  function show(nextTheme) {
    theme = nextTheme;
    const label = $('#glassLabel');
    label.style.color = theme.colors.text_primary;
    $('#glassChip').style.background = theme.colors.primary;
    $('#glassHex').textContent = theme.colors.primary;
    $('#glassOpacity').value = opacity;
    $('#glassOpacity').disabled = material === 'solid';
    $('#glassPhotoCredit').textContent = photo ? '背景取自你選擇的照片' : '背景取自《房間與衣櫃》AI 情境圖';
    renderSeg('#glassModes', [['solid','實底'],['frost','霧面'],['lens','邊緣折射']], material, value => {
      material = value;
      show(theme);
      $('#glassModes [aria-pressed=true]').focus({preventScroll:true});
    });
    if (!backdrop) prepareBackdrop();
    draw();
  }

  function bind() {
    $('#glassDownload').addEventListener('click', () => {
      draw();
      const link = document.createElement('a');
      link.download = 'glass-background.png';
      link.href = $('#glassScene').toDataURL('image/png');
      link.click();
    });
    const label = $('#glassLabel');
    label.addEventListener('pointerdown', e => {
      const box = label.getBoundingClientRect();
      grab = {x: (e.clientX - box.left) / box.width, y: (e.clientY - box.top) / box.height};
      label.setPointerCapture(e.pointerId);
    });
    label.addEventListener('lostpointercapture', () => { grab = null; });
    label.addEventListener('pointermove', e => {
      if (!grab) return;
      const box = $('#glassScene').getBoundingClientRect();
      move((e.clientX - box.left) * width / box.width - grab.x * lensWidth,
           (e.clientY - box.top) * height / box.height - grab.y * lensHeight);
    });
    label.addEventListener('keydown', e => {
      const delta = {ArrowLeft:[-16,0], ArrowRight:[16,0], ArrowUp:[0,-16], ArrowDown:[0,16]}[e.key];
      if (!delta) return;
      e.preventDefault();
      move(position.x + delta[0], position.y + delta[1]);
    });
    label.addEventListener('click', e => {
      if (e.detail === 0) move(558, 277);
    });
    $('#glassOpacity').addEventListener('input', e => { opacity = Number(e.target.value); draw(); });
    $('#resetGlass').addEventListener('click', () => {
      material = 'lens';
      opacity = 70;
      move(558, 277);
      show(theme);
    });
    sample.addEventListener('load', () => {
      if (!photo && theme) { prepareBackdrop(); draw(); }
    });
  }

  bind();
  return {show, setPhoto(img) { photo = img; backdrop = null; }};
})();

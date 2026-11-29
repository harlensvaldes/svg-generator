/* Render the same ordered, length-paced SVG paths used by the animation preview. */
(() => {
  const $ = selector => document.querySelector(selector);
  const dialog = $('#animation-export-dialog');
  const format = $('#animation-format');
  const status = $('#animation-export-status');
  const progress = $('#animation-export-progress');
  const mp4Type = typeof MediaRecorder !== 'undefined' &&
    ['video/mp4;codecs=avc1.42E01E', 'video/mp4'].find(type => MediaRecorder.isTypeSupported(type));
  const mp4Option = format.querySelector('[value="mp4"]');
  mp4Option.disabled = !mp4Type || !HTMLCanvasElement.prototype.captureStream;
  $('#mp4-unavailable').hidden = !mp4Option.disabled;
  let aborter = null, lastAnnouncedProgress = -1;

  function dimensions(width, height, limit) {
    const scale = Math.min(1, limit / Math.max(width, height));
    // Even dimensions keep H.264 encoders happy without stretching the artwork.
    return [Math.max(2, Math.floor(width * scale / 2) * 2), Math.max(2, Math.floor(height * scale / 2) * 2)];
  }

  function renderer(limit, includeHand, colorImage = null) {
    const svg = $('#view-animation'), box = svg.viewBox.baseVal;
    if (!(box.width > 0 && box.height > 0)) throw new Error('No hay trazos para exportar.');
    const [width, height] = dimensions(box.width, box.height, limit);
    const canvas = document.createElement('canvas'), completed = document.createElement('canvas');
    canvas.width = completed.width = width; canvas.height = completed.height = height;
    const ctx = canvas.getContext('2d'), base = completed.getContext('2d');
    const scale = Math.min(width / box.width, height / box.height);
    const x = (width - box.width * scale) / 2, y = (height - box.height * scale) / 2;
    base.setTransform(scale, 0, 0, scale, x - box.x * scale, y - box.y * scale);
    const paths = [...svg.querySelectorAll('path')].map(path => {
      const length = path.getTotalLength();
      return {element:path, shape:new Path2D(path.getAttribute('d')), length, span:Math.max(length, .001),
        color:path.getAttribute('stroke') || '#000', width:Number(path.getAttribute('stroke-width')) || 1,
        cap:path.getAttribute('stroke-linecap') || 'butt', join:path.getAttribute('stroke-linejoin') || 'miter'};
    });
    const total = paths.reduce((sum, path) => sum + path.span, 0);
    if (!total) throw new Error('No hay trazos para exportar.');
    const hand = $('#drawing-hand');
    if (includeHand && (!hand.complete || !hand.naturalWidth)) throw new Error('No se pudo cargar la imagen de la mano.');
    const handHeight = height * 1.1 * Number($('#hand-size').value) / 100;
    const handWidth = includeHand ? handHeight * hand.naturalWidth / hand.naturalHeight : 0;
    let index = 0, done = 0;
    function stroke(context, item, drawn) {
      context.strokeStyle = item.color; context.lineWidth = item.width;
      context.lineCap = item.cap; context.lineJoin = item.join;
      context.setLineDash(drawn < item.span && item.length ? [item.length, item.length] : []);
      context.lineDashOffset = item.length * (1 - drawn / item.span);
      context.stroke(item.shape); context.setLineDash([]); context.lineDashOffset = 0;
    }
    return {canvas, draw(fraction, colorOpacity = 0) {
      const distance = Math.min(1, Math.max(0, fraction)) * total;
      while (index < paths.length && distance >= done + paths[index].span) {
        const item = paths[index++]; stroke(base, item, item.span); done += item.span;
      }
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, width, height);
      ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, width, height);
      if (colorImage && colorOpacity > 0) {
        ctx.save(); ctx.globalAlpha = Math.max(0, Math.min(1, colorOpacity));
        ctx.drawImage(colorImage, x, y, box.width * scale, box.height * scale); ctx.restore();
      }
      ctx.drawImage(completed, 0, 0);
      const item = paths[index], drawn = item ? Math.max(0, distance - done) : 0;
      if (item && drawn > 0) {
        ctx.save(); ctx.setTransform(scale, 0, 0, scale, x - box.x * scale, y - box.y * scale);
        stroke(ctx, item, drawn); ctx.restore();
        if (includeHand) {
          const point = item.element.getPointAtLength(item.length * drawn / item.span);
          ctx.drawImage(hand, x + (point.x - box.x) * scale - handWidth * .0906,
            y + (point.y - box.y) * scale - handHeight * .0466, handWidth, handHeight);
        }
      }
    }};
  }

  const nextFrame = () => new Promise(resolve => requestAnimationFrame(resolve));
  const asPng = canvas => new Promise((resolve, reject) => canvas.toBlob(blob =>
    blob ? resolve(blob) : reject(new Error('No se pudo crear un fotograma.')), 'image/png'));
  function check(signal) { if (signal.aborted) throw new DOMException('Cancelado', 'AbortError'); }
  function checkGifSnapshot(snapshot) {
    if (snapshot.sequence !== state.sequence || snapshot.revision !== state.revision ||
        snapshot.strokesRevision !== outerRevision || !animationColorIsReady())
      throw new Error('El proyecto cambió durante la exportación. Vuelve a intentarlo.');
  }
  function update(value, message) {
    progress.value = value;
    const milestone = Math.floor(value / 10);
    if (milestone > lastAnnouncedProgress) {
      lastAnnouncedProgress = milestone;
      status.textContent = message;
    }
  }

  function gifFrame(index, count, hasColor) {
    const fadeFrames = hasColor ? 8 : 0, holdFrames = 5;
    const drawingFrames = count - fadeFrames - holdFrames;
    if (index < drawingFrames) return {drawing:(index + 5) / (drawingFrames + 4), color:0};
    if (index < drawingFrames + fadeFrames) return {drawing:1, color:(index - drawingFrames + 1) / fadeFrames};
    return {drawing:1, color:hasColor ? 1 : 0};
  }

  async function loadColorImage(url, signal) {
    if (!url) return null;
    check(signal);
    const image = new Image();
    await new Promise((resolve, reject) => {
      const cleanup = () => signal.removeEventListener('abort', cancel);
      const cancel = () => {cleanup(); image.src = ''; reject(new DOMException('Cancelado', 'AbortError'));};
      image.onload = () => {cleanup(); resolve();};
      image.onerror = () => {cleanup(); reject(new Error('No se pudo cargar la capa de color para el GIF.'));};
      signal.addEventListener('abort', cancel, {once:true});
      image.src = url;
    });
    check(signal);
    return image;
  }

  async function exportGif(render, seconds, signal, hasColor) {
    const outdated = 'El servidor de Studio no tiene la exportación GIF actualizada. Reinícialo y vuelve a intentarlo.';
    let health;
    try { health = await fetch('/api/animation/gif', {signal}); }
    catch (error) {
      if (error.name === 'AbortError') throw error;
      throw new Error('No se pudo conectar con el servidor de Studio.');
    }
    if (health.status === 404) {
      throw new Error(outdated);
    }
    // Earlier backends with the POST endpoint return 405 for this GET; they
    // can still encode GIFs and must not be mistaken for an outdated server.
    if (!health.ok && health.status !== 405) throw new Error('No se pudo conectar con el servicio de exportación GIF.');
    const fps = 10, count = seconds * fps, form = new FormData();
    form.append('fps', fps);
    for (let i = 0; i < count; i++) {
      check(signal); const frame = gifFrame(i, count, hasColor); render.draw(frame.drawing, frame.color);
      form.append('frames', await asPng(render.canvas), `frame-${i}.png`);
      update(Math.round((i + 1) / count * 85), `Preparando fotogramas: ${i + 1} de ${count}`);
      if (i % 4 === 0) await nextFrame();
    }
    check(signal); update(90, 'Creando GIF…');
    const response = await fetch('/api/animation/gif', {method:'POST', body:form, signal});
    if (!response.ok) {
      if (response.status === 404 || response.status === 405) throw new Error(outdated);
      const result = await response.json().catch(() => ({}));
      throw new Error(result.detail || 'No se pudo crear el GIF.');
    }
    return response.blob();
  }

  async function exportMp4(render, seconds, signal) {
    if (mp4Option.disabled) throw new Error('Este navegador no permite exportar MP4.');
    const stream = render.canvas.captureStream(30), chunks = [];
    let recorder;
    try {
      render.draw(0);
      recorder = new MediaRecorder(stream, {mimeType:mp4Type, videoBitsPerSecond:4_000_000});
      const finished = new Promise((resolve, reject) => {
        recorder.ondataavailable = event => {if (event.data.size) chunks.push(event.data);};
        recorder.onerror = event => reject(event.error || new Error('Falló la grabación MP4.'));
        recorder.onstop = () => resolve(new Blob(chunks, {type:'video/mp4'}));
      });
      recorder.start();
      const started = performance.now();
      while (true) {
        check(signal);
        const fraction = Math.min(1, (performance.now() - started) / (seconds * 1000));
        render.draw(fraction); update(Math.round(fraction * 100), `Grabando MP4: ${Math.round(fraction * 100)} %`);
        if (fraction >= 1) break;
        await nextFrame();
      }
      await new Promise(resolve => setTimeout(resolve, 100));
      check(signal); recorder.stop();
      const blob = await finished;
      if (!blob.size) throw new Error('El navegador no produjo un archivo MP4.');
      return blob;
    } finally {
      if (recorder && recorder.state !== 'inactive') recorder.stop();
      stream.getTracks().forEach(track => track.stop());
    }
  }

  $('#open-animation-export').addEventListener('click', () => {
    $('#animation-export-hand').checked = $('#show-hand').checked;
    status.textContent = ''; progress.hidden = true; lastAnnouncedProgress = -1; dialog.showModal();
  });
  function cancel() {if (aborter) {aborter.abort(); status.textContent = 'Cancelando…';} else dialog.close();}
  $('#animation-export-cancel').addEventListener('click', cancel);
  dialog.addEventListener('cancel', event => {event.preventDefault(); cancel();});
  $('#animation-export-start').addEventListener('click', async () => {
    if (aborter) return;
    aborter = new AbortController(); lastAnnouncedProgress = -1;
    const signal = aborter.signal, type = format.value;
    const controls = [format, $('#animation-duration'), $('#animation-resolution'), $('#animation-export-hand'), $('#animation-export-start')];
    controls.forEach(element => element.disabled = true); progress.hidden = false; update(0, 'Preparando animación…');
    let colorSnapshot = null;
    try {
      const snapshot = {sequence:state.sequence, revision:state.revision, strokesRevision:outerRevision};
      if (type === 'gif') colorSnapshot = snapshotAnimationColor();
      const colorImage = colorSnapshot ? await loadColorImage(colorSnapshot.url, signal) : null;
      if (type === 'gif') checkGifSnapshot(snapshot);
      const render = renderer(Number($('#animation-resolution').value), $('#animation-export-hand').checked, colorImage);
      const seconds = Number($('#animation-duration').value);
      const blob = type === 'gif' ? await exportGif(render, seconds, signal, Boolean(colorImage)) : await exportMp4(render, seconds, signal);
      check(signal); if (type === 'gif') checkGifSnapshot(snapshot);
      const url = URL.createObjectURL(blob);
      download(url, `${state.packageName}-animacion.${type}`);
      setTimeout(() => URL.revokeObjectURL(url), 60000);
      dialog.close(); toast(`Animación ${type.toUpperCase()} descargada.`);
    } catch (error) {
      if (error.name === 'AbortError') {dialog.close(); toast('Exportación cancelada.');}
      else status.textContent = error.message || 'No se pudo exportar la animación.';
    } finally {
      if (colorSnapshot) colorSnapshot.release();
      controls.forEach(element => element.disabled = false); aborter = null; progress.hidden = true;
    }
  });
})();

/* Original character illustrations, with separately drawn movement arrows. */
(function (global) {
  'use strict';
  const DATA = global.TKD_ILLUSTRATION_DATA || {};
  // Teachers share the movement descriptions. Artwork and hashes are per teacher.
  const CAT = global.TKD_CAT_ILLUSTRATIONS || {};
  function hasPose(t, teacherId) {
    return !!(teacherId === 'cat' ? CAT : DATA)[t.id || t];
  }
  const esc = value => String(value == null ? '' : value).replace(/[&<>"']/g,
    c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  // Match the backdrop to the full frame without cropping or stretching the pose.
  // Compute a low-resolution alpha mask. Keep the original WebP and the
  // vector arrows separate so a failed mask cannot hide the technique.
  const masks = new Map();
  function figureMask(image) {
    const w = 512, h = 768, n = w * h;
    const canvas = document.createElement('canvas');
    canvas.width = w; canvas.height = h;
    const ctx = canvas.getContext('2d', {willReadFrequently:true});
    ctx.drawImage(image, 0, 0, w, h);
    const rgb = ctx.getImageData(0, 0, w, h).data;

    // Sample both sides separately. Studio lighting varies across the backdrop.
    function sample(side) {
      const channels = [[], [], []];
      for (let y=5; y<h; y+=6) {
        for (let c=0; c<3; c++) channels[c].push(rgb[4*(y*w+side) + c]);
      }
      return channels.map(values => values.sort((a,b)=>a-b)[values.length>>1]);
    }
    const left = sample(6), right = sample(w-7);
    const distance = new Uint8Array(n), candidate = new Uint8Array(n);
    for (let x=0; x<w; x++) {
      const [r,g,b] = left.map((v,c) => v + (right[c]-v)*x/(w-1));
      for (let y=0, i=x; y<h; y++,i+=w) {
        const dr = rgb[4*i]-r, dg = rgb[4*i+1]-g, db = rgb[4*i+2]-b;
        const d = Math.max(Math.abs(dr), Math.abs(dg), Math.abs(db)*.8, Math.abs(dr-dg), Math.abs(dg-db));
        distance[i] = Math.min(255, d);
        const edge = Math.min(x,w-1-x,y,h-1-y);
        if (d < 7 || (edge < 11 && d < 26-1.6*edge)) candidate[i] = 1;
      }
    }

    // Only remove continuous fields of the studio color, including open gaps
    // between limbs. Keep isolated highlights and seams on the white dobok.
    const queue = new Int32Array(n), background = new Uint8Array(n);
    for (let i=0; i<n; i++) {
      if (!candidate[i]) continue;
      let end=1;
      queue[0]=i; candidate[i]=0;
      for (let j=0; j<end; j++) {
        const p=queue[j];
        if (p%w && candidate[p-1]) { candidate[p-1]=0; queue[end++]=p-1; }
        if (p%w<w-1 && candidate[p+1]) { candidate[p+1]=0; queue[end++]=p+1; }
        if (p>=w && candidate[p-w]) { candidate[p-w]=0; queue[end++]=p-w; }
        if (p<n-w && candidate[p+w]) { candidate[p+w]=0; queue[end++]=p+w; }
      }
      if (end>560) for (let j=0; j<end; j++) background[queue[j]]=1;
    }
    // Estimate the floor by column, below the feet. This keeps the soft
    // shadow while protecting light trouser cuffs on staggered stances.
    const floor = new Float32Array(w).fill(h*.76);
    for (let y=h-1; y>h*.76; y--) {
      for (let x=0; x<w; x++) {
        const i = 4*(y*w+x);
        if (floor[x]<y && rgb[i]-rgb[i+1]>45 && rgb[i+1]<180) floor[x]=y;
      }
    }
    for (let x=1; x<w; x++) floor[x]=Math.max(floor[x],floor[x-1]-2);
    for (let x=w-2; x>=0; x--) floor[x]=Math.max(floor[x],floor[x+1]-2);

    const alpha = ctx.createImageData(w,h);
    for (let i=0; i<n; i++) {
      if (background[i]) continue;
      const near = background[i-1] || background[i+1] || background[i-w] || background[i+w];
      const fade = Math.max(0, Math.min(1, (Math.floor(i/w)-floor[i%w]+24)/24));
      const edge = near ? Math.min(255, (distance[i]-5)*18) : 255;
      const opacity = edge + (Math.min(255, (distance[i]-6)*10)-edge)*fade;
      alpha.data[4*i] = alpha.data[4*i+1] = alpha.data[4*i+2] = 255;
      alpha.data[4*i+3] = opacity;
    }
    ctx.putImageData(alpha,0,0);
    return canvas;
  }

  // The selector can reopen while WebView is replacing the settings dialog.
  // Bake each portrait into one bitmap, without waiting for a second SVG
  // image load or a repaint of the unselected button. Keep the top square.
  async function makePortrait(t,teacherId) {
    const source = new Image();
    source.alt = '';
    source.src = getDetails(t,teacherId).image;
    try {
      await source.decode();
      const mask = figureMask(source);
      const canvas = document.createElement('canvas');
      const size = canvas.width = canvas.height = source.naturalWidth;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(source,0,0);
      ctx.globalCompositeOperation = 'destination-in';
      ctx.drawImage(mask,0,0,size,size*1.5);
      canvas.dataset.ready = 'true';
      return canvas;
    } catch (_) {
      // Keep the original visible even without canvas pixel access.
      return source;
    }
  }

  // Keep only small masks, never full-size canvases from previous cards.
  // Three entries cover the current pose, the previous pose and a preload.
  function maskFor(image) {
    const src = image.getAttribute('src');
    if (masks.has(src)) return masks.get(src);
    const mask = figureMask(image);
    if (masks.size >= 3) masks.delete(masks.keys().next().value);
    masks.set(src, mask);
    return mask;
  }

  function preload(t, teacherId) {
    const d = getDetails(t,teacherId);
    if (!d || masks.has(d.image)) return;
    const image = new Image();
    image.src = d.image;
    if (image.decode) image.decode().then(() => maskFor(image)).catch(() => {});
  }

  async function prepareFigure(id) {
    // All four screens insert the frame in the same turn that calls render().
    await Promise.resolve();
    const svg = document.getElementById(id);
    if (!svg) return;
    const frame = svg.parentElement;
    const image = frame.querySelector('.pose-original');
    try {
      // The HTML image paints independently, even if decode or mask processing
      // stalls. Only attach the finished white-background layer, below the SVG.
      await image.decode();
      if (!frame.isConnected) return;
      const mask = maskFor(image);
      const canvas = document.createElement('canvas');
      canvas.className = 'pose-composite';
      canvas.setAttribute('aria-hidden', 'true');
      canvas.width = image.naturalWidth;
      canvas.height = image.naturalHeight;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(image, 0, 0);
      ctx.globalCompositeOperation = 'destination-in';
      ctx.drawImage(mask, 0, 0, canvas.width, canvas.height);
      ctx.globalCompositeOperation = 'destination-over';
      ctx.fillStyle = '#fff';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      frame.insertBefore(canvas, svg);
      svg.dataset.ready = 'true';
    } catch (_) {
      // No DOM mutation is required for the unmasked image to remain visible.
      svg.dataset.ready = 'original';
    }
  }

  const arrowColors = {action:'#c8482c', rotation:'#bd7338', support:'#2d7767', backfist:'#2155e4'};
  let serial = 0;
  function getDetails(t, teacherId = 'bear') {
    const id = t.id || t, base = DATA[id];
    if (!base) return null;
    if (teacherId === 'cat') return CAT[id] ? {...base, ...CAT[id]} : null;
    return base;
  }
  function render(t, options = {}) {
    const teacherId = options.teacherId === 'cat' ? 'cat' : 'bear';
    const d = getDetails(t, teacherId);
    if (!d) return '';
    const id = 'pose-' + esc(t.id || t) + '-' + (++serial);
    prepareFigure(id);
    const paths = (d.arrows || []).filter(p => p && typeof p.d === 'string');
    const arrows = paths.map(p => {
      const kind = Object.prototype.hasOwnProperty.call(arrowColors, p.kind) ? p.kind : 'action';
      return '<path d="' + esc(p.d) + '" fill="none" stroke="' + arrowColors[kind] + '" stroke-width="0.85" stroke-linecap="round" stroke-linejoin="round" marker-end="url(#' + id + '-' + kind + ')"/>';
    }).join('');
    const steps = paths.map(p => {
      const step = /^([1-9])\s*[·.\-]/.exec(p.label || '');
      const start = /^\s*M\s*([\d.\-]+)[ ,]+([\d.\-]+)/i.exec(p.d);
      if (!step || !start) return '';
      const x = Number(start[1]), y = Number(start[2]) * 1.5;
      return '<g transform="translate(' + x + ' ' + y + ')" aria-label="' + esc(p.label) + '"><circle r="3.2" fill="#fffdf8" stroke="#c8482c" stroke-width="0.55"/><text x="0" y="0.15" text-anchor="middle" dominant-baseline="central" fill="#a93b25" font-family="sans-serif" font-size="4.2" font-weight="700">' + step[1] + '</text></g>';
    }).join('');
    return '<div class="pose-frame"><img class="pose-original" alt="" src="' + esc(d.image) + '" draggable="false">' +
      '<svg class="technique-illustration" id="' + id + '" viewBox="0 0 100 150" data-teacher-id="' + teacherId + '" role="img" aria-labelledby="' + id + '-title" aria-describedby="' + id + '-description" data-technique="' + esc(t.id || t) + '" xmlns="http://www.w3.org/2000/svg">' +
      '<title id="' + id + '-title">Posición final · ' + esc(t.name || d.name) + '</title><desc id="' + id + '-description">' + esc(d.finalPoseEs || d.description) + '</desc>' +
      '<defs>' + Object.entries(arrowColors).map(([kind,color]) => '<marker id="' + id + '-' + kind + '" markerWidth="4" markerHeight="4" refX="3.4" refY="2" orient="auto" markerUnits="strokeWidth"><path d="M0 0L4 2L0 4L1 2Z" fill="' + color + '"/></marker>').join('') + '</defs>' +
      '<g class="motion-arrows"' + (options.showArrows === false ? ' style="display:none"' : '') + '><g transform="scale(1 1.5)">' + arrows + '</g>' + steps + '</g></svg></div>';
  }
  global.TKD_ILLUSTRATIONS = {getDetails, render, preload, makePortrait, hasPose, data: DATA};
})(window);

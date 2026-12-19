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
  // Compute a low-resolution SVG alpha mask. The WebP keeps its original resolution,
  // and the motion paths stay outside the mask in the very same SVG coordinates.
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

  // Local blob URLs keep generated masks inside the WebView, offline. Reuse
  // recent masks for zoom, details and going back in the review.
  async function makeUrl(src) {
    const source = new Image();
    source.src = src;
    await source.decode();
    const canvas = figureMask(source);
    const blob = await new Promise((resolve,reject) => {
      canvas.toBlob(blob => blob ? resolve(blob) : reject(new Error('Mask unavailable')), 'image/png');
    });
    return URL.createObjectURL(blob);
  }

  function maskUrl(src) {
    if (masks.has(src)) return masks.get(src);
    if (masks.size >= 12) {
      const oldest = masks.keys().next().value;
      masks.get(oldest).then(url => URL.revokeObjectURL(url), () => {});
      masks.delete(oldest);
    }
    const pending = makeUrl(src);
    masks.set(src,pending);
    pending.catch(() => { if (masks.get(src) === pending) masks.delete(src); });
    return pending;
  }

  // Prepare during the question to avoid a visible delay when revealing the answer.
  function preload(t, teacherId) {
    const d = getDetails(t,teacherId);
    if (d) maskUrl(d.image);
  }

  async function prepareFigure(id,src) {
    // All four screens insert the SVG in the same turn that calls render().
    await Promise.resolve();
    const svg = document.getElementById(id);
    if (!svg) return;
    try {
      const url = await maskUrl(src);
      if (!svg.isConnected) return;
      const image = svg.querySelector(':scope > image');
      const mask = document.createElementNS(svg.namespaceURI, 'mask');
      mask.id = id + '-mask';
      mask.style.maskType = 'alpha';
      mask.setAttribute('maskUnits', 'userSpaceOnUse');
      mask.setAttribute('x', '0');
      mask.setAttribute('y', '0');
      mask.setAttribute('width', '100');
      mask.setAttribute('height', '150');
      const layer = document.createElementNS(svg.namespaceURI,'image');
      layer.setAttribute('width','100');
      layer.setAttribute('height','150');
      mask.appendChild(layer);
      svg.querySelector('defs').appendChild(mask);
      layer.onload = () => {
        image.setAttribute('mask', 'url(#' + mask.id + ')');
        svg.dataset.ready = 'true';
      };
      layer.onerror = () => { svg.dataset.ready = 'original'; };
      layer.setAttribute('href',url);
    } catch (_) {
      // If the browser prohibits pixel access, keep the full original visible.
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
    prepareFigure(id,d.image);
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
    return '<svg class="technique-illustration" id="' + id + '" viewBox="0 0 100 150" data-teacher-id="' + teacherId + '" role="img" aria-labelledby="' + id + '-title" aria-describedby="' + id + '-description" data-technique="' + esc(t.id || t) + '" xmlns="http://www.w3.org/2000/svg">' +
      '<title id="' + id + '-title">Posición final · ' + esc(t.name || d.name) + '</title><desc id="' + id + '-description">' + esc(d.finalPoseEs || d.description) + '</desc>' +
      '<defs>' + Object.entries(arrowColors).map(([kind,color]) => '<marker id="' + id + '-' + kind + '" markerWidth="4" markerHeight="4" refX="3.4" refY="2" orient="auto" markerUnits="strokeWidth"><path d="M0 0L4 2L0 4L1 2Z" fill="' + color + '"/></marker>').join('') + '</defs>' +
      '<image href="' + esc(d.image) + '" x="0" y="0" width="100" height="150" preserveAspectRatio="xMidYMid meet"/>' +
      '<g class="motion-arrows"' + (options.showArrows === false ? ' style="display:none"' : '') + '><g transform="scale(1 1.5)">' + arrows + '</g>' + steps + '</g></svg>';
  }
  global.TKD_ILLUSTRATIONS = {getDetails, render, preload, makePortrait, hasPose, data: DATA};
})(window);

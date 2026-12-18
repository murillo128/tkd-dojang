/* Original character illustrations, with separately drawn movement arrows. */
(function (global) {
  'use strict';
  const DATA = global.TKD_ILLUSTRATION_DATA || {};
  const esc = value => String(value == null ? '' : value).replace(/[&<>"']/g,
    c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  let serial = 0;
  function getDetails(t) { return DATA[t.id || t] || null; }
  function render(t, options = {}) {
    const d = getDetails(t);
    if (!d) return '';
    const id = 'pose-' + esc(t.id || t) + '-' + (++serial);
    const paths = (d.arrows || []).filter(p => p && typeof p.d === 'string');
    const arrows = paths.map(p => {
      const color = p.kind === 'support' ? '#2d7767' : p.kind === 'rotation' ? '#bd7338' : '#c8482c';
      return '<path d="' + esc(p.d) + '" fill="none" stroke="' + color + '" stroke-width="0.85" stroke-linecap="round" stroke-linejoin="round" marker-end="url(#' + id + '-' + (p.kind || 'action') + ')"/>';
    }).join('');
    const steps = paths.map(p => {
      const step = /^([1-9])\s*[·.\-]/.exec(p.label || '');
      const start = /^\s*M\s*([\d.\-]+)[ ,]+([\d.\-]+)/i.exec(p.d);
      if (!step || !start) return '';
      const x = Number(start[1]), y = Number(start[2]) * 1.5;
      return '<g transform="translate(' + x + ' ' + y + ')" aria-label="' + esc(p.label) + '"><circle r="3.2" fill="#fffdf8" stroke="#c8482c" stroke-width="0.55"/><text x="0" y="0.15" text-anchor="middle" dominant-baseline="central" fill="#a93b25" font-family="sans-serif" font-size="4.2" font-weight="700">' + step[1] + '</text></g>';
    }).join('');
    return '<svg class="technique-illustration" viewBox="0 0 100 150" role="img" aria-labelledby="' + id + '-title" aria-describedby="' + id + '-description" data-technique="' + esc(t.id || t) + '" xmlns="http://www.w3.org/2000/svg">' +
      '<title id="' + id + '-title">Posición final · ' + esc(t.name || d.name) + '</title><desc id="' + id + '-description">' + esc(d.finalPoseEs || d.description) + '</desc>' +
      '<defs>' + [['action','#c8482c'],['rotation','#bd7338'],['support','#2d7767']].map(([kind,color]) => '<marker id="' + id + '-' + kind + '" markerWidth="4" markerHeight="4" refX="3.4" refY="2" orient="auto" markerUnits="strokeWidth"><path d="M0 0L4 2L0 4L1 2Z" fill="' + color + '"/></marker>').join('') + '</defs>' +
      '<image href="' + esc(d.image) + '" x="0" y="0" width="100" height="150" preserveAspectRatio="xMidYMid meet"/>' +
      '<g class="motion-arrows"' + (options.showArrows === false ? ' style="display:none"' : '') + '><g transform="scale(1 1.5)">' + arrows + '</g>' + steps + '</g></svg>';
  }
  global.TKD_ILLUSTRATIONS = {getDetails, render, data: DATA};
})(window);

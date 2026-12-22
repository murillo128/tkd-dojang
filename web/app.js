(function () {
  'use strict';
  const DATA = window.TKD_DATA;
  const DIAGRAMS = window.TKD_DIAGRAMS;
  const ILLUSTRATIONS = window.TKD_ILLUSTRATIONS;
  const app = document.getElementById('app');
  const modalRoot = document.getElementById('modal-root');
  const KEY = 'dojang3.';
  const APP_VERSION = '1.4.6';
  const TEACHERS = [
    {id:'bear', title:'Maestro', short:'Gomi'},
    {id:'cat', title:'Maestra', short:'Nabi'}
  ].map(item => ({...item, name:item.title + ' ' + item.short}));
  const PORTRAIT_POSE = 'pos-05';
  const DEFAULT_DELAY = 5, MAX_DELAY = 60;
  const DELAY_PRESETS = [3,5,8,10,0];
  function validDelay(value) { return Number.isInteger(value) && value >= 0 && value <= MAX_DELAY; }
  const allIds = new Set(DATA.techniques.map(t => t.id));
  const byId = Object.fromEntries(DATA.techniques.map(t => [t.id, t]));
  const byCategory = Object.fromEntries(DATA.categories.map(c => [c.id, c]));
  const categories = DATA.categories.map(c => c.id);
  const escape = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const paths = {
    arrow:'M5 12h14M13 6l6 6-6 6', back:'M19 12H5M11 6l-6 6 6 6', check:'m5 12 4 4L19 6', close:'m6 6 12 12M18 6 6 18',
    settings:'M9 3h6l1 3 3 1 2 5-2 5-3 1-1 3H9l-1-3-3-1-2-5 2-5 3-1 1-3M15.5 12a3.5 3.5 0 1 1-7 0 3.5 3.5 0 0 1 7 0',
    book:'M12 5c-3-2-6-2-9-1v15c3-1 6-1 9 1 3-2 6-2 9-1V4c-3-1-6-1-9 1v15', info:'M12 10v7M12 7h.01M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0',
    clock:'M12 7v5l3 2M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0', shuffle:'M3 6h3c6 0 6 12 12 12h3M17 14l4 4-4 4M3 18h3c2 0 3-1 4-3M14 9c1-2 2-3 4-3h3M17 2l4 4-4 4',
    repeat:'m19 4 3 3-3 3M22 7H7a4 4 0 0 0-4 4M5 20l-3-3 3-3M2 17h15a4 4 0 0 0 4-4', pause:'M8 5v14M16 5v14', play:'m9 5 11 7-11 7V5',
    search:'M21 21l-5-5M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0', chevron:'m9 5 7 7-7 7', spark:'m12 3 2 6 6 3-6 2-2 7-2-7-7-2 7-3 2-6',
    hand:'M9 12V4a2 2 0 0 1 4 0v7M13 8h2a2 2 0 0 1 2 2h2a2 2 0 0 1 2 2v3c0 4-3 6-6 6h-3c-2 0-3-2-4-3l-4-5c-1-2 1-4 3-2l2 2',
    posiciones:'M14 4a2 2 0 1 1-4 0 2 2 0 0 1 4 0M12 8v7M8 9l4 1 4-1M12 15l-5 6M12 15l5 6',
    defensas:'M12 2 3 6v6c0 5 9 10 9 10s9-5 9-10V6l-9-4M7 12l3 3 7-7',
    ataques:'M4 13h8l3-4 6 1-3 5-5 1-5 5M8 3l2 3M17 2l-1 3M22 4l-2 2M4 17l-2 3',
    pum:'M13 4a2 2 0 1 1-4 0 2 2 0 0 1 4 0M11 8l2 6M11 9 5 7M11 9l6-3M13 14l-6 7M13 14l7 3M17 17l3 4',
    trophy:'M8 3h8v8a4 4 0 0 1-8 0V3M8 5H3v4a4 4 0 0 0 5 4M16 5h5v4a4 4 0 0 1-5 4M12 15v6M7 21h10',
    lock:'M6 10h12a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1v-9a1 1 0 0 1 1-1M8 10V7a4 4 0 0 1 8 0v3M12 14v3',
    copy:'M9 8h11v13H9V8M15 8V3H4v13h5'
  };
  function icon(name, cls = '') { return '<svg class="icon '+cls+'" viewBox="0 0 24 24" aria-hidden="true"><path d="'+(paths[name] || paths.spark)+'"/></svg>'; }
  function read(key, fallback) { try { const v = JSON.parse(localStorage.getItem(KEY+key)); return v == null ? fallback : v; } catch (_) { return fallback; } }
  let storageWarning = false;
  function write(key, value) { try { if (value == null) localStorage.removeItem(KEY+key); else localStorage.setItem(KEY+key, JSON.stringify(value)); return true; } catch (_) { if(!storageWarning){ storageWarning=true; toast('No se puede guardar el progreso en este dispositivo.'); } return false; } }
  const savedPrefs = read('settings', {});
  const prefs = {
    grade: [1,2,3].includes(savedPrefs.grade) ? savedPrefs.grade : 3,
    categories: Array.isArray(savedPrefs.categories) ? savedPrefs.categories.filter(c => categories.includes(c)) : categories.slice(),
    delay: validDelay(savedPrefs.delay) ? savedPrefs.delay : DEFAULT_DELAY,
    arrows: savedPrefs.arrows !== false
  };
  let progress = read('progress', {});
  if (!progress || typeof progress !== 'object' || Array.isArray(progress)) progress = {};
  let screen = 'home';
  let session = null;
  let savedSession = validSession(read('session', null));
  let timer = null, revealTimer = null, deadline = 0;
  let manualPause = false, backgroundPause = false;
  let modalKind = null, lastModalFocus = null, detailId = null, sourceReturnId = null;
  let privacyReturn = null;
  let catalogFilter = 'all', searchQuery = '', homeListOffset = 0;
  let completed = null, toastTimer = null;
  let debugReview = null;
  const savedTeacher = read('teacher', null);
  let teacher = TEACHERS.find(item => item.id === savedTeacher);
  let candidate = teacher || TEACHERS[0];

  function validSession(s) {
    if (!s || !Array.isArray(s.deck) || !s.deck.length || s.deck.some(id => !allIds.has(id)) || !Number.isInteger(s.index) || s.index < 0 || s.index >= s.deck.length) return null;
    s.answers = Array.isArray(s.answers) ? s.answers.filter(x => x && allIds.has(x.id) && typeof x.known === 'boolean') : [];
    s.delay = validDelay(s.delay) ? s.delay : DEFAULT_DELAY;
    const fullDelay = s.delay * 1000;
    s.remainingMs = Number.isFinite(s.remainingMs) ? Math.min(fullDelay, Math.max(0,s.remainingMs)) : fullDelay;
    s.revealed = !!s.revealed;
    return s;
  }
  function filteredTechniques() { return DATA.techniques.filter(t => t.dan <= prefs.grade && prefs.categories.includes(t.category)); }
  function isReview(t) { return progress[t.id] && progress[t.id].status === 'review'; }
  function reviewCount() { return filteredTechniques().filter(isReview).length; }
  function gradeLabel(n) { return n === 3 ? '3.er dan' : n+'.º dan'; }
  function badge(t) { return '<span class="grade-badge">'+gradeLabel(t.dan)+'</span>'; }
  function details(t) {
    const illustrated = ILLUSTRATIONS && ILLUSTRATIONS.getDetails(t,teacher.id);
    if (illustrated) return illustrated;
    if (DIAGRAMS && typeof DIAGRAMS.getDetails === 'function') return DIAGRAMS.getDetails(t) || {};
    return DIAGRAMS && DIAGRAMS.details ? (DIAGRAMS.details[t.id] || DIAGRAMS.details[t.name] || {}) : {};
  }
  function svgFor(t) {
    if (ILLUSTRATIONS && ILLUSTRATIONS.getDetails(t,teacher.id)) return ILLUSTRATIONS.render(t, {showArrows:prefs.arrows,teacherId:teacher.id});
    return DIAGRAMS && typeof DIAGRAMS.render === 'function' ? DIAGRAMS.render(t) : '';
  }
  function artworkControls(t) {
    if (!ILLUSTRATIONS || !ILLUSTRATIONS.getDetails(t,teacher.id)) return '';
    const hasArrows=(ILLUSTRATIONS.getDetails(t,teacher.id).arrows||[]).length>0;
    return '<div class="artwork-controls">'+(hasArrows?'<button data-action="toggle-arrows" aria-pressed="'+prefs.arrows+'">'+icon('repeat')+'Flechas</button>':'')+'<button data-action="zoom-illustration" data-id="'+t.id+'">'+icon('search')+'Ampliar postura</button></div>';
  }
  function toggleArrows() {
    prefs.arrows=!prefs.arrows;savePrefs();
    document.querySelectorAll('.motion-arrows').forEach(el=>{el.style.display=prefs.arrows?'':'none';});
    document.querySelectorAll('[data-action="toggle-arrows"]').forEach(el=>el.setAttribute('aria-pressed',String(prefs.arrows)));
  }
  function showIllustration(id) {
    const t=byId[id];if(!t)return;
    openModal('illustration',t.name,'<div class="source-page-tools"><button data-action="zoom-source">Ampliar / reducir</button><button data-action="detail" data-id="'+id+'">Claves de la técnica</button></div><div class="source-zoom illustration-zoom">'+svgFor(t)+'</div><p class="source-small">Al ampliar, desliza para observar manos, pies y articulaciones.</p>');
  }
  function toast(message) { const el=document.getElementById('toast'); clearTimeout(toastTimer);el.textContent=message;el.classList.add('visible');toastTimer=setTimeout(()=>el.classList.remove('visible'),2700); }
  function savePrefs() { write('settings', prefs); }
  function delayLabel(value) { return value ? value + ' s' : 'al tocar'; }
  function delayNote() {
    return 'Para nuevas prácticas.' + (savedSession ? ' La guardada mantiene ' + delayLabel(savedSession.delay) + '.' : ' También puedes tocar para ver antes.');
  }
  function delayControls(place) {
    const id = place + '-delay-seconds';
    return '<section class="timing-panel" data-delay-panel aria-labelledby="'+place+'-delay-title"><div class="timing-head"><div class="timing-label">'+icon('clock')+'<div><h2 id="'+place+'-delay-title">Tiempo para pensar</h2><span class="timing-range">De 1 a 60 s</span></div></div><label class="timing-number" for="'+id+'"><span class="sr-only">Segundos de espera, de 1 a 60</span><input id="'+id+'" data-delay-input type="number" min="1" max="60" step="1" inputmode="numeric" autocomplete="off" placeholder="—" value="'+(prefs.delay || '')+'" aria-invalid="false" aria-describedby="'+place+'-delay-note '+place+'-delay-error"><span aria-hidden="true">s</span></label></div><div class="timing-options" role="group" aria-label="Tiempos de revelado">'+DELAY_PRESETS.map(n=>'<button data-action="delay" data-delay="'+n+'" aria-pressed="'+(prefs.delay===n)+'">'+(n?n+' s':'Al tocar')+'</button>').join('')+'</div><p class="timing-note" id="'+place+'-delay-note" data-delay-note>'+escape(delayNote())+'</p><p class="timing-error" id="'+place+'-delay-error" data-delay-error role="status" hidden>Escribe un entero de 1 a 60, o elige «Al tocar».</p></section>';
  }
  function markDelayError(input, invalid) {
    input.setAttribute('aria-invalid', String(invalid));
    input.closest('[data-delay-panel]').querySelector('[data-delay-error]').hidden = !invalid;
  }
  function setDelay(value, editingInput) {
    if (!validDelay(value)) return;
    prefs.delay = value; savePrefs();
    document.querySelectorAll('[data-delay-panel]').forEach(panel => {
      panel.querySelectorAll('[data-action="delay"]').forEach(button => button.setAttribute('aria-pressed', String(Number(button.dataset.delay) === value)));
      const input = panel.querySelector('[data-delay-input]');
      if (input !== editingInput) input.value = value || '';
      markDelayError(input, false);
      panel.querySelector('[data-delay-note]').textContent = delayNote();
    });
    const note = document.querySelector('.dock-note');
    if (note) note.textContent = practiceNote();
  }
  function editDelay(input, finished = false) {
    const value = Number(input.value);
    const valid = input.value.trim() !== '' && Number.isInteger(value) && value >= 1 && value <= MAX_DELAY;
    if (valid) setDelay(value, finished ? null : input);
    else markDelayError(input, true);
  }
  function saveSession() { if (session) { write('session', session); savedSession=JSON.parse(JSON.stringify(session)); } }
  function stopTimer(preserve = true) {
    if (preserve && deadline && session && !session.revealed) session.remainingMs=Math.max(0,deadline-performance.now());
    clearInterval(timer); clearTimeout(revealTimer); timer=null;revealTimer=null;deadline=0;
  }
  function updateTimer() {
    if (!session || session.revealed) return;
    const remaining = Math.max(0, deadline-performance.now());
    const n=document.getElementById('timer-number'), ring=document.getElementById('timer-line');
    if(n) n.textContent=String(Math.ceil(remaining/1000));
    if(ring) ring.style.strokeDashoffset=String(352*(1-remaining/(session.delay*1000||5000)));
  }
  function armTimer() {
    stopTimer(false);
    if (!session || session.revealed || !session.delay || screen!=='practice' || manualPause || backgroundPause || modalKind) return;
    if (session.remainingMs<=0) { reveal(); return; }
    deadline=performance.now()+session.remainingMs;
    updateTimer();
    timer=setInterval(updateTimer,70);
    revealTimer=setTimeout(reveal,session.remainingMs);
  }
  function shuffle(items) {
    const a=items.slice();
    for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}
    return a;
  }
  const portraits = new Map();
  function portrait(item) {
    return `<span class="teacher-portrait" data-portrait="${item.id}" aria-hidden="true"></span>`;
  }
  function showPortraits(root) {
    // Warm both portraits on entering Settings, before the chooser opens.
    for (const {id} of TEACHERS) {
      if (!portraits.has(id)) portraits.set(id, ILLUSTRATIONS.makePortrait(PORTRAIT_POSE,id));
      const slot = root.querySelector(`[data-portrait="${id}"]`);
      if (!slot) continue;
      portraits.get(id).then(image => {
        if (!slot.isConnected) return;
        image.dataset.teacherId = id;
        image.dataset.technique = PORTRAIT_POSE;
        slot.appendChild(image);
      });
    }
  }
  function teacherCard(item) {
    const count = DATA.techniques.filter(t => ILLUSTRATIONS.hasPose(t,item.id)).length;
    return `<button class="teacher-card" data-action="pick-teacher" data-teacher-id="${item.id}"
        aria-pressed="${item.id===candidate.id}">
      <span class="teacher-scene" aria-hidden="true">
        <span class="teacher-sun"></span>
        <svg viewBox="0 0 360 110" preserveAspectRatio="none">
          <path fill="currentColor" opacity=".10" d="M0 22L17 38 29 34 62 68 111 33 155 63 176 52 201 78 222 72 273 94 310 76 331 82 360 53V110H0Z"/>
          <path fill="currentColor" opacity=".13" d="M0 51L14 56 41 83 63 71 111 100 141 88 199 108 262 103 306 91 318 96 360 75V110H0Z"/>
        </svg>
      </span>
      ${portrait(item)}
      <span class="teacher-copy"><small>${item.title}</small><strong>${item.short}</strong>
        <span>${count} técnicas</span>
      </span>
      <span class="teacher-check">${icon('check')}</span>
    </button>`;
  }
  function pickTeacher(item) {
    if (!item) return;
    candidate = item;
    app.querySelectorAll('.teacher-card').forEach(button => {
      button.setAttribute('aria-pressed',String(button.dataset.teacherId===item.id));
    });
    app.querySelector('.teacher-confirm span').textContent = teacher ? 'Guardar elección' : 'Continuar con ' + item.short;
  }
  function openTeacherChooser() {
    if (modalKind) closeModal();
    screen='teacher';
    candidate = teacher || TEACHERS[0];
    app.innerHTML = `<main class="teacher-chooser">
      <div class="teacher-inner">
        <header class="teacher-top">
          ${teacher?'<button class="icon-btn" data-action="cancel-teacher" aria-label="Volver a Ajustes">'+icon('back')+'</button>':''}
          <div class="brand"><img src="brand.svg" alt=""><span>DOJANG</span></div>
          ${teacher ? '' : '<button class="icon-btn privacy-shortcut" data-action="privacy" aria-label="Política de privacidad">'+icon('lock')+'</button>'}
        </header>
        <h1 id="teacher-title">¿Quién será<br><em>tu maestro?</em></h1>
        <section class="teacher-choices" role="group" aria-labelledby="teacher-title">
          ${TEACHERS.map(teacherCard).join('')}
        </section>
        <footer>
          <p class="teacher-hint">Puedes cambiar de maestro en Ajustes sin perder tu progreso.</p>
          <button class="primary-btn teacher-confirm" data-action="confirm-teacher"><span></span>${icon('arrow')}</button>
        </footer>
      </div>
    </main>`;
    showPortraits(app);
    pickTeacher(candidate);
  }
  function finishTeacherChoice(save) {
    const editing = !!teacher;
    if (save) {
      teacher = candidate;
      write('teacher',teacher.id);
      setupReview();
    }
    if (!teacher) return;
    renderHome();
    if (editing) openSettings();
  }
  function teacherSetting() {
    return `<section class="teacher-setting">
      <button data-action="change-teacher" aria-label="Cambiar de maestro. ${teacher.name}">
        ${portrait(teacher)}
        <span><small>Tu elección</small><strong>${teacher.name}</strong></span>
        <b>Cambiar</b>${icon('chevron')}
      </button>
    </section>`;
  }
  function renderHome() {
    stopTimer();screen='home';manualPause=false;
    const resume = savedSession ? `
      <button class="resume-banner" data-action="resume">
        ${icon('play')}<strong>Continúa tu práctica</strong>
        <span>${savedSession.index} de ${savedSession.deck.length}</span>${icon('arrow')}
      </button>` : '';
    app.innerHTML = `
      <main class="shell home">
        <section class="hero">
          <svg class="taegeuk" aria-hidden="true" viewBox="-80 -80 160 160" fill="none">
            <g stroke="currentColor"><circle r="77"/><circle r="69"/><circle r="61"/></g>
            <g transform="rotate(32)">
              <circle r="52" fill="#436789"/>
              <path d="M-52 0a52 52 0 0 1 104 0a26 26 0 0 0-52 0a26 26 0 0 1-52 0" fill="#d97857"/>
            </g>
          </svg>
          <header class="topbar">
            <div class="brand"><img src="brand.svg" alt=""><div><span>DOJANG</span><small>ESTUDIO · TAEKWONDO</small></div></div>
            <div class="top-actions">
              <button class="icon-btn" data-action="about" aria-label="Información del programa">${icon('info')}</button>
              <button class="icon-btn" data-action="settings" aria-label="Ajustes">${icon('settings')}</button>
            </div>
          </header>
          <div class="hero-content">
            <h1>Prepara tu <em></em></h1>
            <div class="hero-footer">
              <span class="hero-stat">${icon('book')}<strong></strong> técnicas</span>
              <span class="hero-stat">${icon('check')}<strong></strong> practicadas</span>
            </div>
          </div>
        </section>
        <section class="grade-panel">
          ${resume}
          <div class="grade-heading"><h2 class="grade-label eyebrow">Grado del examen</h2><span class="scope-note" id="grade-scope">Incluye grados anteriores</span></div>
          <div class="grade-control" role="group" aria-label="Grado máximo" aria-describedby="grade-scope">
            ${[1,2,3].map(n=>`<button data-action="grade" data-grade="${n}">${n}.º DAN</button>`).join('')}
          </div>
        </section>
        <section class="groups-panel" aria-labelledby="groups-title">
          <div class="section-head">
            <h2 class="section-title" id="groups-title">¿Qué practicamos?</h2>
            <button class="text-button" data-action="select-all"></button>
          </div>
          <div class="category-list" role="group" aria-labelledby="groups-title">
            ${DATA.categories.map(c=>`
              <button class="category-card" data-action="category" data-category="${c.id}">
                <span class="category-icon">${icon(c.id)}</span>
                <span class="category-label"><strong>${escape(c.id==='pum'?'Movimientos PUM':c.name)}</strong><small>${escape(c.korean)}</small></span>
                <span class="category-count"></span><span class="checkbox">${icon('check')}</span>
              </button>`).join('')}
          </div>
          <div class="sub-actions">
            <button class="catalog-link" data-action="catalog" aria-label="Ver todas las fichas">${icon('book')}<span>Ver todas las fichas</span></button>
            <button class="review-link" data-action="start-review" hidden></button>
          </div>
        </section>
        <footer class="bottom-dock">
          <button class="primary-btn" data-action="start">
            <span class="grow">Empezar práctica</span><span class="btn-count" aria-live="polite"></span>${icon('arrow')}
          </button>
          <p class="dock-note">${practiceNote()}</p>
        </footer>
      </main>`;
    updateSelection();
    app.querySelector('.category-list').scrollTop = homeListOffset;
    homeListOffset = 0;
    window.scrollTo(0,0);
  }
  function practiceNote() {
    return 'Aleatorio · Sin repeticiones · ' + (prefs.delay ? 'Imagen en ' + prefs.delay + ' s' : 'Revelado al tocar');
  }
  // Update in place to keep scroll position, touch momentum and keyboard focus.
  function updateSelection() {
    const byGrade = DATA.techniques.filter(t => t.dan <= prefs.grade);
    const count = filteredTechniques().length;
    const reviews = reviewCount();
    app.querySelector('.hero h1 em').textContent = ['','primer','segundo','tercer'][prefs.grade] + ' dan';
    const stats = app.querySelectorAll('.hero-stat strong');
    stats[0].textContent = byGrade.length;
    stats[1].textContent = byGrade.filter(t=>progress[t.id]).length;
    app.querySelector('.scope-note').textContent = prefs.grade === 1 ? 'Solo primer dan' : 'Incluye grados anteriores';
    app.querySelectorAll('[data-action="grade"]').forEach(button => {
      button.setAttribute('aria-pressed',String(Number(button.dataset.grade)===prefs.grade));
    });
    app.querySelector('[data-action="select-all"]').textContent = prefs.categories.length === categories.length ? 'Quitar selección' : 'Elegir todas';
    app.querySelectorAll('.category-card').forEach(button => {
      const id = button.dataset.category;
      button.setAttribute('aria-pressed',String(prefs.categories.includes(id)));
      button.querySelector('.category-count').textContent = byGrade.filter(t=>t.category===id).length;
    });
    const review = app.querySelector('.review-link');
    review.hidden = !reviews;
    review.textContent = 'Repasar · ' + reviews;
    review.setAttribute('aria-label','Repasar pendientes · ' + reviews);
    app.querySelector('[data-action="start"]').disabled = !count;
    app.querySelector('.btn-count').textContent = count;
  }
  function startSession(ids, reviewOnly=false) {
    const deck=shuffle(ids);
    if(!deck.length){toast('Selecciona al menos un grupo.');return;}
    session={deck,index:0,answers:[],revealed:false,remainingMs:prefs.delay*1000,delay:prefs.delay,startedAt:Date.now(),grade:prefs.grade,categories:prefs.categories.slice(),reviewOnly};
    manualPause=false;backgroundPause=document.hidden;completed=null;
    saveSession();renderPractice();
  }
  function resumeSession() { if(!savedSession)return;session=validSession(JSON.parse(JSON.stringify(savedSession)));manualPause=false;backgroundPause=document.hidden;renderPractice(); }
  function renderPractice() {
    screen='practice';
    const t=byId[session.deck[session.index]], cat=byCategory[t.category];
    app.innerHTML='<main class="shell practice"><header class="practice-bar"><button class="icon-btn" data-action="exit" aria-label="Volver y guardar la práctica">'+icon('back')+'</button><div class="practice-heading"><strong>'+ (session.reviewOnly?'Repaso de pendientes':'Práctica aleatoria')+'</strong><small>'+(session.index+1)+' de '+session.deck.length+'</small></div><button class="icon-btn" data-action="pause" aria-label="Pausar práctica">'+icon('pause')+'</button></header><div class="practice-progress" aria-label="'+session.index+' de '+session.deck.length+' completadas"><span style="width:'+(session.index/session.deck.length*100)+'%"></span></div><section id="stage" class="stage" data-action="reveal" role="button" tabindex="0" aria-label="Mostrar la ilustración de la técnica"></section><section class="name-panel" data-action="reveal"><div class="name-meta"><span>'+escape(cat.id==='pum'?'Movimientos PUM':cat.name)+'</span>'+badge(t)+'</div><h1 class="technique-name '+(t.name.length>31?'long':'')+'">'+escape(t.name)+'</h1></section><footer id="practice-actions" class="practice-actions"></footer></main>';
    renderStage();
    if (!session.revealed) {
      armTimer();
      ILLUSTRATIONS?.preload(t,teacher.id);
    }
  }
  function renderStage() {
    const stage=document.getElementById('stage'), actions=document.getElementById('practice-actions');
    if(!stage||!session)return;
    const t=byId[session.deck[session.index]],d=details(t);
    if(session.revealed){
      stage.removeAttribute('role');stage.removeAttribute('tabindex');stage.removeAttribute('aria-label');
      stage.innerHTML='<div class="answer-face"><div class="diagram-board"><span class="diagram-tag">Posición final</span>'+svgFor(t)+'</div>'+artworkControls(t)+'<p class="answer-caption '+((d.description||'').length>130?'dense':'')+'">'+escape(d.description||'Consulta los detalles de la técnica.')+'</p><button class="answer-note" data-action="detail" data-id="'+t.id+'">'+icon('info')+'Claves y referencia</button></div>';
      actions.innerHTML='<button class="again-button" data-action="answer" data-known="false">'+icon('repeat')+'Repasar</button><button class="known-button" data-action="answer" data-known="true">'+icon('check')+'La sé</button>';
    }else{
      stage.innerHTML='<div class="question-face"><div class="timer-wrap">'+(session.delay?'<svg class="timer-svg" viewBox="0 0 126 126" aria-hidden="true"><circle class="timer-track" cx="63" cy="63" r="56"/><circle id="timer-line" class="timer-line" cx="63" cy="63" r="56"/></svg><span id="timer-number" class="timer-number" aria-hidden="true">'+Math.ceil(session.remainingMs/1000)+'</span>':'<span class="manual-glyph">'+icon('hand')+'</span>')+'</div><div><h2>Visualiza la técnica</h2><p>Recuerda la posición y el movimiento.<br>'+(session.delay?'La imagen aparece al terminar la cuenta.':'Toca cuando quieras comprobarla.')+'</p></div><div class="tap-hint">'+icon('hand')+'También puedes tocar para verla</div></div>';
      actions.innerHTML='<button class="reveal-button" data-action="reveal">Mostrar imagen '+icon('arrow')+'</button>';
    }
  }
  function reveal() {
    if(!session||session.revealed||screen!=='practice'||manualPause||backgroundPause||modalKind)return;
    stopTimer(false);session.revealed=true;session.remainingMs=0;saveSession();renderStage();
  }
  function answer(known) {
    if(!session||!session.revealed||screen!=='practice'||manualPause||modalKind)return;
    const id=session.deck[session.index];
    const old=progress[id]||{seen:0,known:0,review:0};
    progress[id]={seen:(old.seen||0)+1,known:(old.known||0)+(known?1:0),review:(old.review||0)+(known?0:1),status:known?'known':'review',lastAt:Date.now()};
    write('progress',progress);
    session.answers.push({id,known});
    session.index++;
    if(session.index>=session.deck.length){completeSession();return;}
    session.revealed=false;session.remainingMs=session.delay*1000;saveSession();renderPractice();
  }
  function completeSession() {
    stopTimer(false);completed=session;session=null;savedSession=null;write('session',null);renderSummary();
  }
  function exitPractice() { stopTimer(true);saveSession();session=null;renderHome(); }
  function togglePause() {
    if(screen!=='practice'||!session)return;
    manualPause=!manualPause;
    if(manualPause){stopTimer(true);saveSession();const layer=document.createElement('div');layer.id='pause-layer';layer.className='pause-layer';layer.setAttribute('role','dialog');layer.setAttribute('aria-modal','true');layer.setAttribute('aria-labelledby','pause-title');layer.innerHTML=icon('pause')+'<h2 id="pause-title">Un momento de pausa</h2><p>El tiempo de esta técnica está detenido.</p><button class="primary-btn" data-action="pause">'+icon('play')+'Continuar</button><button class="text-button" data-action="exit">Guardar y volver</button>';const main=document.querySelector('.practice');[...main.children].forEach(el=>{el.inert=true;el.setAttribute('aria-hidden','true');});main.appendChild(layer);layer.querySelector('button').focus();}
    else{document.getElementById('pause-layer')?.remove();[...document.querySelector('.practice').children].forEach(el=>{el.inert=false;el.removeAttribute('aria-hidden');});document.querySelector('[data-action="pause"]')?.focus();armTimer();}
  }
  function suspend() { debugReview?.suspend();if(backgroundPause)return;backgroundPause=true;stopTimer(true);saveSession(); }
  function resume() { if(!backgroundPause||document.hidden)return;backgroundPause=false;armTimer(); }
  function renderSummary() {
    screen='summary';
    const total=completed.answers.length,known=completed.answers.filter(a=>a.known).length,again=total-known;
    app.innerHTML='<main class="shell summary"><header class="page-header"><button class="icon-btn" data-action="home" aria-label="Volver al inicio">'+icon('back')+'</button><h1>Tu sesión</h1></header><section class="summary-main"><div class="summary-seal">'+icon('trophy')+'</div><div class="eyebrow muted">Práctica completada</div><h1>Un paso más.</h1><p class="summary-copy">Has recorrido todas las técnicas de esta sesión, sin repeticiones. Tu valoración queda guardada para el siguiente repaso.</p><div class="summary-metrics"><div><strong>'+total+'</strong><small>Practicadas</small></div><div><strong style="color:var(--green)">'+known+'</strong><small>Las sabes</small></div><div><strong style="color:var(--accent)">'+again+'</strong><small>Para repasar</small></div></div>'+(again?'<button class="primary-btn" data-action="retry-session">'+icon('repeat')+'Repasar las '+again+' pendientes</button>':'<button class="primary-btn" data-action="repeat-session">'+icon('shuffle')+'Volver a barajar</button>')+(again?'<button class="secondary-btn" data-action="repeat-session">'+icon('shuffle')+'Repetir la sesión completa</button>':'')+'<button class="text-button" data-action="home">Elegir otros grupos</button>'+(again?'<div class="summary-review"><h2>Para tu próximo repaso</h2><p>'+completed.answers.filter(a=>!a.known).map(a=>escape(byId[a.id].name)).join(' · ')+'</p></div>':'')+'</section></main>';
    window.scrollTo(0,0);
  }
  function renderCatalog() {
    homeListOffset = app.querySelector('.category-list').scrollTop;
    stopTimer();screen='catalog';
    app.innerHTML='<main class="shell reference"><header class="page-header"><button class="icon-btn" data-action="home" aria-label="Volver al inicio">'+icon('back')+'</button><h1>Las fichas · hasta '+gradeLabel(prefs.grade)+'</h1><button class="icon-btn" data-action="about" aria-label="Información del temario">'+icon('info')+'</button></header><section class="reference-controls"><label class="search-wrap">'+icon('search')+'<input id="search" type="search" placeholder="Busca una técnica…" aria-label="Buscar técnica" autocomplete="off" value="'+escape(searchQuery)+'"></label><div class="reference-filters" aria-label="Filtrar fichas"><button class="chip" data-action="catalog-filter" data-filter="all" aria-pressed="'+(catalogFilter==='all')+'">Todas</button>'+DATA.categories.map(c=>'<button class="chip" data-action="catalog-filter" data-filter="'+c.id+'" aria-pressed="'+(catalogFilter===c.id)+'">'+escape(c.id==='pum'?'PUM':c.name)+'</button>').join('')+'<button class="chip" data-action="catalog-filter" data-filter="review" aria-pressed="'+(catalogFilter==='review')+'">Pendientes</button></div></section><p id="result-count" class="result-count"></p><section id="reference-list" class="reference-list"></section></main>';
    renderCatalogRows();window.scrollTo(0,0);
  }
  function normalize(s) { return String(s||'').toLocaleLowerCase('es').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/\s+/g,' '); }
  function renderCatalogRows() {
    const q=normalize(searchQuery).trim();
    const rows=DATA.techniques.filter(t=>t.dan<=prefs.grade&&(catalogFilter==='all'||catalogFilter===t.category||(catalogFilter==='review'&&isReview(t)))&&(!q||normalize(t.name+' '+(details(t).standardName||'')+' '+(details(t).description||'')).includes(q)));
    document.getElementById('result-count').textContent=rows.length+' técnicas';
    const list = document.getElementById('reference-list');
    list.scrollTop = 0;
    list.innerHTML=rows.length?rows.map(t=>'<button class="reference-row" data-action="detail" data-id="'+t.id+'"><span class="category-icon">'+icon(t.category)+'</span><span class="grow"><strong>'+escape(t.name)+(progress[t.id]?'<span class="review-dot '+(progress[t.id].status==='known'?'known-dot':'')+'" aria-label="'+(progress[t.id].status==='known'?'Conocida':'Pendiente de repaso')+'"></span>':'')+'</strong><small>'+escape(byCategory[t.category].id==='pum'?'PUM':byCategory[t.category].name)+' · '+gradeLabel(t.dan)+'</small></span>'+icon('chevron')+'</button>').join(''):'<p class="empty">No hay técnicas con este filtro.</p>';
  }
  function openModal(kind,title,body) {
    if(!modalKind){lastModalFocus=document.activeElement;stopTimer(true);saveSession();}
    modalKind=kind;
    modalRoot.innerHTML='<div class="modal-backdrop" data-action="backdrop-close"><section class="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title"><header class="modal-head"><h2 id="modal-title">'+escape(title)+'</h2><button class="icon-btn" data-action="close-modal" aria-label="Cerrar">'+icon('close')+'</button></header><div class="modal-body">'+body+'</div></section></div>';
    app.setAttribute('aria-hidden','true');app.inert=true;
    modalRoot.querySelector('[data-action="close-modal"]').focus();
  }
  function closeModal() {
    privacyReturn=null;
    modalRoot.innerHTML='';modalKind=null;app.removeAttribute('aria-hidden');app.inert=false;
    if(lastModalFocus&&lastModalFocus.isConnected)lastModalFocus.focus();
    if(screen==='practice')armTimer();
  }
  function privacyButton() {
    return '<button class="privacy-link" data-action="privacy">' + icon('lock') +
      '<span>Política de privacidad</span>' + icon('chevron') + '</button>';
  }
  function showPrivacy() {
    const parent = modalKind;
    const scrollTop = modalRoot.querySelector('.modal-body')?.scrollTop || 0;
    privacyReturn = parent ? {parent, scrollTop} : null;
    openModal('privacy', 'Política de privacidad', `
      <article class="privacy-policy">
        <div class="eyebrow">Dojang</div>
        <p class="policy-date">Actualizada el 22 de diciembre de 2026</p>
        <p>Dojang funciona sin conexión y sin cuenta. La aplicación no envía datos personales, identificadores del dispositivo ni información de uso al desarrollador o a terceros. No incluye publicidad ni servicios de análisis.</p>
        <h3>Qué se guarda en tu dispositivo</h3>
        <p>Para que puedas retomar el estudio, Dojang guarda el maestro, el grado, los grupos elegidos, el temporizador, las flechas, tus valoraciones y la sesión en curso. El modo de revisión guarda por separado para cada maestro tus notas, borradores, fechas y la última ficha que revisaste.</p>
        <p>Estos datos se guardan en el almacenamiento privado de la aplicación. Dojang no solicita permisos de Android ni sincroniza tu progreso con servidores.</p>
        <h3>Revisiones y portapapeles</h3>
        <p>Al completar una revisión o pulsar «Copiar JSON», Dojang intenta copiar al portapapeles del sistema un informe con el identificador de la revisión, el maestro, las técnicas, las fechas, las valoraciones y tus comentarios. Dojang no lee el portapapeles.</p>
        <p>Evita escribir datos personales en las notas. Si pegas el informe en otra aplicación, esa aplicación podrá acceder a su contenido.</p>
        <h3>Conservación y borrado</h3>
        <p>Los datos permanecen en el dispositivo hasta que los sustituyas o los borres. En Ajustes, «Borrar el progreso de estudio» elimina las valoraciones de práctica y la sesión guardada. Conserva los ajustes y las revisiones.</p>
        <p>Para eliminar también tus preferencias y notas, borra los datos de Dojang desde los ajustes de aplicaciones de Android o desinstala la aplicación. Las copias del portapapeles y los informes que hayas compartido se gestionan por separado.</p>
        <h3>Enlaces y contacto</h3>
        <p>Si decides abrir una referencia federativa o el enlace de contacto, se abrirá el navegador. El sitio visitado podrá recibir tu dirección IP y datos del navegador según su propia política de privacidad. Dojang no adjunta tu progreso ni tus notas.</p>
        <p>Para consultas sobre privacidad, contacta con Sergio García Murillo, desarrollador de Dojang, en <a href="https://github.com/murillo128/tkd-dojang/issues" rel="noopener noreferrer">GitHub Issues de Dojang</a>. Las consultas son públicas. No incluyas datos personales ni informes de revisión.</p>
      </article>`);
    if (parent) {
      const label = parent === 'settings' ? 'Volver a Ajustes' : 'Volver a la información';
      modalRoot.querySelector('.modal-head').insertAdjacentHTML('afterbegin',
        '<button class="icon-btn" data-action="privacy-back" aria-label="' + label + '">' + icon('back') + '</button>');
      modalRoot.querySelector('[data-action="privacy-back"]').focus();
    }
  }
  function backFromPrivacy() {
    if (!privacyReturn) return closeModal();
    const {parent, scrollTop} = privacyReturn;
    privacyReturn = null;
    if (parent === 'settings') openSettings();
    else showAbout();
    modalRoot.querySelector('[data-action="privacy"]').focus({preventScroll:true});
    modalRoot.querySelector('.modal-body').scrollTop = scrollTop;
  }
  function openSettings() {
    openModal('settings','A tu ritmo',teacherSetting()+delayControls('settings')+
      (debugReview?debugReview.settingsHtml():'')+privacyButton()+'<div class="setting"><label>Tu progreso</label><p>Se guarda en este dispositivo, sin cuentas ni conexión. «Repasar» marca una ficha como pendiente; «La sé» la quita de pendientes.</p><button class="danger-btn" data-action="confirm-reset">Borrar el progreso de estudio</button></div><p class="saved-note">El tiempo se guarda automáticamente. El valor inicial es de 5 segundos.</p>');
    showPortraits(modalRoot);
  }
  function showAbout() {
    openModal('about','Sobre este programa','<div class="eyebrow">Dojang · versión '+APP_VERSION+'</div><h3>Tu documento, organizado para estudiar</h3><p>74 técnicas de las cinco páginas de tu PDF: 13 posiciones, 23 defensas, 15 ataques y 23 movimientos PUM. Se incluyen de forma acumulada los grados primero, segundo y tercero. Las grafías conservan el nombre del documento.</p><p>Estas páginas no contienen un apartado independiente de patadas ni secuencias completas de pumsae. Por ejemplo, Piochok Chagui permanece dentro de PUM.</p><h3>Sobre las ilustraciones</h3><p>El PDF original contiene las listas, pero no dibujos. El Maestro Gomi y la Maestra Nabi muestran las 74 técnicas. Puedes cambiar de maestro en Ajustes sin perder tu progreso. Cada maestro tiene su propia revisión en el modo depuración. Las imágenes representan la posición final y las flechas señalan recorridos y giros. Puedes ocultarlas y ampliar la postura para observar manos y pies.</p><p>En ataques y defensas se muestra una postura de apoyo de ejemplo. Las fichas incluyen indicaciones de ejecución y, cuando están disponibles, referencias de federaciones de taekwondo. Son ilustraciones de estudio generadas con IA y revisadas visualmente, no láminas oficiales ni una evaluación técnica de tu maestro.</p><h3>Cómo practicar</h3><p>Elige uno o varios grupos. Cada sesión baraja todas las técnicas elegidas sin repetirlas. El nombre aparece abajo y la imagen se revela al tocar la pantalla o al terminar la cuenta. Marca «La sé» o «Repasar» para avanzar. Al salir, la sesión queda guardada.</p><h3>Indicaciones que aparecen en tu PDF</h3>'+DATA.examNotes.map(n=>'<p><strong>'+escape(n.categories.map(c=>byCategory[c].name).join(', '))+'.</strong> '+escape(n.text)+'</p>').join('')+'<h3>Documento aportado</h3>'+[1,2,3,4,5].map(n=>'<button class="source-link" data-action="source" data-page="'+n+'">'+icon('book')+'Página '+(n+9)+' del documento (hoja '+n+' del PDF)</button>').join('')+'<p class="saved-note">Puedes estudiar sin registro, sin publicidad y sin conexión.</p>'+privacyButton());
  }
  function showDetail(id) {
    const t=byId[id];if(!t)return;detailId=id;const d=details(t);
    const source=d.sourceUrl||'';
    openModal('detail',t.name,'<div class="eyebrow">'+escape(byCategory[t.category].name)+' · '+gradeLabel(t.dan)+'</div><div class="detail-diagram">'+svgFor(t)+'</div>'+artworkControls(t)+'<p>'+escape(d.finalPoseEs||d.description||'')+'</p>'+(Array.isArray(d.cues)&&d.cues.length?'<ul class="detail-cues">'+d.cues.map(c=>'<li>'+escape(c)+'</li>').join('')+'</ul>':'')+(d.standardName?'<p class="source-small">Nombre de referencia: '+escape(d.standardName)+'.</p>':'')+(d.diagramNote?'<p class="source-small">'+escape(d.diagramNote)+'</p>':'')+'<p class="source-small">Ilustración de la posición final. Las flechas muestran la trayectoria o el giro; puedes ocultarlas para observar el cuerpo. La postura de apoyo de ataques y defensas es un ejemplo de ejecución.</p><button class="source-link" data-action="source" data-page="'+t.sourcePage+'" data-return-id="'+id+'">'+icon('book')+'Ver el nombre en tu PDF · pág. '+t.printedPage+'</button>'+(source&&/^https:\/\//.test(source)?'<p class="source-small">Referencia técnica: <a href="'+escape(source)+'" rel="noopener noreferrer">'+escape(d.sourceTitle||'Consultar fuente')+'</a> (requiere conexión).</p>':'')+(t.notes?'<p class="source-small">'+escape(t.notes)+'</p>':''));
  }
  function showSource(page,returnId) {
    if(page<1||page>5)return;sourceReturnId=returnId||null;
    openModal('source','Documento · página '+(page+9),'<div class="source-page-tools"><button data-action="zoom-source">Ampliar / reducir</button>'+(sourceReturnId?'<button data-action="detail" data-id="'+sourceReturnId+'">Volver a la ficha</button>':'')+'</div><div class="source-zoom"><img class="source-page" src="images/source-'+page+'.jpg" alt="Página '+(page+9)+' del programa original con la tabla de técnicas"></div><p class="source-small">Hoja '+page+' de 5 del PDF aportado. Al ampliar, desliza para recorrer la página.</p>');
  }
  function askReset() { openModal('reset','¿Borrar tu progreso?','<p>Se eliminarán las valoraciones de las fichas y la sesión guardada. El temario y tus preferencias se conservan.</p><div class="modal-actions"><button class="secondary-btn" data-action="settings">Cancelar</button><button class="primary-btn" data-action="reset">Borrar progreso</button></div>'); }
  function handleAction(event) {
    const el=event.target.closest('[data-action]');if(!el||el.disabled)return;
    const action=el.dataset.action;
    if(action==='backdrop-close'&&event.target!==el)return;
    if(modalKind&&!modalRoot.contains(el))return;
    if(debugReview?.handleAction(action,el))return;
    switch(action){
      case 'change-teacher':openTeacherChooser();break;
      case 'pick-teacher':pickTeacher(TEACHERS.find(t=>t.id===el.dataset.teacherId));break;
      case 'confirm-teacher':finishTeacherChoice(true);break;
      case 'cancel-teacher':finishTeacherChoice(false);break;
      case 'grade':prefs.grade=Number(el.dataset.grade);savePrefs();updateSelection();break;
      case 'category':{const c=el.dataset.category;prefs.categories=prefs.categories.includes(c)?prefs.categories.filter(x=>x!==c):prefs.categories.concat(c);savePrefs();updateSelection();break;}
      case 'select-all':prefs.categories=prefs.categories.length===categories.length?[]:categories.slice();savePrefs();updateSelection();break;
      case 'start':startSession(filteredTechniques().map(t=>t.id));break;
      case 'start-review':startSession(filteredTechniques().filter(isReview).map(t=>t.id),true);break;
      case 'resume':resumeSession();break;
      case 'reveal':reveal();break;
      case 'answer':answer(el.dataset.known==='true');break;
      case 'pause':togglePause();break;
      case 'exit':exitPractice();break;
      case 'home':closeModal();renderHome();break;
      case 'catalog':catalogFilter='all';searchQuery='';renderCatalog();break;
      case 'catalog-filter':catalogFilter=el.dataset.filter;document.querySelectorAll('[data-action="catalog-filter"]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.filter===catalogFilter)));renderCatalogRows();break;
      case 'settings':openSettings();break;
      case 'privacy':showPrivacy();break;
      case 'privacy-back':backFromPrivacy();break;
      case 'delay':setDelay(Number(el.dataset.delay));break;
      case 'about':showAbout();break;
      case 'detail':showDetail(el.dataset.id);break;
      case 'zoom-illustration':showIllustration(el.dataset.id);break;
      case 'toggle-arrows':toggleArrows();break;
      case 'source':showSource(Number(el.dataset.page),el.dataset.returnId);break;
      case 'zoom-source':document.querySelector('.source-zoom')?.classList.toggle('zoomed');break;
      case 'close-modal':case 'backdrop-close':closeModal();break;
      case 'confirm-reset':askReset();break;
      case 'reset':progress={};session=null;savedSession=null;write('progress',{});write('session',null);closeModal();renderHome();toast('Progreso borrado.');break;
      case 'retry-session':{const ids=completed.answers.filter(a=>!a.known).map(a=>a.id);startSession(ids,true);break;}
      case 'repeat-session':startSession(completed.deck);break;
    }
  }
  document.addEventListener('click',handleAction);
  document.addEventListener('input',event=>{
    if(debugReview?.handleInput(event.target))return;
    if(event.target.id==='search'){searchQuery=event.target.value;renderCatalogRows();}
    else if(event.target.matches('[data-delay-input]')) editDelay(event.target);
  });
  document.addEventListener('change',event=>{if(event.target.matches('[data-delay-input]')) editDelay(event.target,true);});
  document.addEventListener('keydown',event=>{
    if(event.key==='Enter'&&event.target.matches('[data-delay-input]')){event.preventDefault();editDelay(event.target,true);if(event.target.getAttribute('aria-invalid')==='false')event.target.blur();return;}
    if(event.key==='Escape'){event.preventDefault();window.TKDNativeBack();return;}
    if((modalKind||manualPause)&&event.key==='Tab'){
      const focusRoot=modalKind?modalRoot:document.getElementById('pause-layer');
      const focusable=[...focusRoot.querySelectorAll('button:not(:disabled),a[href],input,textarea,select,[tabindex="0"]')];
      const first=focusable[0],last=focusable[focusable.length-1];
      if(event.shiftKey&&document.activeElement===first){event.preventDefault();last?.focus();}
      else if(!event.shiftKey&&document.activeElement===last){event.preventDefault();first?.focus();}
    }
    if((event.key===' '||event.key==='Enter')&&event.target.id==='stage'){event.preventDefault();reveal();}
  });
  document.addEventListener('visibilitychange',()=>document.hidden?suspend():resume());
  window.addEventListener('tkd:pause',suspend);window.addEventListener('tkd:resume',resume);
  window.addEventListener('pagehide',()=>{debugReview?.suspend();stopTimer(true);saveSession();});
  window.TKDNativeBack=function(){
    if(modalKind==='privacy'){backFromPrivacy();return true;}
    if(screen==='teacher'){if(!teacher)return false;finishTeacherChoice(false);return true;}
    if(modalKind){if(modalKind==='source'&&sourceReturnId){showDetail(sourceReturnId);sourceReturnId=null;}else closeModal();return true;}
    if(debugReview?.handleBack())return true;
    if(screen==='practice'){if(manualPause)togglePause();else exitPractice();return true;}
    if(screen!=='home'){renderHome();return true;}return false;
  };
  function setupReview() {
    debugReview?.destroy();
    const techniques = DATA.techniques.filter(t => ILLUSTRATIONS.hasPose(t,teacher.id));
    debugReview=window.TKD_DEBUG_REVIEW.create({
      data:{...DATA,techniques},teacher,version:APP_VERSION,app,read,write,escape,icon,details,svgFor,artworkControls,byCategory,badge,gradeLabel,toast,
      getScreen:()=>screen,setScreen:value=>{screen=value;},
      enter:()=>{closeModal();stopTimer(true);saveSession();session=null;manualPause=false;screen='debug';},
      exit:()=>{renderHome();openSettings();}
    });
  }
  if (teacher) { setupReview(); renderHome(); }
  else openTeacherChooser();
})();

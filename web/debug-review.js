(function () {
  'use strict';

  // An ordered illustration audit. Its storage is independent of study progress.
  window.TKD_DEBUG_REVIEW = {
    create: function (ui) {
      // Older reviews belong to the bear. Keep their key and use a separate
      // record for each new teacher, including drafts and the current card.
      const teacher = ui.teacher || {id: 'bear', name: 'Maestro Oso'};
      const STORAGE = teacher.id === 'bear' ? 'debugReview' : 'debugReview.' + teacher.id;
      const NOTE_LIMIT = 4000;
      const ordered = ui.data.techniques.slice();
      const indexById = Object.fromEntries(ordered.map((t, i) => [t.id, i]));
      const byId = Object.fromEntries(ordered.map(t => [t.id, t]));
      const knownId = id => typeof id === 'string' && Object.prototype.hasOwnProperty.call(byId, id);
      const e = ui.escape;
      const teacherLabel = '<span class="debug-teacher" data-teacher-id="' + e(teacher.id) + '">' + e(teacher.name) + '</span>';
      const now = () => new Date().toISOString();
      const date = value => typeof value === 'string' && Number.isFinite(Date.parse(value)) ? value : null;
      const object = value => value && typeof value === 'object' && !Array.isArray(value);
      const currentHash = t => ui.details(t).imageSha256 || null;
      let state = validate(ui.read(STORAGE, null));
      let storageFailed = false;
      let copySerial = 0;
      let lastExport = '';

      function validate(raw) {
        if (!object(raw) || raw.schemaVersion !== 1 || (raw.teacherId && raw.teacherId !== teacher.id)) return null;
        const records = {};
        if (object(raw.records)) ordered.forEach(t => {
          const r = raw.records[t.id];
          if (!object(r) || !['ok', 'mal'].includes(r.status)) return;
          records[t.id] = {
            status: r.status,
            correction: r.status === 'mal' && typeof r.correction === 'string' ? r.correction.slice(0, NOTE_LIMIT) : '',
            reviewedAt: date(r.reviewedAt),
            imageSha256: typeof r.imageSha256 === 'string' && /^[a-f0-9]{64}$/.test(r.imageSha256) ? r.imageSha256 : currentHash(t),
            reviewedInVersion: typeof r.reviewedInVersion === 'string' ? r.reviewedInVersion.slice(0, 40) : ui.version
          };
        });
        let cursor = Number.isInteger(raw.cursor) ? Math.min(ordered.length, Math.max(0, raw.cursor)) : 0;
        if (knownId(raw.cursorId)) cursor = indexById[raw.cursorId];
        let draft = null;
        if (object(raw.draft) && knownId(raw.draft.id) && typeof raw.draft.text === 'string') {
          draft = {id: raw.draft.id, text: raw.draft.text.slice(0, NOTE_LIMIT), updatedAt: date(raw.draft.updatedAt) || now()};
          cursor = indexById[draft.id];
        }
        const firstPending = ordered.findIndex(t => !records[t.id]);
        // A teacher's catalogue can grow between versions. Resume at the
        // first new card if the previous set was already complete.
        if (!draft && firstPending >= 0 && (cursor === ordered.length || date(raw.completedAt))) cursor = firstPending;
        return {
          schemaVersion: 1,
          reviewId: typeof raw.reviewId === 'string' && raw.reviewId.length < 160 ? raw.reviewId : newId(),
          startedAt: date(raw.startedAt) || now(),
          updatedAt: date(raw.updatedAt) || now(),
          completedAt: firstPending < 0 ? date(raw.completedAt) : null,
          cursor, records, draft
        };
      }

      function newId() {
        return window.crypto && typeof window.crypto.randomUUID === 'function'
          ? window.crypto.randomUUID() : 'revision-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 10);
      }

      function fresh() {
        const timestamp = now();
        return {schemaVersion: 1, reviewId: newId(), startedAt: timestamp, updatedAt: timestamp, completedAt: null, cursor: 0, records: {}, draft: null};
      }

      function isActive() { return ui.getScreen() === 'debug' || ui.getScreen() === 'debug-summary'; }
      function editing() { return !!(state && state.draft && state.draft.id === ordered[state.cursor]?.id); }
      function counts() {
        const values = state ? Object.values(state.records) : [];
        return {total: ordered.length, reviewed: values.length, ok: values.filter(r => r.status === 'ok').length,
          mal: values.filter(r => r.status === 'mal').length, pending: ordered.length - values.length};
      }

      function persist(next = state) {
        if (!next) return true;
        next.teacherId = teacher.id;
        next.cursorId = ordered[next.cursor]?.id || null;
        next.updatedAt = now();
        storageFailed = !ui.write(STORAGE, next);
        if (!storageFailed) state = next;
        updateSaveHint();
        return !storageFailed;
      }

      function updateSaveHint() {
        const hint = document.getElementById('debug-save-hint');
        if (!hint) return;
        const text = state?.draft?.text || '';
        hint.textContent = storageFailed
          ? 'No se ha podido guardar. Conserva el texto y vuelve a intentarlo.'
          : 'Borrador guardado · ' + text.length + '/' + NOTE_LIMIT;
        hint.classList.toggle('is-error', storageFailed);
      }

      function settingsHtml() {
        const c = counts();
        const label = !state ? 'Revisar las ' + ordered.length + ' técnicas'
          : c.pending === 0 && !state.draft ? 'Ver revisión guardada' : 'Continuar revisión · ' + c.reviewed + '/' + c.total;
        return '<section class="setting debug-setting"><h3>Modo depuración ' + teacherLabel + '</h3>' +
          '<p>Revisa las ilustraciones en orden.' +
          ' Marca OK o Mal y añade tus correcciones. El JSON identifica al maestro de cada ficha.</p>' +
          '<button class="primary-btn" data-action="debug-start">' + ui.icon('book') + e(label) + '</button>' +
          (state && c.reviewed ? '<button class="secondary-btn" data-action="debug-from-first">Revisar desde la primera</button><p class="saved-note">Tus valoraciones y comentarios se conservan por separado para cada maestro.</p>' : '') + '</section>';
      }

      function start(fromFirst = false) {
        ui.enter();
        if (!state) state = fresh();
        if (fromFirst && state.draft && !commit('mal', state.draft.text, false)) { render(); return; }
        if (fromFirst) state.cursor = 0;
        persist();
        if (!fromFirst && !state.draft && counts().pending === 0) renderSummary(false);
        else render();
      }

      function syncViewport() {
        const root = document.querySelector('.debug-review');
        if (!root) return;
        const height = Math.round(window.visualViewport?.height || window.innerHeight);
        root.style.setProperty('--debug-viewport-height', height + 'px');
        root.classList.toggle('is-compact', height <= 560);
      }

      function render(focusNote = false) {
        if (!state) return;
        if (state.cursor >= ordered.length) { renderSummary(false); return; }
        ui.setScreen('debug');
        const t = ordered[state.cursor], d = ui.details(t), c = counts();
        const r = state.records[t.id], open = editing();
        const status = r ? r.status === 'ok' ? 'Marcada OK' : 'Marcada Mal' : 'Sin revisar';
        ui.app.innerHTML = '<main class="shell debug-review' + (open ? ' is-editing' : '') + '">' +
          '<header class="debug-bar"><button class="icon-btn" data-action="debug-exit" aria-label="Guardar revisión y volver a Ajustes">' + ui.icon('back') + '</button>' +
          '<div class="debug-heading"><strong>Revisión de técnicas</strong><small>' + teacherLabel +
          ' · <span id="debug-counter">' + (state.cursor + 1) + ' de ' + ordered.length + '</span></small></div>' +
          '<button class="icon-btn" data-action="debug-summary" aria-label="Ver resumen y exportar revisión">' + ui.icon('book') + '</button></header>' +
          '<div class="debug-progress" aria-label="' + c.reviewed + ' de ' + c.total + ' técnicas revisadas"><span style="width:' + (c.reviewed / c.total * 100) + '%"></span></div>' +
          '<div class="debug-workspace"><section class="debug-visual" aria-label="Técnica que estás revisando">' +
          '<div class="debug-board"><span class="diagram-tag">Posición final</span>' + ui.svgFor(t) + '</div>' + ui.artworkControls(t) +
          '<div class="debug-name"><div class="name-meta"><span>' + e(ui.byCategory[t.category].name) + '</span>' + ui.badge(t) + '</div>' +
          '<h1 class="debug-technique-name" data-technique-id="' + t.id + '">' + e(t.name) + '</h1>' +
          '<p class="debug-caption">' + e(d.description || '') + '</p><span class="debug-status" data-status="' + (r?.status || 'pending') + '">' + status + '</span></div></section>' +
          '<section class="debug-editor" aria-labelledby="debug-note-title"' + (open ? '' : ' hidden') + '>' +
          '<div class="debug-editor-head"><h2 id="debug-note-title">¿Qué hay que corregir?</h2><button class="icon-btn" data-action="debug-note-save" aria-label="Guardar comentario y cerrar">' + ui.icon('close') + '</button></div>' +
          '<label class="sr-only" for="debug-note">Corrección para ' + e(t.name) + '</label>' +
          '<textarea id="debug-note" rows="3" maxlength="' + NOTE_LIMIT + '" placeholder="Por ejemplo: gira más el puño y alinea la muñeca…" aria-describedby="debug-save-hint">' + e(open ? state.draft.text : '') + '</textarea>' +
          '<p class="debug-save-hint" id="debug-save-hint" role="status"></p>' +
          '<div class="debug-editor-actions"><button class="secondary-btn" data-action="debug-note-cancel">Cancelar</button>' +
          '<button class="primary-btn" data-action="debug-note-save">' + (state.cursor === ordered.length - 1 ? 'Guardar y terminar' : 'Guardar y siguiente') + ' ' + ui.icon('arrow') + '</button></div></section></div>' +
          '<footer class="debug-actions"' + (open ? ' hidden' : '') + '><button data-action="debug-prev"' + (state.cursor === 0 ? ' disabled' : '') + '>' + ui.icon('back') + 'Anterior</button>' +
          '<button data-action="debug-bad" aria-label="Marcar Mal y escribir una corrección">' + ui.icon('close') + 'Mal</button>' +
          '<button data-action="debug-ok" aria-label="Marcar OK">' + ui.icon('check') + 'OK</button></footer></main>';
        syncViewport();
        updateSaveHint();
        window.scrollTo(0, 0);
        if (open && focusNote) document.getElementById('debug-note').focus({preventScroll: true});
      }

      function beginNote() {
        if (!state || ui.getScreen() !== 'debug') return;
        const t = ordered[state.cursor];
        if (!editing()) state.draft = {id: t.id, text: state.records[t.id]?.correction || '', updatedAt: now()};
        persist();
        render(true);
      }

      function handleInput(target) {
        if (target.id !== 'debug-note' || !editing()) return false;
        state.draft.text = target.value.slice(0, NOTE_LIMIT);
        state.draft.updatedAt = now();
        persist();
        return true;
      }

      function syncDraft() {
        const input = document.getElementById('debug-note');
        if (editing() && input) state.draft.text = input.value.slice(0, NOTE_LIMIT);
      }

      function commit(status, correction, advance = true) {
        const t = ordered[state.cursor];
        if (!t) return false;
        const timestamp = now();
        const next = Object.assign({}, state, {
          draft: null,
          records: Object.assign({}, state.records, {[t.id]: {
            status, correction: status === 'mal' ? correction.slice(0, NOTE_LIMIT) : '', reviewedAt: timestamp,
            imageSha256: currentHash(t), reviewedInVersion: ui.version
          }})
        });
        const firstPending = ordered.findIndex(item => !next.records[item.id]);
        next.completedAt = firstPending < 0 ? timestamp : null;
        if (advance) {
          next.cursor = state.cursor + 1;
          if (next.cursor >= ordered.length && firstPending >= 0) next.cursor = firstPending;
        }
        if (!persist(next)) {
          ui.toast('No se pudo guardar la valoración. Inténtalo de nuevo antes de avanzar.');
          return false;
        }
        return true;
      }

      function nextAfterCommit() {
        document.activeElement?.blur();
        if (state.cursor >= ordered.length) renderSummary(true);
        else render();
      }

      function markOk() {
        if (ui.getScreen() !== 'debug' || editing()) return;
        if (commit('ok', '', true)) nextAfterCommit();
      }

      function saveNote(advance = true) {
        if (!editing()) return false;
        syncDraft();
        if (!commit('mal', state.draft.text, advance)) return false;
        if (advance) nextAfterCommit();
        return true;
      }

      function cancelNote() {
        if (!editing()) return;
        if (!persist(Object.assign({}, state, {draft: null}))) return;
        document.activeElement?.blur();
        render();
      }

      function previous() {
        if (!state || state.cursor <= 0 || editing()) return;
        state.cursor--;
        persist();
        render();
      }

      function exportData() {
        const c = counts();
        return {
          schemaVersion: 1,
          app: 'Dojang 3 Dan',
          appVersion: ui.version,
          catalogRevision: 'pdf-74-v1',
          teacherId: teacher.id,
          teacherName: teacher.name,
          reviewId: state.reviewId,
          startedAt: state.startedAt,
          exportedAt: now(),
          completedAt: state.completedAt,
          completed: c.pending === 0,
          totals: c,
          techniques: ordered.map(t => {
            const r = state.records[t.id];
            return {id: t.id, name: t.name, category: t.category, categoryName: ui.byCategory[t.category].name, dan: t.dan,
              teacherId: teacher.id, teacherName: teacher.name,
              status: r?.status || 'pending', correction: r?.status === 'mal' ? r.correction : '',
              imageSha256: r?.imageSha256 || currentHash(t), reviewedAt: r?.reviewedAt || null,
              reviewedInVersion: r?.reviewedInVersion || null};
          })
        };
      }

      function renderSummary(autoCopy = false) {
        if (!state) return;
        if (editing() && !saveNote(false)) return;
        document.activeElement?.blur();
        ui.setScreen('debug-summary');
        const c = counts(), complete = c.pending === 0;
        const bad = ordered.filter(t => state.records[t.id]?.status === 'mal');
        lastExport = JSON.stringify(exportData(), null, 2);
        const message = complete ? 'Has revisado las ' + c.total + ' técnicas.' : 'Llevas ' + c.reviewed + ' de ' + c.total + ' técnicas revisadas.';
        ui.app.innerHTML = '<main class="shell debug-summary"><header class="page-header"><button class="icon-btn" data-action="debug-exit" aria-label="Volver a Ajustes">' + ui.icon('back') + '</button><h1>Tu revisión</h1>' + teacherLabel + '</header>' +
          '<section class="debug-summary-main"><div class="summary-seal">' + ui.icon(complete ? 'check' : 'book') + '</div>' +
          '<h1>' + (complete ? 'Revisión completa' : 'Revisión guardada') + '</h1><p>' + message +
          ' El JSON incluye el maestro, la valoración y los comentarios de cada ficha.</p>' +
          '<div class="debug-summary-counts"><div><strong>' + c.ok + '</strong><small>OK</small></div><div><strong>' + c.mal + '</strong><small>Mal</small></div><div><strong>' + c.pending + '</strong><small>Pendientes</small></div></div>' +
          '<p id="debug-copy-status" role="status" aria-live="polite">' + (autoCopy ? 'Copiando el JSON…' : 'Copia el JSON y pégalo en el chat para enviar tus correcciones.') + '</p>' +
          '<button class="primary-btn" data-action="debug-copy">' + ui.icon('copy') + 'Copiar JSON</button>' +
          '<button class="secondary-btn" data-action="debug-continue">' + ui.icon('back') + (complete ? 'Volver a las técnicas' : 'Continuar revisión') + '</button>' +
          '<button class="text-button" data-action="debug-show-json" aria-expanded="false" aria-controls="debug-json-area">Ver JSON</button>' +
          '<div id="debug-json-area" hidden><label for="debug-json">JSON de la revisión</label><textarea class="debug-json" id="debug-json" readonly spellcheck="false" aria-label="JSON de la revisión para copiar"></textarea>' +
          '<button class="secondary-btn" data-action="debug-select-json">Seleccionar todo el JSON</button></div>' +
          (bad.length ? '<h2>Correcciones guardadas</h2><div class="debug-result-list">' + bad.map(t => '<button class="debug-result-row" data-action="debug-jump" data-id="' + t.id + '"><strong>' + e(t.name) + '</strong><small>' + e(ui.byCategory[t.category].name) + ' · ' + ui.gradeLabel(t.dan) + '</small><p>' + e(state.records[t.id].correction || 'Marcada Mal, sin comentario.') + '</p></button>').join('') + '</div>' : '') +
          '<button class="secondary-btn" data-action="debug-from-first">Revisar desde la primera</button>' +
          '<p class="saved-note">Puedes volver a una técnica y cambiar su valoración. El informe se conserva en este dispositivo.</p></section></main>';
        document.getElementById('debug-json').value = lastExport;
        window.scrollTo(0, 0);
        if (autoCopy) copyExport();
      }

      async function writeClipboard(text, serial) {
        try {
          if (window.DojangAndroid && typeof window.DojangAndroid.copyReviewJson === 'function'
              && window.DojangAndroid.copyReviewJson(text) === true) return true;
        } catch (_) { /* Continue with the web clipboard or selectable text. */ }
        try {
          if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
            await navigator.clipboard.writeText(text);
            return true;
          }
        } catch (_) { /* Android WebViews may not grant the web clipboard capability. */ }
        if (serial !== copySerial || ui.getScreen() !== 'debug-summary') return false;
        const previousFocus = document.activeElement;
        const helper = document.createElement('textarea');
        helper.value = text;
        helper.readOnly = true;
        helper.setAttribute('aria-label', 'Copiar revisión');
        helper.style.cssText = 'position:fixed;left:-10000px;top:0;width:1px;height:1px;opacity:0';
        document.body.appendChild(helper);
        let copied = false;
        try { helper.select(); helper.setSelectionRange(0, text.length); copied = document.execCommand('copy') === true; }
        catch (_) { copied = false; }
        helper.remove();
        if (previousFocus?.isConnected) previousFocus.focus({preventScroll: true});
        return copied;
      }

      async function copyExport() {
        if (!state || ui.getScreen() !== 'debug-summary') return;
        const serial = ++copySerial;
        lastExport = JSON.stringify(exportData(), null, 2);
        const text = lastExport;
        document.getElementById('debug-json').value = text;
        const status = document.getElementById('debug-copy-status');
        const button = document.querySelector('[data-action="debug-copy"]');
        status.textContent = 'Copiando el JSON…';
        status.dataset.state = 'copying';
        button.disabled = true;
        const copied = await writeClipboard(text, serial);
        if (serial !== copySerial || ui.getScreen() !== 'debug-summary' || !status.isConnected) return;
        button.disabled = false;
        status.dataset.state = copied ? 'copied' : 'failed';
        status.textContent = copied ? 'JSON copiado al portapapeles. Ya puedes pegarlo en el chat.'
          : 'No se pudo copiar automáticamente. Selecciona el JSON de abajo y utiliza «Copiar».';
        if (!copied) showJson(true, true);
      }

      function showJson(show, select = false) {
        const area = document.getElementById('debug-json-area');
        if (!area) return;
        area.hidden = !show;
        const button = document.querySelector('[data-action="debug-show-json"]');
        button.setAttribute('aria-expanded', String(show));
        button.textContent = show ? 'Ocultar JSON' : 'Ver JSON';
        if (select) {
          const text = document.getElementById('debug-json');
          text.focus({preventScroll: true});
          text.select();
          text.setSelectionRange(0, text.value.length);
          area.scrollIntoView({block: 'nearest'});
        }
      }

      function continueReview(id) {
        if (!state) return;
        let target = knownId(id) ? indexById[id] : ordered.findIndex(t => !state.records[t.id]);
        if (target < 0) target = Math.min(state.cursor, ordered.length - 1);
        state.cursor = target;
        copySerial++;
        persist();
        render();
      }

      function exit() {
        if (editing() && !saveNote(false)) return;
        persist();
        copySerial++;
        ui.exit();
      }

      function handleAction(action, el) {
        if (!action.startsWith('debug-')) return false;
        if (action === 'debug-start') { start(false); return true; }
        if (action === 'debug-from-first') { start(true); return true; }
        if (!isActive()) return true;
        switch (action) {
          case 'debug-ok': markOk(); break;
          case 'debug-bad': beginNote(); break;
          case 'debug-prev': previous(); break;
          case 'debug-note-save': saveNote(true); break;
          case 'debug-note-cancel': cancelNote(); break;
          case 'debug-exit': exit(); break;
          case 'debug-summary': renderSummary(false); break;
          case 'debug-copy': copyExport(); break;
          case 'debug-continue': continueReview(); break;
          case 'debug-jump': continueReview(el.dataset.id); break;
          case 'debug-show-json': showJson(document.getElementById('debug-json-area').hidden); break;
          case 'debug-select-json': showJson(true, true); break;
        }
        return true;
      }

      function handleBack() {
        if (!isActive()) return false;
        if (editing()) saveNote(true);
        else exit();
        return true;
      }

      function suspend() { if (isActive()) { syncDraft(); persist(); } }
      function destroy() {
        copySerial++;
        window.removeEventListener('resize', syncViewport);
        window.visualViewport?.removeEventListener('resize', syncViewport);
      }
      window.addEventListener('resize', syncViewport);
      window.visualViewport?.addEventListener('resize', syncViewport);
      return {settingsHtml, start, handleAction, handleInput, handleBack, suspend, syncViewport, isActive, destroy};
    }
  };
})();

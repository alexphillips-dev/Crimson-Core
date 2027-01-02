(() => {
  'use strict';
  const $ = selector => document.querySelector(selector);
  const editor = $('#editor');
  const controls = [...editor.querySelectorAll('[data-setting]')];
  const status = $('#status'), caption = $('#caption'), dialog = $('#expanded');
  const gallery = $('#gallery'), artwork = $('#art-only');
  const mode = $('#mode'), date = $('#date'), canvas = $('#canvas');
  const save = $('#save'), upload = $('#upload'), remove = $('#remove');
  const file = $('#file'), restore = $('footer form'), repair = $('#repair');
  const buttons = [save, upload, remove, repair, $('#reset'), restore.querySelector('button')];
  const invalid = editor.querySelector('fieldset').disabled;
  let working = false, visible = true, generation = 0, timer, pending, lastCss;
  function update(message, error = false) {
    status.textContent = message;
    status.toggleAttribute('data-error', error);
  }
  function formValues() {
    return Object.fromEntries(controls.map(input => [input.name, input.type === 'checkbox'
      ? input.checked : input.type === 'range' ? input.valueAsNumber : input.value]));
  }
  const original = JSON.stringify(formValues());
  function guard(event) {
    event.preventDefault();
    event.returnValue = '';
  }
  function markDirty(dirty) {
    editor.dataset.dirty = String(dirty);
    if (dirty) window.addEventListener('beforeunload', guard);
    else window.removeEventListener('beforeunload', guard);
  }
  function syncControls() {
    controls.forEach(input => {
      if (input.type === 'range') input.nextElementSibling.value = input.value + '%';
    });
    const values = formValues();
    ['custom','paletteAccent','darkStart','lightStart'].forEach(key => {
      const input = editor.elements[key];
      if (input) input.closest('label').hidden = key.endsWith('Start')
        ? values.scheme !== 'time' : values.palette !== (key === 'custom' ? 'custom' : 'named');
    });
    buttons.forEach(button => { button.disabled = working || (invalid && button !== buttons.at(-1)); });
    if (!editor.dataset.image) remove.disabled = true;
    $('#crop').hidden = !editor.dataset.image;
  }
  async function request(action, signal) {
    const data = new FormData();
    const token = editor.elements.csrf_token.value;
    data.set('csrf_token', token);
    data.set('crimson_core_login_csrf', token);
    data.set('action', action);
    data.set('revision', editor.dataset.revision);
    data.set('imageRevision', editor.dataset.image);
    if (action === 'upload') {
      data.set('slot', 'login');
      if (signal === 'clear') data.set('clear', 'yes');
      else data.set('image', file.files[0]);
      signal = undefined;
    } else if (action === 'preview' || action === 'save') {
      data.set('settings', JSON.stringify(formValues()));
      data.set('sample', mode.value === 'date' ? date.value : mode.value);
    }
    const response = await fetch(editor.action, {method:'POST', body:data, signal});
    const result = await response.json().catch(() => null);
    if (!response.ok || !result?.ok) throw new Error(result?.message || 'Please sign in again or reload the login editor.');
    return result;
  }
  function paint(container, css) {
    const frame = container.querySelector('iframe');
    const doc = frame.contentDocument;
    if (!doc?.body) return;
    const hide = artwork.getAttribute('aria-pressed') === 'true';
    if (!doc.head.querySelector('style')) {
      doc.body.className = 'cc-screen';
      doc.head.append(doc.createElement('style'));
    }
    if (!doc.querySelector(hide ? '.cc-planes' : '#login')) {
      const sample = doc.importNode($('#sample').content, true);
      if (hide) {
        sample.querySelector('section').removeAttribute('id');
        sample.querySelector('section').className = 'cc-planes';
        sample.querySelector('.content').replaceChildren();
        sample.querySelector('.logo').replaceChildren();
      }
      doc.body.replaceChildren(sample);
    }
    const style = doc.head.querySelector('style');
    const rules = css || 'body { display:none }';
    if (style.textContent !== rules) style.textContent = rules;
    const [width,height] = $('[data-size][aria-pressed=true]').dataset.size.split(' ').map(Number);
    container.style.aspectRatio = width + '/' + height;
    canvas.classList.toggle('portrait', width < height);
    dialog.classList.toggle('portrait', width < height);
    frame.width = width;
    frame.height = height;
    frame.style.transform = 'scale(' + container.clientWidth / width + ')';
  }
  function draw() {
    paint(canvas, dialog.open || gallery.open ? '' : lastCss);
    if (dialog.open) paint(dialog.querySelector('.large'), lastCss);
    $('#expand').disabled = !lastCss;
  }
  const size = new ResizeObserver(draw);
  size.observe(canvas);
  artwork.onclick = () => {
    artwork.setAttribute('aria-pressed', String(artwork.getAttribute('aria-pressed') !== 'true'));
    draw();
  };
  document.querySelectorAll('[data-size]').forEach(button => {
    button.onclick = () => {
      $('[data-size][aria-pressed=true]').setAttribute('aria-pressed', 'false');
      button.setAttribute('aria-pressed', 'true');
      draw();
    };
  });
  $('#expand').onclick = () => {
    const large = canvas.cloneNode(true);
    large.removeAttribute('id');
    large.className = 'large';
    dialog.append(large);
    dialog.showModal();
    size.observe(large);
    draw();
  };
  $('#close').onclick = () => dialog.close();
  dialog.onclose = () => {
    const large = dialog.querySelector('.large');
    size.unobserve(large);
    large.remove();
    draw();
  };
  // A gallery loads only visible images, snapshots a single still frame,
  // and never runs sixteen SVG animation timelines in the background.
  const groups = {
    Signature: ['tower','dial'], Space: ['relay','orbit','singularity','station'],
    Industrial: ['reactor','iron'], Cyberpunk: ['horizon','neon','grid'],
    Atmospheric: ['storm','ghost'], Nature: ['divide','forest'], Abstract: ['stream']
  };
  const category = $('#group'), scenes = $('#scenes');
  const favoritesKey = 'crimson-core.gallery.favorites';
  let posters;
  Object.keys(groups).forEach(label => category.add(new Option(label, label)));
  async function poster(holder) {
    const image = new Image();
    image.src = 'assets/login-' + holder.dataset.scene + '.svg';
    try {
      await image.decode();
      if (!holder.isConnected || !gallery.open) return;
      const still = document.createElement('canvas');
      still.width = 480;
      still.height = 270;
      still.getContext('2d').drawImage(image, 0, 0, still.width, still.height);
      holder.append(still);
    } catch { holder.textContent = 'Preview unavailable'; }
  }
  $('#browse').onclick = () => {
    const favorites = new Set();
    try {
      const saved = JSON.parse(localStorage.getItem(favoritesKey));
      if (Array.isArray(saved)) saved.forEach(key => favorites.add(key));
    } catch { /* Local storage is optional. */ }
    posters = new IntersectionObserver(entries => entries.forEach(entry => {
      if (!entry.isIntersecting || !gallery.open) return;
      posters.unobserve(entry.target);
      poster(entry.target);
    }), {root:gallery});
    function filter() {
      for (const item of scenes.children) {
        const key = item.dataset.key;
        item.hidden = category.value === 'favorites' ? !favorites.has(key)
          : category.value !== 'all' && !groups[category.value].includes(key);
      }
      $('#empty').hidden = Boolean(scenes.querySelector('div:not([hidden])'));
    }
    for (const option of editor.elements.loginArt.options) {
      const key = option.value;
      if (key === 'upload') continue;
      const card = document.createElement('div');
      const picture = document.createElement('span');
      const title = document.createElement('strong');
      const choose = document.createElement('button');
      const star = document.createElement('button');
      choose.type = star.type = 'button';
      card.dataset.key = picture.dataset.scene = key;
      title.textContent = option.label;
      choose.className = 'poster';
      choose.setAttribute('aria-pressed', String(option.selected));
      choose.onclick = () => {
        editor.elements.loginArt.value = key;
        mode.value = 'base';
        editor.elements.loginArt.dispatchEvent(new Event('input', {bubbles:true}));
        gallery.close();
      };
      function updateFavorite() {
        star.textContent = favorites.has(key) ? '★' : '☆';
        star.setAttribute('aria-pressed', String(favorites.has(key)));
      }
      star.className = 'favorite';
      star.setAttribute('aria-label', 'Favorite ' + option.label);
      star.onclick = () => {
        if (favorites.has(key)) favorites.delete(key);
        else favorites.add(key);
        updateFavorite();
        filter();
        try { localStorage.setItem(favoritesKey, JSON.stringify([...favorites])); }
        catch { update('Browser storage is unavailable.', true); }
      };
      updateFavorite();
      choose.append(picture, title);
      card.append(choose,star);
      scenes.append(card);
      posters.observe(picture);
    }
    category.onchange = filter;
    filter();
    gallery.showModal();
    draw();
  };
  $('#gallery-close').onclick = () => gallery.close();
  gallery.onclose = () => {
    posters.disconnect();
    scenes.replaceChildren();
    draw();
  };
  function preview() {
    clearTimeout(timer);
    pending?.abort();
    const current = ++generation;
    $('#date-row').hidden = mode.value !== 'date';
    if (!visible || document.hidden || invalid || (mode.value === 'date' && !date.value)) {
      lastCss = '';
      caption.textContent = 'Preview paused';
      draw();
      return;
    }
    timer = setTimeout(async () => {
      try {
        pending = new AbortController();
        const result = await request('preview', pending.signal);
        if (current !== generation) return;
        lastCss = result.css;
        caption.textContent = result.message + (result.holiday ? ' · Holiday' : '');
      } catch (error) {
        if (current !== generation) return;
        caption.textContent = error.message;
        lastCss = '';
      }
      draw();
    }, 180);
  }
  async function submit(action, clear) {
    if (working) return;
    working = true;
    editor.querySelector('fieldset').disabled = true;
    syncControls();
    update('Working…');
    try {
      if (action === 'upload' && !clear) {
        const image = file.files[0];
        if (!image || image.size > 1572864) throw new Error('Choose a login image up to 1.5 MiB.');
        const bitmap = await createImageBitmap(image).catch(() => null);
        if (!bitmap || bitmap.width * bitmap.height > 16000000) {
          bitmap?.close();
          throw new Error('Choose a valid PNG, JPEG or WebP up to 16 megapixels.');
        }
        bitmap.close();
      }
      const result = await request(action, clear);
      if (action === 'upload') {
        editor.dataset.image = result.imageRevision;
        file.value = '';
        if (!clear) editor.elements.loginArt.value = 'upload';
        else if (editor.elements.loginArt.value === 'upload') editor.elements.loginArt.value = 'tower';
        markDirty(JSON.stringify(formValues()) !== original);
        mode.value = 'base';
        preview();
      } else {
        // Re-read the server's revision, activation and schedule. Preserve
        // unsaved controls when only refreshing the saved design.
        if (action === 'repair') {
          $('#sync').textContent = result.state;
          $('#schedule').textContent = result.job ? 'Present' : 'Absent';
          document.querySelector('#warning')?.remove();
        } else {
          markDirty(false);
          location.reload();
          return;
        }
      }
      update(result.message, result.loginWarning);
    } catch (error) {
      update(error.message, true);
    } finally {
      working = false;
      editor.querySelector('fieldset').disabled = invalid;
      syncControls();
    }
  }
  editor.onsubmit = event => { event.preventDefault(); submit('save'); };
  restore.onsubmit = event => { event.preventDefault(); submit('restore'); };
  upload.onclick = () => submit('upload');
  remove.onclick = () => submit('upload', 'clear');
  repair.onclick = () => submit('repair');
  $('#reset').onclick = () => { markDirty(false); location.reload(); };
  editor.oninput = event => {
    if (!event.target.matches('[data-setting]')) return;
    syncControls();
    markDirty(JSON.stringify(formValues()) !== original);
    update(editor.dataset.dirty === 'true' ? 'Unsaved login settings' : '');
    preview();
  };
  // An embedded tab can be shorter than its preview. Pin it only if
  // every status and recovery control still fits above the action bar.
  const monitor = $('.monitor'), footer = $('footer');
  function fitMonitor() {
    monitor.classList.toggle('pinned', monitor.offsetHeight + footer.offsetHeight + 20 <= innerHeight);
  }
  const layout = new ResizeObserver(fitMonitor);
  layout.observe(monitor);
  layout.observe(footer);
  window.addEventListener('resize', fitMonitor);
  mode.onchange = date.onchange = preview;
  document.addEventListener('visibilitychange', preview);
  new IntersectionObserver(entries => {
    const showing = entries[0].isIntersecting;
    if (visible !== showing) { visible = showing; preview(); }
  }).observe(document.body);
  markDirty(false);
  syncControls();
  draw();
  preview();
})();

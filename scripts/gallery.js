// Loaded only when a picker opens. The native select remains usable if loading fails.
window.crimsonCoreGallery = function({one, form, onClick, makeButton, t, span, appCard, create, offline, galleryLocked}) {
  const gallery = one('#cc-gallery');
  const grid = one('.cc-gallery-grid');
  let posters;
  function clearGallery() {
    posters?.disconnect();
    posters = null;
    grid.replaceChildren();
  }
  onClick(one('#cc-gallery-close'), () => gallery.close());
  gallery.addEventListener('close', () => { if (!gallery.open) clearGallery(); });
  function galleryFor(select, title) {
    if (galleryLocked(select)) return;
    one('#cc-gallery-title').textContent = title;
    clearGallery();
    grid.dataset.gallery = select.name;
    const artwork = select.name === 'art' || select.name === 'loginArt';
    // A phone only shows a few scenes. Start decoding as each card approaches
    // the scroll window and keep its still frame until this gallery closes.
    if ((artwork || select.name === 'font') && typeof IntersectionObserver === 'function') {
      posters = new IntersectionObserver((entries, observer) => {
        if (!gallery.open || observer !== posters) return;
        for (const {target, isIntersecting} of entries) {
          if (!isIntersecting) continue;
          observer.unobserve(target);
          const id = target.parentElement.dataset.choice;
          if (artwork) poster(target, id, select.name === 'loginArt');
          else target.style.fontFamily = 'var(--crimson-core-face-' + id + ')';
        }
      }, {root: grid, rootMargin: '96px 0px'});
    }
    for (const option of select.options) {
      if (option.disabled) continue;
      const uploaded = select.name === 'font' && option.parentElement.tagName === 'OPTGROUP';
      const label = uploaded ? option.label + ' · ' + option.parentElement.label : option.label;
      const button = makeButton('', label);
      button.dataset.choice = option.value;
      button.setAttribute('aria-pressed', String(option.selected));
      const preview = span('cc-card-image', '');
      preview.setAttribute('aria-hidden', 'true');
      if (artwork) {
        if (['none','upload'].includes(option.value)) preview.textContent = '▧';
        else if (posters) {
          posters.observe(preview);
          // Keyboard focus can reach a card before the scroll observer reports it.
          button.onfocus = () => poster(preview, option.value, select.name === 'loginArt');
        } else poster(preview, option.value, select.name === 'loginArt');
      } else if (select.name === 'font') {
        // A font library can be much larger than the built-in collection.
        if (uploaded && posters) posters.observe(preview);
        else preview.style.fontFamily = 'var(--crimson-core-face-' + option.value + ')';
        preview.textContent = 'Aa  34 °C   82%';
      } else if (select.name === 'intensity') {
        const count = {subtle:1, cinematic:2, dynamic:3}[option.value];
        for (let i = 0; i < count; i++) preview.append(span('', ''));
      } else if (select.name === 'apps') {
        button.dataset.ccApps = option.value;
        preview.className = 'cc-demoapps';
        preview.append(appCard(['Search','Beta','Install','Search your collection.']));
      } else if (select.name === 'surface') {
        // Resolve each finish in the current palette without changing form state.
        if (form.dataset.crimsonCoreContrast !== 'true') {
          const colors = form.ccAppearance?.surface?.(option.value);
          if (colors) for (const key of ['bg','panel','raised','line','border','text','success','accent']) {
            preview.style.setProperty('--crimson-core-' + key, colors[key]);
          }
        }
        const head = span('', t('Array'));
        head.append(span('', '●'));
        const disk = span('', t('Disk 1'));
        disk.append(span('', '60%'));
        preview.append(head, disk, span('', ''));
      }
      button.append(preview, span('', option.label));
      if (uploaded) button.append(span('cc-font-tag', t('Uploaded')));
      onClick(button, () => {
        if (!galleryLocked(select) && select.contains(option) && !option.disabled) {
          select.value = option.value;
          select.dispatchEvent(new Event('change', {bubbles:true}));
        }
        gallery.close();
      });
      grid.append(button);
    }
    gallery.showModal();
    grid.scrollTop = 0;
    const current = grid.querySelector('[aria-pressed=true]');
    const firstUpload = grid.querySelector('.cc-font-tag')?.parentElement;
    // Keep the beginning of a long library visible on first open.
    (firstUpload && !current?.querySelector('.cc-font-tag') ? firstUpload : current)?.focus();
  }
  const requested = new WeakSet();
  async function poster(preview, key, isLogin) {
    if (requested.has(preview)) return;
    requested.add(preview);
    // Decode only when the gallery is opened. Drawing a single frame keeps
    // every thumbnail still even for SVG login files with embedded animation.
    const image = new Image();
    const path = 'assets/login-' + key + '.svg';
    const isLayered = !isLogin && ['dial','orbit','reactor','relay','horizon'].includes(key);
    const subject = isLayered ? new Image() : null;
    if (offline) {
      const parts = isLogin ? [form.ccLoginAssets?.[path]] : form.ccHeaderAssets?.[key]?.match(/<svg\b[\s\S]*?<\/svg>/g);
      if (!parts?.[0]) { preview.textContent = '▧'; return; }
      image.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(parts[0]);
      if (subject) subject.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(parts[1]);
    } else {
      const file = key === 'tower' ? 'signal-tower' : key + '-wide';
      image.src = '/plugins/crimson-core/' + (isLogin ? path : 'assets/' + file + '.svg');
      if (subject) subject.src = '/plugins/crimson-core/assets/' + key + '.svg';
    }
    try {
      await Promise.all([image.decode(), subject?.decode()]);
      if (!gallery.open || !preview.isConnected) return;
      const canvas = create('canvas');
      canvas.width = 480;
      canvas.height = isLogin ? 270 : 124;
      const context = canvas.getContext('2d');
      context.drawImage(image, 0, 0, canvas.width, canvas.height);
      if (subject) {
        const width = Math.min(canvas.width, canvas.height * subject.naturalWidth / subject.naturalHeight);
        context.drawImage(subject, (canvas.width-width)/2, 0, width, canvas.height);
      }
      preview.append(canvas);
    } catch { preview.textContent = '▧'; }
  }
  return galleryFor;
};

// Settings-only tools. Keep shared profiles declarative and free of image data.
(() => {
  'use strict';
  const create = tag => document.createElement(tag);
  const byId = name => document.getElementById('cc-' + name);
  const tools = byId('profile-tools');
  const form = tools?.closest('form');
  const editor = form?.crimsonCoreEditor;
  if (!editor) return;
  const {t, rates, uploads:images, fontRoles, defaults:allDefaults, coreOnly} = editor;
  const loginService = form.ccCompanion?.service;
  const offline = form.getAttribute('action') === '#settings';
  const fields = form.elements;
  const omit = new Set(JSON.parse(tools.dataset.exclude));
  const defaults = Object.fromEntries(Object.entries(coreOnly(allDefaults)).filter(([k]) => !omit.has(k)));
  const colors = JSON.parse(tools.dataset.colors);
  const msg = text => byId('profile-message').textContent = text;
  const button = (label, handler) => {
    const b = create('button');
    b.type = 'button';
    b.textContent = label;
    b.addEventListener('click', handler);
    return b;
  };
  const looks = [
    ['Crimson Core','crimson','classic','tower','mono','off'],
    ['Midnight Relay','cobalt','glass','relay','space-grotesk','aurora'],
    ['Blackout','obsidian','classic','none','system','oled'],
    ['Neon Genesis','violet','modern','reactor','oxanium','mesh'],
    ['Deep Space','frost','glass','orbit','space-grotesk','stars'],
    ['Fallout','emerald','terminal','dial','jetbrains-mono','grid'],
    ['Solar Flare','amber','modern','horizon','oxanium','aurora'],
    ['Blood Moon','crimson','terminal','tower','jetbrains-mono','lines'],
    ['Cyberwave','rose','glass','orbit','oxanium','grid'],
    ['Arctic','frost','modern','horizon','system','grain']
  ];
  const id = () => Array.from(crypto.getRandomValues(new Uint8Array(8)),n=>n.toString(16).padStart(2,'0')).join('');
  const profiles = () => JSON.parse(fields.profiles.value);
  // A look carries only the custom values it actually uses. Apply the same
  // rule to incoming looks so older exports cannot reset inactive choices.
  function omitInactive(look) {
    if (look.palette!=='named') for (const k of Object.keys(look)) {
      if (k.startsWith('palette') && k!=='palette') delete look[k];
    }
    if (look.palette!=='custom') delete look.custom;
    if (!fontRoles.some(key=>look[key]==='device')) delete look.deviceFont;
  }
  function values() {
    const cfg = editor.read();
    const patch = Object.fromEntries(Object.entries(cfg).filter(([k,v]) => Object.hasOwn(defaults,k) && defaults[k]!==v));
    // Save an explicit Adaptive choice even when older looks with this preset
    // would have used the display rate.
    if (cfg.motionRate !== rates[cfg.performance]) patch.motionRate = cfg.motionRate;
    // Old looks without a separate login rate inherit their WebGUI rate.
    /* CC_COMBINED_ONLY */ patch.loginRate = cfg.loginRate; /* CC_END_COMBINED */
    for (const [key,value] of Object.entries(patch)) {
      if (!valid(key,value)) {
        fields[key].reportValidity();
        return null;
      }
    }
    omitInactive(patch);
    return patch;
  }
  const fontId=id=>/^font(?:[123]|-[a-f0-9]{32})$/.test(id);
  if (images.header) document.documentElement.style.setProperty('--cc-upload','url("/plugins/crimson-core/picture.php?slot=header")');
  function preview(patch, name) {
    const missing = editor.missingMedia(patch);
    if (missing) return msg(missing);
    const look = {...defaults, motionRate:rates[patch.performance ?? defaults.performance], /* CC_COMBINED_ONLY */ loginRate:'follow', /* CC_END_COMBINED */ ...patch};
    if (look.apps === 'classic') look.apps = 'native';
    omitInactive(look);
    for (const key of ['reduce','contrast']) look[key] ||= fields[key].checked;
    editor.apply(look);
    msg(t('{name} previewed. Save to apply or undo to go back.', {name}));
  }
  byId('presets').dataset.keywords = looks.map(([title]) => title).join(' ');
  for (const [title,palette,surface,art,font,ambient] of looks) {
    const row = {palette,surface,art,font,ambient/* CC_COMBINED_ONLY */ ,loginArt:art==='none'?'tower':art,loginRate:defaults.loginRate /* CC_END_COMBINED */};
    const label = t(title);
    const b = button(label, () => preview(row,label));
    b.dataset.preset = palette;
    const sample = create('span');
    sample.dataset.crimsonCore = palette;
    sample.dataset.crimsonCoreArt = art;
    sample.dataset.crimsonCoreSurface = surface;
    sample.setAttribute('aria-hidden','true');
    sample.className = 'cc-preset-sample';
    b.prepend(sample);
    byId('presets').append(b);
  }
  const capture = () => {
    const name = byId('name').value.trim();
    if (!/^[\p{L}\p{N}][\p{L}\p{N} .()_-]{0,35}$/u.test(name)) {
      msg(t('Enter a name of 1–36 characters, starting with a letter or digit.'));
      return null;
    }
    return name;
  };
  function editList(list, patch={}) {
    if (list.length>10) return msg(t('Keep up to ten saved looks.'));
    if (new Set(list.map(p=>p.name.toLowerCase())).size!==list.length) return msg(t('Choose a different name.'));
    const profiles = JSON.stringify(list);
    if (new TextEncoder().encode(profiles).length>18000) return msg(t('Profile storage is full. Export or remove a look.'));
    editor.apply({profiles,...patch});
    byId('name').value = '';
    msg(t('Profile list changed. Save changes to keep it.'));
  }
  // The same name is also used for Rename and Copy. Do not implicitly
  // submit all server settings or guess which profile action is intended.
  byId('name').addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.isComposing) e.preventDefault();
  });
  byId('capture').onclick = () => {
    const name=capture();
    const look = name && values();
    if (look) editList([...profiles(),{name,id:id(),values:look}]);
  };
  const rotation = [...form.querySelectorAll('[data-cc-rotate]')];
  let previous, scheduleState, rotationState;
  function renderProfiles() {
    const profilesChanged = previous !== fields.profiles.value;
    if (profilesChanged) {
      const list = profiles();
      previous = fields.profiles.value;
      const area = byId('saved');
      area.replaceChildren();
      if (!list.length) area.textContent = t('No saved looks yet.');
      for (const item of list) {
        const row = create('div');
        row.className = 'cc-tools';
        const patch = props => editList(list.map(p=>p===item ? {...p,...props} : p));
        row.append(button(item.name,()=>preview(item.values,item.name)),
          button(t('Update'),()=>{ const look=values(); if (look) patch({values:look}); }),
          button(t('Copy'),()=>{
            const suffix = ' ' + t('copy');
            const name = byId('name').value ? capture() :
              Array.from(item.name).slice(0, 36 - Array.from(suffix).length).join('') + suffix;
            if (name) editList([...list,{...item,name,id:id()}]);
          }),
          button(t('Rename'),()=>{
            const name=capture();
            if (name) patch({name});
            else { byId('name').value=item.name; byId('name').select(); msg(t('Edit the name, then choose Rename again.')); }
          }),
          button(t('Remove'),()=>{
            const reset={};
            for (const k of ['dayProfile','nightProfile']) if (fields[k].value===item.id) reset[k]='';
            if (Object.keys(reset).length) reset.schedule='off';
            editList(list.filter(p=>p!==item),reset);
          }));
        area.append(row);
      }
      for (const key of ['dayProfile','nightProfile']) {
        byId(key).replaceChildren(new Option(t('Base appearance'),''), ...list.map(p=>new Option(p.name,p.id)));
      }
    }
    const current = [fields.schedule.value,fields.clockDay.value,fields.clockNight.value,
      fields.dayProfile.value,fields.nightProfile.value].join('/');
    if (profilesChanged || scheduleState !== current) {
      scheduleState = current;
      for (const key of ['dayProfile','nightProfile']) byId(key).value=fields[key].value;
      const timed=fields.schedule.value==='time';
      for (const input of [fields.clockDay,fields.clockNight]) {
        input.disabled=!timed;
        input.required=timed;
      }
      fields.clockNight.setCustomValidity(timed && fields.clockNight.value===fields.clockDay.value ?
        t('Choose different day and night start times.') : '');
    }
    if (rotationState !== fields.rotationList.value) {
      rotationState = fields.rotationList.value;
      const selected = rotationState.split(',');
      for (const input of rotation) input.checked = selected.includes(input.dataset.ccRotate);
    }
  }
  for (const key of ['dayProfile','nightProfile']) byId(key).onchange=e=>editor.apply({[key]:e.target.value});
  for (const input of rotation) input.onchange=()=>editor.apply({
    rotationList:rotation.filter(i=>i.checked).map(i=>i.dataset.ccRotate).join(',')
  });
  byId('export').onclick=()=>{
    const look=values();
    if (!look) return;
    const a=create('a');
    a.href=URL.createObjectURL(new Blob([JSON.stringify({format:'crimson-core',version:1,values:look},null,2)],{type:'application/json'}));
    a.download='Crimson-Core-theme.json';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  };
  const hex=v=>typeof v==='string' && /^#[a-f0-9]{6}$/i.test(v);
  const surfaceKey=k=>['bg','panel','raised'].includes(k);
  const channels=value=>value.slice(1).match(/../g).map(c=>parseInt(c,16));
  function valid(k,v) {
    if (!Object.hasOwn(defaults,k) || typeof defaults[k]!==typeof v) return false;
    if (k==='apps' && v==='classic') return true;
    const el=fields[k];
    if (k==='deviceFont') return !v || /^[\p{L}\p{N}][\p{L}\p{M}\p{N} .()_-]{0,63}$/u.test(v);
    if (k==='paletteName') return /^[\p{L}\p{N}][\p{L}\p{M}\p{N} .()_-]{0,31}$/u.test(v);
    if (fontRoles.includes(k) && fontId(v)) return true;
    if (k==='custom' || ['paletteAccent','paletteBorder','paletteSoft'].includes(k)) return hex(v);
    if (k==='colors') {
      const map=JSON.parse(v);
      return !!map && typeof map==='object' && !Array.isArray(map) &&
        Object.entries(map).every(([key,color])=>Object.hasOwn(colors,key) && hex(color) &&
          (!surfaceKey(key) || Math.max(...channels(color))<=112));
    }
    if (typeof v==='boolean') return true;
    if (typeof v==='number') return Number.isInteger(v) && v>=Number(el.min) && v<=Number(el.max);
    return Array.from(el.options || el).some(option=>option.value===v);
  }
  byId('import').onclick=()=>byId('file').click();
  // A slow file read must yield to a newer selection, edit or discard.
  let importing=0;
  for (const event of ['input','change','reset','submit']) {
    form.addEventListener(event,()=>importing++,true);
  }
  byId('file').onchange=async e=>{
    const file=e.target.files[0], request=++importing;
    e.target.value='';
    if (!file) return;
    try {
      if (file.size>16384) throw Error();
      const doc=JSON.parse(await file.text());
      if (request!==importing) return;
      // Combined releases exported both types of appearance. Import the
      // WebGUI part only and keep validation strict for all remaining keys.
      if (!Object.hasOwn(defaults, 'loginArt') && doc?.values && typeof doc.values==='object') {
        for (const key of ['loginArt','loginLayout','loginStyle','loginDim','loginMotion','loginIntensity','loginRate',
                           'loginEnvironment','loginParticles','loginLighting','loginReflections','loginEvents']) {
          delete doc.values[key];
        }
      }
      if (doc.format!=='crimson-core' || ![0,1].includes(doc.version) || Object.keys(doc).length!==3 ||
          !doc.values || Array.isArray(doc.values) || typeof doc.values!=='object' ||
          !Object.entries(doc.values).every(([k,v])=>valid(k,v))) throw Error();
      preview(doc.values,t('Imported theme'));
    } catch { if (request===importing) msg(t('Invalid or unsupported appearance file. Your settings are unchanged.')); }
  };

  const device='crimson-core-device-1';
  function loadDevice() {
  try {
    const prefs=JSON.parse(localStorage.getItem(device)||'{}');
    byId('device-palette').value=prefs.palette || '';
    byId('device-compact').checked=!!prefs.compact;
    byId('device-still').checked=!!prefs.still;
  } catch { /* Browser storage can be disabled. */ }
  }
  loadDevice();
  // A draft replacement (including Undo/Redo) supersedes the last action.
  // Profile actions set their own feedback after editor.apply returns.
  form.addEventListener('change',event=>{ if (event.target===form) msg(''); });
  form.addEventListener('reset',event=>{
    if (event.defaultPrevented) return;
    msg('');
    colorState = scheduleState = rotationState = undefined;
    setTimeout(()=>{loadDevice(); refreshColors();renderProfiles();},0);
  });
  byId('device-save').onclick=()=>{
    const prefs={palette:byId('device-palette').value,compact:byId('device-compact').checked,still:byId('device-still').checked};
    try {
      localStorage.setItem(device, JSON.stringify(prefs));
      window.dispatchEvent(new Event('crimson-core:device'));
      byId('device-status').textContent=t('Saved in this browser. Open another WebGUI page to see it.');
    } catch { byId('device-status').textContent=t('This browser has disabled local storage.'); }
  };
  const inputs={};
  const colorPanel = byId('colors').closest('[data-cc-section]');
  const sample = document.getElementById('crimson-core-sample');
  // Keep titles searchable before the user first opens the color picker.
  byId('colors').dataset.keywords = Object.values(colors).flatMap(title => [title,t(title)]).join(' ');
  const namedField = key => fields.palette.value === 'named' && ({border:'paletteBorder',soft:'paletteSoft'})[key];
  function buildColors() {
    const rows = document.createDocumentFragment();
    for (const [key,title] of Object.entries(colors)) {
      const row=create('div'), label=create('label'), picker=create('input');
      label.textContent=t(title);
      picker.type='color';
      picker.onchange=()=>{
        const color=picker.value;
        if (namedField(key)) return editor.apply({[namedField(key)]:color});
        if (surfaceKey(key) && Math.max(...channels(color))>112) {
          picker.value='#'+channels(color).map(c=>Math.min(c,112).toString(16).padStart(2,'0')).join('');
        }
        editor.apply({colors:JSON.stringify({...JSON.parse(fields.colors.value),[key]:picker.value})});
      };
      label.append(picker);
      const reset=button(t('Reset'),()=>{
        if (namedField(key)) return editor.apply({[namedField(key)]:defaults[namedField(key)]});
        const map=JSON.parse(fields.colors.value);
        delete map[key];
        editor.apply({colors:JSON.stringify(map)});
      });
      reset.setAttribute('aria-label',t('Reset {title}', {title:label.textContent}));
      row.append(label,reset);
      inputs[key]=picker;
      rows.append(row);
    }
    byId('colors').append(rows);
  }
  byId('generate').onclick=()=>editor.apply({palette:'custom',colors:'{}'});
  byId('clear-colors').onclick=()=>editor.apply({colors:'{}'});
  let colorState;
  function refreshColors() {
    if (colorPanel.hidden) return;
    if (!colorState && !byId('colors').childElementCount) buildColors();
    const key=[fields.colors.value,sample.dataset.crimsonCore,sample.dataset.crimsonCoreLight,
      fields.custom.value,fields.paletteAccent.value,fields.paletteBorder.value,fields.paletteSoft.value,fields.ambient.value,fields.contrast.checked,fields.surface.value,fields.tint.value,fields.edge.value,fields.chroma.value].join('/');
    if (colorState===key) return;
    colorState=key;
    const overrides=JSON.parse(fields.colors.value);
    const css=getComputedStyle(sample);
    const get=k=>css.getPropertyValue('--crimson-core-'+k).trim();
    for (const [k,picker] of Object.entries(inputs)) {
      const value=namedField(k) ? fields[namedField(k)].value : overrides[k] || get(k==='light' ? 'beacon' : k) || get('accent');
      if (hex(value) && picker.value !== value.toLowerCase()) picker.value=value;
    }
    if (hex(get('text')) && hex(get('panel'))) {
      const lum=c=>channels(c).map(v=>v/255).reduce((s,x,i)=>s+[.2126,.7152,.0722][i]*(x<=.04045?x/12.92:((x+.055)/1.055)**2.4),0);
      const text=lum(get('text'))+.05, panel=lum(get('panel'))+.05;
      const ratio=Math.max(text,panel)/Math.min(text,panel);
      byId('contrast').textContent=t('Text contrast on panel {ratio}∶1 · {result}',
        {ratio:ratio.toFixed(1), result:ratio>=4.5?t('Pass'):t('Check contrast')});
    }
  }
  document.addEventListener('crimson-core:appearance',()=>{ renderProfiles(); refreshColors(); });
  document.addEventListener('crimson-core:calendar', refreshColors);
  colorPanel.addEventListener('crimson-core:section', refreshColors);
  renderProfiles();
  refreshColors();

  // Each file has its own request and revision, including in a multi-file selection.
  let uploads=0;
  function busy(delta) {
    uploads+=delta;
    form.dispatchEvent(new CustomEvent('crimson-core:upload-busy', {detail:uploads>0}));
  }
  // Uploads commit immediately, but their suggested selection must yield to
  // a later picker change, profile preview, reset or undo during the request.
  function trackChoice(field) {
    const start = field.value;
    let changed = false;
    const observe = () => { changed ||= field.value !== start; };
    document.addEventListener('crimson-core:appearance',observe);
    return {
      unchanged: () => !changed && field.value === start,
      stop: () => document.removeEventListener('crimson-core:appearance',observe)
    };
  }
  async function transfer(slot,file,controller,font=false) {
    const login = slot==='login' && loginService;
    const data=new FormData();
    for (const key of ['csrf_token',login?'crimson_core_login_csrf':'crimson_core_csrf']) data.set(key,window.csrf_token||'');
    data.set('action','upload');
    data.set('slot',slot);
    data.set('imageRevision',images[slot] || '');
    if (file) data.set('image',file);
    else data.set('clear','yes');
    const timeout=setTimeout(()=>controller.abort(),30000);
    try {
      const response=await fetch(login?loginService+'save.php':form.action,{method:'POST',body:data,mode:'same-origin',redirect:'error',signal:controller.signal});
      const result=await response.json();
      if (controller.signal.aborted || typeof result?.message!=='string' || !result.message) throw Error();
      if (!response.ok && result.ok===false) return result;
      const rev=result.imageRevision;
      if (!response.ok || result.ok!==true || typeof rev!=='string' ||
          (file ? !/^[0-9a-f]{64}$/.test(rev) : rev!=='') ||
          (slot==='font' && (!fontId(result.fontId) || typeof result.fontName!=='string' || !result.fontName))) throw Error();
      return result;
    } catch {
      throw Error(font ? t('Font change unconfirmed. Reload Settings before trying again.') :
        t('Image change unconfirmed. Reload Settings before trying again.'));
    } finally { clearTimeout(timeout); }
  }
  for (const box of form.querySelectorAll('.cc-upload')) {
    const slot=box.dataset.slot, login=slot==='login', background=slot==='background';
    const name=background?'ambient':login?'loginArt':'art';
    const status=box.querySelector('[role=status]');
    let lastUrl;
    const uploadButton=box.querySelector('[data-upload]');
    const clearButton=box.querySelector('[data-clear]');
    clearButton.disabled=!images[slot];
    async function upload(clear) {
      if (form.getAttribute('aria-busy')==='true' || uploadButton.disabled) return;
      const controls=box.querySelectorAll('button,input');
      controls.forEach(b=>b.disabled=true);
      busy(1);
      const choice = trackChoice(fields[name]);
      let cancel;
      try {
        const file=box.querySelector('input').files[0];
        if (!clear) {
          if (!file || !['image/png','image/jpeg','image/webp'].includes(file.type) || file.size>1572864)
            throw Error(t('Choose PNG, JPEG or WebP up to 1.5 MiB.'));
          const bmp=await createImageBitmap(file);
          const ok=bmp.width*bmp.height<=16777216 && Math.max(bmp.width,bmp.height)<=8192;
          bmp.close();
          if (!ok) throw Error(t('Use an image up to 16 megapixels with each side at most 8192 pixels.'));
        }
        if (!offline) {
          const controller=new AbortController();
          cancel=button(t('Cancel upload'),()=>controller.abort());
          clearButton.after(cancel);
          status.textContent=t('Updating image…');
          const result=await transfer(slot,clear?null:file,controller);
          status.textContent=result.message;
          if (!result.ok) return;
          images[slot]=result.imageRevision;
        } else {
          status.textContent=t('Preview only. No image was uploaded.');
          images[slot]=!clear;
          if (lastUrl) URL.revokeObjectURL(lastUrl);
        }
        lastUrl=clear ? '' : offline ? URL.createObjectURL(file) :
          (login && loginService || '/plugins/crimson-core/')+'picture.php?slot='+slot+'&v='+encodeURIComponent(images[slot]);
        if (login) form.ccLoginUrl=lastUrl;
        else document.documentElement.style.setProperty(background?'--cc-background-upload':'--cc-upload',lastUrl?'url("'+lastUrl+'")':'none');
        // Repair history first so resetting the invalid selection does not
        // create a new branch that drops unrelated redo steps.
        if (clear) editor.forgetUpload([name], 'upload');
        if (clear ? fields[name].value==='upload' : choice.unchanged()) {
          editor.apply({[name]:clear?allDefaults[name]:'upload'});
        }
        document.dispatchEvent(new Event('crimson-core:upload'));
      } catch (error) {
        status.textContent=error.message || t('Upload failed.');
      } finally {
        choice.stop();
        cancel?.remove();
        controls.forEach(b=>b.disabled=false);
        clearButton.disabled=!images[slot];
        busy(-1);
      }
    }
    uploadButton.onclick=()=>upload(false);
    clearButton.onclick=()=>upload(true);
  }

  const library=byId('font-library'), list=byId('font-list');
  const input=library.querySelector('input'), add=library.querySelector('[data-upload]');
  const status=library.querySelector('[role=status]');
  const faces=new Map();
  const groups=fontRoles.map(k=>fields[k].querySelector('optgroup'));
  // Distinct files can share a filename. Keep both selectable in every role.
  const labels=new Map();
  function distinct(id,label) {
    const other=labels.get(label);
    if (other && other!==id) label+=' ('+id.slice(-6)+')';
    labels.set(label,id);
    return label;
  }
  Array.from(groups[0].children).forEach((option,i)=>{
    const label=distinct(option.value,option.label);
    if (label!==option.label) for (const group of groups) group.children[i].textContent=label;
  });
  function listFont(id,label) {
    const row=create('div');
    row.dataset.fontId=id;
    const name=create('span');
    name.textContent=label;
    const remove=create('button');
    remove.type='button';
    remove.textContent=t('Remove');
    remove.dataset.clear='';
    remove.setAttribute('aria-label',t('Remove {name}',{name:label}));
    row.append(name,remove);
    list.append(row);
  }
  // Leave the file rows unbuilt until Typography is visible.
  const typography=library.closest('[data-cc-section]');
  function showLibrary() {
    if (typography.hidden || !library.open || list.childElementCount) return;
    for (const option of groups[0].children) listFont(option.value,option.label);
  }
  list.onclick=e=>{
    const row=e.target.closest('[data-clear]')?.closest('[data-font-id]');
    if (row) changeFonts(row.dataset.fontId);
  };
  typography.addEventListener('crimson-core:section',showLibrary);
  library.addEventListener('toggle',showLibrary);
  showLibrary();

  function register(id,label,rev,face) {
    const existing = Object.hasOwn(images,id);
    if (existing && offline) return;
    images[id]=rev;
    // Restoring the original bytes can repair an entry whose browser face
    // already failed to decode. Refresh the source without duplicating rows.
    if (existing) {
      byId('file-'+id)?.remove();
      if (faces.has(id)) document.fonts.delete(faces.get(id));
      groups[0].querySelector('[value="'+id+'"]').dataset.revision=rev;
    } else label=distinct(id,label);
    const family='Crimson Upload '+id.replace(/^font-?/,'');
    if (offline) face.family=family;
    // The uploaded bytes were decoded for validation. Keep a lazy URL for
    // the installed face so a large selection need not stay in memory.
    else face=new FontFace(family,'url("/plugins/crimson-core/picture.php?slot='+id+'&v='+rev+'")',{weight:'100 900',display:'swap'});
    document.fonts.add(face);
    faces.set(id,face);
    // Selectors and family names use validated IDs only. The label is plain text.
    const style=create('style');
    style.id='cc-file-'+id;
    const token='--crimson-core-face-'+id;
    const selector=':is(html[data-crimson-core],#crimson-core-settings,#crimson-core-sample)';
    style.textContent=selector+'{'+token+':"'+family+'",system-ui,var(--crimson-core-cjk),sans-serif}'+
      selector+'[data-crimson-core-font="'+id+'"]{--crimson-core-font:var('+token+')}';
    document.head.append(style);
    if (existing) return;
    for (const group of groups) {
      const select=group.parentElement, before=select.value;
      const missing = select.querySelector('option[disabled][value="'+id+'"]');
      // Preserve the saved selection on Discard even if the user has
      // previewed another face while the original file was missing.
      const option=new Option(label,id,!!missing?.defaultSelected);
      missing?.remove();
      if (group===groups[0]) option.dataset.revision=rev;
      group.append(option);
      group.hidden=false;
      select.value=before;
    }
    listFont(id,label);
  }
  function unregister(id) {
    const patch={};
    for (const key of fontRoles) if (fields[key].value===id) patch[key]=defaults[key];
    delete images[id];
    byId('file-'+id)?.remove();
    if (faces.has(id)) document.fonts.delete(faces.get(id));
    faces.delete(id);
    for (const [label,value] of labels) if (value===id) labels.delete(label);
    list.querySelector('[data-font-id="'+id+'"]').remove();
    for (const group of groups) {
      const option = group.querySelector('[value="'+id+'"]');
      if (option.defaultSelected) {
        // A disabled theme may still have this font saved. Match the
        // server's missing-file placeholder when Discard resets the form.
        const missing = new Option(t('Missing uploaded font'), id, true, false);
        missing.disabled = true;
        group.after(missing);
      }
      option.remove();
      group.hidden=!group.childElementCount;
    }
    editor.forgetUpload(fontRoles, id);
    editor.apply(patch);
  }
  async function changeFonts(remove) {
    if (add.disabled || form.getAttribute('aria-busy')==='true') return;
    const files=Array.from(input.files);
    const invalid=t('Choose a valid WOFF2, WOFF, TTF or OTF up to 1.5 MiB.');
    if (!remove && !files.length) { status.textContent=invalid; return; }
    input.disabled=add.disabled=true;
    form.classList.add('cc-font-uploading');
    busy(1);
    const choice = trackChoice(fields.font);
    const controller=new AbortController();
    const cancel=button(t('Cancel upload'),()=>controller.abort());
    add.after(cancel);
    status.textContent=t('Updating font…');
    const notices=[];
    let interrupted=false;
    try {
      if (remove) {
        const result=offline ? {ok:true,message:t('Preview only. No font was uploaded.')} : await transfer(remove,null,controller,true);
        status.textContent=result.message;
        if (result.ok) unregister(remove);
        return;
      }
      let first;
      for (const file of files) {
        if (controller.signal.aborted) break;
        status.textContent=t('Updating font…')+' '+file.name;
        let face, bytes;
        try {
          if (!file.size || file.size>1572864 || !/\.(woff2?|ttf|otf)$/i.test(file.name)) throw Error();
          bytes=await file.arrayBuffer();
          face=await new FontFace('Crimson Pending',bytes,{weight:'100 900'}).load();
        } catch { notices.push(file.name+' — '+invalid); continue; }
        if (controller.signal.aborted) break;
        let id;
        if (offline) {
          const hash=new Uint8Array(await crypto.subtle.digest('SHA-256',bytes));
          const rev=Array.from(hash,x=>x.toString(16).padStart(2,'0')).join('');
          id='font-'+rev.slice(0,32);
          register(id,file.name.replace(/\.[^.]+$/,''),rev,face);
        } else {
          const result=await transfer('font',file,controller,true);
          if (!result.ok || result.fontWarning) notices.push(file.name+' — '+result.message);
          if (!result.ok) continue;
          id=result.fontId;
          register(id,result.fontName,result.imageRevision,face);
        }
        if (!first && choice.unchanged() && !fontId(fields.font.value)) editor.apply({font:id});
        first=id;
      }
      interrupted=controller.signal.aborted;
      status.textContent=interrupted ? t('Upload cancelled.') :
        offline ? t('Preview only. No font was uploaded.') : t('Fonts stored on this server. Save your selection to apply.');
    } catch (error) {
      interrupted=true;
      status.textContent=error.message || t('Upload failed.');
    } finally {
      choice.stop();
      if (notices.length) status.textContent=(interrupted?status.textContent+' ':'')+notices.join(' · ');
      cancel.remove();
      if (!remove) input.value='';
      input.disabled=add.disabled=false;
      form.classList.remove('cc-font-uploading');
      busy(-1);
    }
  }
  add.onclick=()=>changeFonts();
})();

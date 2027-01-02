// Shared by the editor, schedules and holiday-enabled pages only.
function calendarController(start, offset, refresh) {
  if (start?.dataset.calendar) {
    const plan = JSON.parse(start.dataset.calendar);
    calendars[plan.region] = plan;
  }
  globalThis.ccHoliday = {holidayPreferences,holidayDate,holidayArt,holidayDates,holidayEnabled,holidayMatch,zone:start?.dataset.zone,now:()=>Date.now()+offset};
  let formatter, timer, enabled, current, theme, season, calendarKey;
  let fetching, retry, scheduled;
  let nextMidnight = 0, previousTime = 0;
  function schedule(on, region, skip) {
    clearTimeout(timer);
    if (!on) return null;
    const now = Date.now() + offset;
    // The head already knows today's exact boundaries in the server's
    // timezone. Avoid Intl construction and a midnight search on first paint.
    const {day, dayStart, midnight} = start?.dataset || {};
    if (day && now >= Number(dayStart) && now < Number(midnight)) {
      timer = setTimeout(refresh, Number(midnight) - now + 10);
      const [year, month, date] = day.split('-').map(Number);
      return holidayOn(year, month, date, region, skip);
    }
    // After midnight, and in the offline preview, resolve in the browser.
    try {
      formatter ??= calendarFormat(start?.dataset.zone);
    } catch (error) {
      if (error instanceof RangeError) return null;
      throw error;
    }
    // Visibility and profile changes within the same day can reuse the
    // boundary. Recalculate on clock rollback or after a suspended tab wakes.
    if (now < previousTime || now >= nextMidnight) {
      const today = formatter.format(now);
      // Find the next local midnight, including 23- and 25-hour days.
      let low = now, high = now + 27 * 3600000;
      while (high - low > 1) {
        const mid = Math.floor((low + high) / 2);
        if (formatter.format(mid) === today) low = mid;
        else high = mid;
      }
      nextMidnight = high;
    }
    previousTime = now;
    timer = setTimeout(refresh, nextMidnight - now + 10);
    return holidayAt(formatter, now, region, skip);
  }

  function resolve(saved, resolved, controls, checkDate) {
    const region = resolved?.crimsonCoreRegion ?? controls?.region?.value ?? saved?.crimsonCoreRegion ?? 'us';
    const skip = resolved?.crimsonCoreHolidaySkip ?? controls?.holidaySkip?.value ?? saved?.crimsonCoreHolidaySkip ?? '';
    // The companion follows the same calendar even when the WebGUI is
    // disabled. Only a connected editor can opt its preview into this path.
    const editingLogin = controls?.login?.checked && controls.login.form.ccCompanion;
    const allow = resolved?.crimsonCoreHolidays ?? (controls ? controls.holidays.checked && (controls.enabled.checked || !!editingLogin) : saved?.crimsonCoreHolidays);
    const on = allow === 'on' || allow === true;
    const settingsKey = region + '/' + skip;
    if (checkDate || on !== enabled || calendarKey !== settingsKey) scheduled = schedule(on, region, skip);
    let id = scheduled;
    enabled = on;
    calendarKey = settingsKey;
    let illustration;
    if (id && !globalThis.ccPanorama) {
      // A long-lived tab or a settings change can reach a holiday without a
      // preload. Share the editor's ordered script queue and recheck the date.
      if (!fetching && start?.dataset.festivals && !retry?.pending()) {
        fetching = document.getElementById('cc-festival-art') || document.createElement('script');
        const finish = () => {
          if (!globalThis.ccPanorama) {
            fetching.remove();
            if (scheduled) (retry ??= retryAt(refresh)).fail();
          }
          fetching = null;
          refresh();
        };
        fetching.addEventListener('load', finish, {once:true});
        fetching.addEventListener('error', finish, {once:true});
        if (!fetching.isConnected) {
          fetching.id = 'cc-festival-art';
          fetching.async = false;
          fetching.src = start.dataset.festivals;
          document.head.append(fetching);
        }
      }
      id = null;
    } else if (retry) {
      retry.stop();
      retry = null;
    }
    if (id && id !== current) illustration = holidayArt(id);
    const changed = id !== current;
    const key = id && 'holiday-' + id;
    if (changed) {
      season?.remove();
      current = id;
      theme = illustration;
      season = id ? installHoliday(key, theme) : null;
    }
    return {id, key, theme, changed};
  }

  function updateControls(panel, art, id, theme, changed) {
    const surface = document.getElementById('cc-background-renderer');
    if (surface && surface.dataset.crimsonCoreArt !== art) surface.dataset.crimsonCoreArt = art;
    const controls = panel.elements;
    const note = document.getElementById('crimson-core-holiday-status');
    const menu = document.getElementById('demo-palette');
    const setDisabled = (el, value) => { if (el && el.disabled !== value) el.disabled = value; };
    setDisabled(panel.querySelector('.crimson-core-choice'), !!id);
    setDisabled(controls.art, !!id);
    setDisabled(controls.loginArt, !!id || controls.login?.checked === false);
    setDisabled(menu, !!id);
    if (note.hidden !== !id || changed || (id && note.dataset.event !== holidayOn.label)) {
      note.dataset.event = holidayOn.label || '';
      note.hidden = !id;
      const t = window.crimsonCoreText || (text => text);
      note.textContent = id ? t('{holiday} is active today. Turn off Holidays to edit your usual palette and artwork.')
        .replace('{holiday}', t(holidayOn.label || theme.name)) : '';
    }
    for (const name of ['wordmark','animated','motion','scan','opacity','saturation','brightness','vignette','halo']) {
      setDisabled(controls[name], art === 'none');
    }
    for (const name of ['intensity','speed','particles']) {
      setDisabled(controls[name], art === 'none' || !controls.animated.checked);
    }
  }
  return {resolve, updateControls, get enabled() { return enabled; }};
}

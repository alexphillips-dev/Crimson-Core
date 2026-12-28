// Shared by the editor, schedules and holiday-enabled pages only.
function calendarController(start, offset, refresh) {
  let formatter, timer, enabled, current, theme, season, calendarKey;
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
    const allow = resolved?.crimsonCoreHolidays ?? (controls ? controls.holidays.checked && controls.enabled.checked : saved?.crimsonCoreHolidays);
    const on = allow === 'on' || allow === true;
    const settingsKey = region + '/' + skip;
    const id = checkDate || on !== enabled || calendarKey !== settingsKey
      ? schedule(on, region, skip) : current;
    enabled = on;
    calendarKey = settingsKey;
    const changed = id !== current;
    const key = id && 'holiday-' + id;
    if (changed) {
      season?.remove();
      current = id;
      theme = id ? holidayArt(id) : null;
      season = id ? installHoliday(key, theme) : null;
    }
    return {id, key, theme, changed};
  }

  function updateControls(panel, art, id, theme, changed) {
    const controls = panel.elements;
    const note = document.getElementById('crimson-core-holiday-status');
    const menu = document.getElementById('demo-palette');
    const setDisabled = (el, value) => { if (el && el.disabled !== value) el.disabled = value; };
    setDisabled(panel.querySelector('.crimson-core-choice'), !!id);
    setDisabled(controls.art, !!id);
    setDisabled(controls.loginArt, !!id || controls.login?.checked === false);
    setDisabled(menu, !!id);
    if (note.hidden !== !id || changed) {
      note.hidden = !id;
      // Reuse the translated date labels. An overlapping holiday has no
      // checkbox of its own, so its combined name lives in the editor catalog.
      const t = window.crimsonCoreText || (text => text);
      const label = id && panel.querySelector('[data-cc-skip="' + id + '"]')?.closest('label');
      note.textContent = id ? t('{holiday} is active today. Turn off Holidays to edit your usual palette and artwork.')
        .replace('{holiday}', label?.textContent.trim() || t(theme.name)) : '';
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

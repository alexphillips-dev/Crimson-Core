// This inline script runs before any theme CSS. Only the resolved appearance
// reaches the document. The saved choices stay on the script for midnight.
(() => {
  'use strict';
  /*SHARED*/
  const start = document.currentScript;
  const {clock, zone, config} = start.dataset;
  const appearance = JSON.parse(config);
  start.dataset.started = Date.now();
  try {
    const id = holidayAt(calendarFormat(zone), Number(clock));
    if (id) {
      const key = 'holiday-' + id;
      installHoliday(key, holidayArt(id));
      appearance.crimsonCore = appearance.crimsonCoreArt = key;
    }
  } catch (error) {
    // A browser without the server's timezone can still show the saved theme.
    if (!(error instanceof RangeError)) throw error;
  } finally {
    Object.assign(document.documentElement.dataset, appearance);
  }
})();

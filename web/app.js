(() => {
  const term = document.querySelector('.term');
  const replay = term.querySelector('.replay');
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
    replay.hidden = false;
    replay.addEventListener('click', () => {
      term.classList.remove('play');
      void term.offsetWidth;
      term.classList.add('play');
    });
  }

  // El gráfico se lee sin script (rótulos y tabla). Con script, además, día por día:
  // el puntero o las flechas eligen una barra y su cifra aparece encima.
  const bars = document.querySelector('.bars');
  const days = [...bars.children];
  const tip = bars.parentElement.querySelector('.tip');
  const { from, peak, label, unit, unitOne } = bars.dataset;
  const format = new Intl.DateTimeFormat(document.documentElement.lang, { weekday: 'short', month: 'short', day: 'numeric', timeZone: 'UTC' });
  const describe = (i) => {
    const day = new Date(`${from}T12:00:00Z`);
    day.setUTCDate(day.getUTCDate() + i);
    const count = days[i].dataset.v;
    return `${format.format(day)}: ${count} ${count === '1' ? unitOne : unit}`;
  };
  const clamp = (i) => Math.max(0, Math.min(days.length - 1, i));
  let current = -1;
  const select = (i) => {
    if (current >= 0) days[current].classList.remove('on');
    current = i;
    tip.hidden = i < 0;
    if (i < 0) return;
    const bar = days[i];
    bar.classList.add('on');
    tip.textContent = describe(i);
    const half = tip.offsetWidth / 2;
    const margin = parseFloat(getComputedStyle(bars.parentElement).marginLeft);
    tip.style.left = `${Math.max(half - margin, Math.min(bars.offsetWidth - half, bar.offsetLeft + bar.offsetWidth / 2))}px`;
    bars.setAttribute('aria-valuenow', i);
    bars.setAttribute('aria-valuetext', describe(i));
  };
  const under = (event) => {
    const box = bars.getBoundingClientRect();
    return clamp(Math.floor(((event.clientX - box.left) / box.width) * days.length));
  };
  bars.tabIndex = 0;
  bars.setAttribute('role', 'slider');
  bars.setAttribute('aria-label', label);
  bars.setAttribute('aria-orientation', 'horizontal');
  bars.setAttribute('aria-valuemin', 0);
  bars.setAttribute('aria-valuemax', days.length - 1);
  bars.setAttribute('aria-valuenow', peak);
  bars.setAttribute('aria-valuetext', describe(+peak));
  bars.addEventListener('pointermove', (event) => select(under(event)));
  bars.addEventListener('pointerdown', (event) => select(under(event)));
  bars.addEventListener('pointerleave', (event) => {
    if (event.pointerType === 'mouse' && document.activeElement !== bars) select(-1);
  });
  bars.addEventListener('focus', () => {
    if (current < 0) select(+peak);
  });
  bars.addEventListener('blur', () => select(-1));
  bars.addEventListener('keydown', (event) => {
    const step = { ArrowLeft: -1, ArrowDown: -1, ArrowRight: 1, ArrowUp: 1 }[event.key];
    const start = current < 0 ? +peak : current;
    let next;
    if (step) next = start + step;
    else if (event.key === 'Home') next = 0;
    else if (event.key === 'End') next = days.length - 1;
    else return;
    event.preventDefault();
    select(clamp(next));
  });

  // El mapa de calor: el puntero o el dedo eligen una hora.
  const grid = document.querySelector('.heat .grid');
  const cells = [...grid.querySelectorAll('i')];
  const hourTip = grid.querySelector('.tip');
  const hourFormat = new Intl.DateTimeFormat(document.documentElement.lang, { weekday: 'short', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit', hourCycle: 'h23', timeZone: 'UTC' });
  let lit = null;
  const point = (cell) => {
    if (lit) lit.classList.remove('on');
    lit = cell;
    hourTip.hidden = !cell;
    if (!cell) return;
    cell.classList.add('on');
    const when = new Date(`${grid.dataset.from}T00:00:00Z`);
    when.setUTCHours(cells.indexOf(cell));
    const count = cell.dataset.v;
    hourTip.textContent = `${hourFormat.format(when)}: ${count} ${count === '1' ? grid.dataset.unitOne : grid.dataset.unit}`;
    const half = hourTip.offsetWidth / 2;
    hourTip.style.left = `${Math.max(half, Math.min(grid.offsetWidth - half, cell.offsetLeft + cell.offsetWidth / 2))}px`;
    hourTip.style.top = `${cell.offsetTop - hourTip.offsetHeight - 7}px`;
  };
  const pick = (event) => {
    const cell = event.target.closest('.cells i');
    if (cell) point(cell);
  };
  grid.addEventListener('pointermove', pick);
  grid.addEventListener('pointerdown', pick);
  grid.addEventListener('pointerleave', (event) => {
    if (event.pointerType === 'mouse') point(null);
  });
})();

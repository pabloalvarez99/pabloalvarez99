(() => {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Lo que se anima al llegar a la pantalla. Sin script, o sin movimiento, ya está en su estado final.
  const onArrive = (element, start) => {
    if (still) return;
    element.classList.add('wait');
    new IntersectionObserver((entries, observer) => {
      if (!entries.some((entry) => entry.isIntersecting)) return;
      observer.disconnect();
      element.classList.remove('wait');
      start?.();
    }, { threshold: 0.3 }).observe(element);
  };

  const term = document.querySelector('.term');
  if (term) {
    const replay = term.querySelector('.replay');
    replay.hidden = still;
    replay.addEventListener('click', () => {
      term.classList.remove('play');
      void term.offsetWidth;
      term.classList.add('play');
    });
    onArrive(term, () => term.classList.add('play'));
  }

  // El menú del teléfono se cierra al elegir, al tocar fuera y con Escape.
  const menu = document.querySelector('.menu');
  menu.addEventListener('click', (event) => {
    if (event.target.closest('a')) menu.open = false;
  });
  document.addEventListener('pointerdown', (event) => {
    if (!menu.contains(event.target)) menu.open = false;
  });
  menu.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape') return;
    menu.open = false;
    menu.querySelector('summary').focus();
  });

  // La sección que se está leyendo queda marcada en el menú.
  const links = new Map([...document.querySelectorAll('.wide a')].map((link) => [link.hash.slice(1), link]));
  const reading = new IntersectionObserver((entries) => {
    for (const { target, isIntersecting } of entries) {
      if (isIntersecting) links.get(target.id).setAttribute('aria-current', 'location');
      else links.get(target.id).removeAttribute('aria-current');
    }
  }, { rootMargin: '-40% 0px -59% 0px' });
  for (const id of links.keys()) reading.observe(document.getElementById(id));

  // El gráfico se lee sin script (rótulos y tabla). Con script, además, día por día:
  // el puntero o las flechas eligen una barra y su cifra aparece encima.
  const bars = document.querySelector('.bars');
  onArrive(bars);
  const days = [...bars.children];
  const tip = bars.parentElement.querySelector('.tip');
  const { peak, label, nth, unit, unitOne } = bars.dataset;
  const describe = (i) => {
    const count = days[i].dataset.v;
    return `${nth} ${i + 1}: ${count} ${count === '1' ? unitOne : unit}`;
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
  let lit = null;
  const point = (cell) => {
    if (lit) lit.classList.remove('on');
    lit = cell;
    hourTip.hidden = !cell;
    if (!cell) return;
    cell.classList.add('on');
    const idx = cells.indexOf(cell);
    const count = cell.dataset.v;
    hourTip.textContent = `${grid.dataset.nth} ${Math.floor(idx / 24) + 1}, ${String(idx % 24).padStart(2, '0')}:00: ${count} ${count === '1' ? grid.dataset.unitOne : grid.dataset.unit}`;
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

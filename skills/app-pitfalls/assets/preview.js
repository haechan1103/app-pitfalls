(() => {
  const { cards, labels: L } = JSON.parse(document.querySelector('#model').textContent);
  const panels = Array.from(document.querySelectorAll('article'));
  const links = Array.from(document.querySelectorAll('nav a'));
  const statuses = cards.map(() => 'untested');
  const notice = document.getElementById('notice');
  const preview = document.getElementById('preview');
  const includeAll = document.getElementById('all');
  const text = preview.querySelector('textarea');
  let current = 0;

  function refresh() {
    const count = statuses.filter(s => s !== 'untested').length;
    document.querySelector('progress').value = count;
    document.getElementById('counter').textContent = count + ' / ' + cards.length + ' ' + L.done;
    notice.textContent = '';
    const lines = [L.prompt];
    cards.forEach((card, i) => {
      const state = statuses[i];
      const panel = panels[i];
      panel.hidden = current !== i;
      links[i].setAttribute('aria-current', String(i === current));
      links[i].querySelector('.mark').textContent = {untested:'↗', ok:'✓', failed:'!'}[state];
      links[i].dataset.outcome = state;
      links[i].setAttribute('aria-label', card.title + ', ' + L[state]);
      panel.querySelectorAll('[data-status]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.status === state)));
      if (!includeAll.checked && i !== current) return;
      lines.push('', (i + 1) + '. ' + card.title + ' [' + L[state] + ']', card.where, card.try,
        L.expect + ' — ' + card.expect, card.checks.join(', '));
    });
    text.value = lines.join('\n');
  }
  function activate(i, focus) {
    current = i;
    refresh();
    if (focus) panels[i].querySelector('h2').focus({ preventScroll: true });
    const rect = panels[i].getBoundingClientRect();
    if (rect.top < 0 || rect.top > window.innerHeight * .55) panels[i].scrollIntoView({ block: 'start' });
  }
  links.forEach((link, i) => link.addEventListener('click', e => {
    e.preventDefault();
    activate(i, false);
  }));
  panels.forEach((panel, i) => {
    panel.querySelectorAll('[data-status]').forEach(button => button.addEventListener('click', () => {
      statuses[i] = button.dataset.status;
      refresh();
    }));
    panel.querySelector('.next')?.addEventListener('click', () => activate((i + 1) % panels.length, true));
  });
  includeAll.addEventListener('change', refresh);
  document.getElementById('copy').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(text.value);
      notice.textContent = L.copied;
    } catch {
      preview.open = true;
      text.focus();
      text.select();
      notice.textContent = L.manual;
    }
  });
  const requested = links.findIndex(l => l.hash === location.hash);
  if (requested >= 0) current = requested;
  document.body.classList.add('interactive');
  refresh();
})();

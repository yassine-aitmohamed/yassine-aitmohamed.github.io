(() => {
  const root = document.documentElement;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  document.querySelectorAll('.toggle').forEach(b => {
    b.addEventListener('click', () => {
      const open = b.getAttribute('aria-expanded') === 'true';
      b.setAttribute('aria-expanded', String(!open));
      b.nextElementSibling.classList.toggle('open', !open);
    });
  });

  document.querySelectorAll('[data-schema]:not(.kw)').forEach(el => {
    el.addEventListener('mouseenter', () => { if (window.showSchema) window.showSchema(+el.dataset.schema); });
  });

  const papers = document.querySelector('ol.papers');
  document.querySelectorAll('.kw').forEach(k => {
    const enter = () => {
      if (window.showSchema) window.showSchema(+k.dataset.schema);
      const ns = k.dataset.papers.split(' ').filter(Boolean);
      if (!ns.length || !papers) return;
      papers.classList.add('focus');
      papers.querySelectorAll('li').forEach(li => li.classList.toggle('lit', ns.includes(li.dataset.n)));
    };
    const leave = () => {
      if (!papers) return;
      papers.classList.remove('focus');
      papers.querySelectorAll('li.lit').forEach(li => li.classList.remove('lit'));
    };
    k.addEventListener('focus', enter); k.addEventListener('blur', leave);
  });

  const copyBtn = document.getElementById('copy-email');
  if (copyBtn) {
    const note = copyBtn.querySelector('.copied'), addr = copyBtn.firstChild.textContent.trim();
    const shown = msg => {
      note.textContent = msg; copyBtn.classList.add('done');
      setTimeout(() => copyBtn.classList.remove('done'), 1800);
    };
    const select = () => {
      const r = document.createRange(); r.selectNodeContents(copyBtn.firstChild);
      const s = getSelection(); s.removeAllRanges(); s.addRange(r); shown('Selected');
    };
    copyBtn.addEventListener('click', () => {
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(addr).then(() => shown('Copied ✓'), select);
      else select();
    });
  }

  document.querySelectorAll('a[href*=".pdf"]').forEach(a => {
    if (a.origin !== location.origin) return;
    const fresh = () => {
      const u = new URL(a.href);
      u.searchParams.set('v', Date.now().toString(36));
      a.href = u.href;
    };
    a.addEventListener('pointerdown', fresh);
    a.addEventListener('click', fresh);
  });

  const btn = document.getElementById('night');
  if (!btn) return;
  const isDark = () => root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  const label = () => { btn.textContent = isDark() ? 'Day mode' : 'Night mode'; };
  label();
  btn.addEventListener('click', () => {
    const next = isDark() ? 'light' : 'dark';
    const apply = () => {
      root.dataset.theme = next;
      try { localStorage.setItem('theme', next); } catch (e) {}
      label();
    };
    if (!document.startViewTransition || reduce) { apply(); return; }
    const r = btn.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
    const rad = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    document.startViewTransition(apply).ready.then(() => {
      root.animate({ clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${rad}px at ${x}px ${y}px)`] },
        { duration: 700, easing: 'cubic-bezier(.2,.7,.2,1)', pseudoElement: '::view-transition-new(root)' });
    }).catch(() => {});
  });
})();

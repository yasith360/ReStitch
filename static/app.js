document.addEventListener('DOMContentLoaded', async () => {
  document.querySelectorAll('[data-confirm]').forEach((form) => {
    form.addEventListener('submit', (event) => {
      if (!window.confirm(form.getAttribute('data-confirm') || 'Continue with this action?')) event.preventDefault();
    });
  });
  const input = document.querySelector('[data-image-preview-input]');
  const preview = document.querySelector('[data-image-preview]');
  if (input && preview) input.addEventListener('change', () => {
    const file = input.files && input.files[0];
    if (file && file.type.startsWith('image/')) { preview.src = URL.createObjectURL(file); preview.classList.remove('d-none'); }
  });
  const lang = document.documentElement.lang;
  if (lang === 'si' || lang === 'ta') {
    try {
      const map = await fetch(`/static/locales/${lang}.json`).then(r => r.json());
      const phrases = Object.entries(map).filter(([en]) => en.length >= 12 || en.includes(' '));
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      const nodes=[]; while(walker.nextNode()) nodes.push(walker.currentNode);
      nodes.forEach(node => {
        const raw=node.nodeValue, trimmed=raw.trim();
        if (map[trimmed]) node.nodeValue=raw.replace(trimmed,map[trimmed]);
        else { let result=raw; phrases.forEach(([en,si]) => { result=result.split(en).join(si); }); node.nodeValue=result; }
      });
      document.querySelectorAll('[placeholder],[aria-label],[title]').forEach(el => ['placeholder','aria-label','title'].forEach(attr => { const v=el.getAttribute(attr); if(map[v]) el.setAttribute(attr,map[v]); }));
    } catch (e) { console.warn('Language file could not be loaded.', e); }
  }
});

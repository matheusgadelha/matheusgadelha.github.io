(() => {
  const paths = {
    cv: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8m-8 4h6"/>',
    scholar: '<path d="m2 9 10-5 10 5-10 5-10-5Zm4 2v5c2.7 2.7 9.3 2.7 12 0v-5m4-2v7"/>',
    linkedin: '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v6m0-8v.1m4 7.9v-6m0 2a2 2 0 0 1 4 0v4"/>',
    email: '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    bluesky: '<path d="M12 13C9 6 3 2 3 8c0 5 2 7 6 6-5 2-2 8 1 5l2-3 2 3c3 3 6-3 1-5 4 1 6-1 6-6 0-6-6-2-9 5Z"/>',
    pdf: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 15h8"/>',
    project: '<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/>',
  };

  function iconLabel(icon, text) {
    const label = document.createElement('span');
    label.className = 'icon-label';
    label.innerHTML = `<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${paths[icon]}</svg>`;
    label.append(text);
    return label;
  }

  // Reuse the Markdown links instead of keeping a second set of profile URLs.
  const profile = document.querySelector('.profile-links');
  const source = document.querySelector('.bio p:last-child:has(> a[href^="mailto:"]):has(> a[href*="scholar.google"])');
  if (profile && source) {
    const labels = new Map([
      ['cv', 'CV'], ['scholar', 'Scholar'], ['linkedin', 'LinkedIn'],
      ['email', 'Email'], ['bluesky', 'Bluesky'],
    ]);
    const links = [...source.querySelectorAll('a')];
    const byName = new Map(links.map((link) => [link.textContent.trim().toLowerCase(), link]));
    for (const [name, text] of labels) {
      if (!byName.has(name)) continue;
      const copy = byName.get(name).cloneNode(false);
      copy.append(iconLabel(name, text));
      profile.append(copy);
    }
    // Keep any future links that don't have a custom icon or label.
    for (const link of links) {
      if (!labels.has(link.textContent.trim().toLowerCase())) profile.append(link.cloneNode(true));
    }
    profile.hidden = false;
    source.classList.add('has-profile-links');
  }

  for (const link of document.querySelectorAll('.card-links a')) {
    const pdf = link.querySelector('.fa-file-pdf');
    const project = link.querySelector('.fa-globe');
    if (pdf || project) link.append(iconLabel(pdf ? 'pdf' : 'project', pdf ? 'PDF' : 'Project page'));
  }

  const filter = document.querySelector('.theme-filter');
  if (!filter) return;
  const status = filter.querySelector('.theme-filter-status');
  const counts = new Map();
  const papers = [...document.querySelectorAll('#paper-list .paper-card')].map((card) => {
    const tags = [...card.querySelectorAll('.paper-themes li')];
    const themes = new Set(tags.map((tag) => tag.textContent));
    for (const theme of themes) counts.set(theme, (counts.get(theme) || 0) + 1);
    return { card, tags, themes };
  });
  if (!counts.size) return;

  const sorted = [...counts.keys()].sort((a, b) => a.localeCompare(b));
  const tones = new Map(sorted.map((theme, i) => [theme, String(i % 10)]));
  for (const { tags } of papers) {
    for (const tag of tags) tag.dataset.tone = tones.get(tag.textContent);
  }

  const buttons = new Map();
  for (const theme of ['', ...sorted]) {
    const button = document.createElement('button');
    button.type = 'button';
    button.setAttribute('aria-controls', 'paper-list');
    if (theme) button.dataset.tone = tones.get(theme);
    const label = document.createElement('span');
    label.textContent = theme || 'All';
    const count = document.createElement('span');
    count.className = 'theme-count';
    count.textContent = theme ? counts.get(theme) : papers.length;
    button.append(label, ' ', count);
    button.addEventListener('click', () => selectTheme(theme));
    buttons.set(theme, button);
    filter.insertBefore(button, status);
  }

  function selectTheme(theme) {
    for (const [name, button] of buttons) button.setAttribute('aria-pressed', name === theme);
    for (const paper of papers) paper.card.hidden = Boolean(theme) && !paper.themes.has(theme);
    const count = theme ? counts.get(theme) : papers.length;
    status.textContent = `Showing ${count} ${count === 1 ? 'paper' : 'papers'}${theme ? ` in ${theme}` : ''}`;
  }

  selectTheme('');
  filter.hidden = false;
})();

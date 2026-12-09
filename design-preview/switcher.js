(() => {
  const layouts = {
    sidebar: ['Sidebar', 'Closest to Oliver’s: a sticky profile and clean publication rows.'],
    editorial: ['Editorial', 'A serif masthead, warm paper tones, and a journal-style reading column.'],
    gallery: ['Gallery', 'A dark, media-first grid that gives the research teasers more space.'],
    index: ['Index', 'A compact archive with a dedicated column for venues and links.'],
    studio: ['Studio', 'A lilac split masthead and section titles set apart from their content.'],
  };
  const root = document.documentElement;
  const fromURL = () => {
    const name = new URLSearchParams(location.search).get('layout');
    return Object.hasOwn(layouts, name) ? name : 'sidebar';
  };
  root.dataset.layout = fromURL();

  document.addEventListener('DOMContentLoaded', () => {
    const toolbar = document.createElement('div');
    toolbar.className = 'preview-toolbar';
    toolbar.innerHTML = `
      <div class="preview-toolbar-inner">
        <span class="preview-label">Design preview</span>
        <div class="preview-options" role="group" aria-label="Website layout"></div>
        <span class="preview-description" aria-live="polite"></span>
      </div>`;
    document.body.prepend(toolbar);

    const options = toolbar.querySelector('.preview-options');
    const description = toolbar.querySelector('.preview-description');
    const buttons = Object.entries(layouts).map(([key, [label]]) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = label;
      button.addEventListener('click', () => {
        if (root.dataset.layout === key) return;
        const url = new URL(location.href);
        url.searchParams.set('layout', key);
        history.pushState(null, '', url);
        render(key, true);
      });
      options.append(button);
      return [key, button];
    });

    function render(key, keepPlace = false) {
      // Keep the current section or entry in view as columns reflow.
      const toolbarBottom = toolbar.getBoundingClientRect().bottom;
      const sectionAtTop = [...document.querySelectorAll('main .site-section')].find((section) => {
        const top = section.getBoundingClientRect().top;
        return top >= toolbarBottom && top <= toolbarBottom + 48;
      });
      const visible = (element) => {
        const rect = element.getBoundingClientRect();
        return rect.bottom > toolbarBottom && rect.top < window.innerHeight;
      };
      const landmark = keepPlace && window.scrollY > toolbar.offsetHeight && (
        sectionAtTop || [...document.querySelectorAll('main article')].find(visible) ||
        [...document.querySelectorAll('main section')].find(visible)
      );
      const top = landmark && landmark.getBoundingClientRect().top;
      root.dataset.layout = key;
      for (const [name, button] of buttons) button.setAttribute('aria-pressed', name === key);
      description.textContent = layouts[key][1];
      if (landmark) window.scrollBy({ top: landmark.getBoundingClientRect().top - top, behavior: 'instant' });
    }

    const setOffset = () => root.style.setProperty('--preview-height', `${toolbar.offsetHeight}px`);
    setOffset();
    new ResizeObserver(setOffset).observe(toolbar);
    render(root.dataset.layout);
    window.addEventListener('popstate', () => render(fromURL(), true));
  });
})();

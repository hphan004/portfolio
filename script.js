// ============================================================
// ESPN-Style Page Interactivity
// ============================================================

document.addEventListener('DOMContentLoaded', () => {
  initTabs();
  initTickerDuplication();
  initStickyHeader();
  initSearchToggle();
  initScoreHighlight();
});

// ------------------------------------------------------------
// Standings Tabs (East / West)
// ------------------------------------------------------------
const STANDINGS = {
  EAST: [
    { seed: 1, name: 'Boston',       w: 58, l: 18, pct: '.763', gb: '-'   },
    { seed: 2, name: 'Cleveland',    w: 51, l: 25, pct: '.671', gb: '7.0' },
    { seed: 3, name: 'New York',     w: 49, l: 27, pct: '.645', gb: '9.0' },
    { seed: 4, name: 'Milwaukee',    w: 47, l: 29, pct: '.618', gb: '11.0' },
    { seed: 5, name: 'Indiana',      w: 44, l: 32, pct: '.579', gb: '14.0' },
    { seed: 6, name: 'Philadelphia', w: 42, l: 34, pct: '.553', gb: '16.0' },
    { seed: 7, name: 'Miami',        w: 41, l: 35, pct: '.539', gb: '17.0' },
    { seed: 8, name: 'Chicago',      w: 39, l: 37, pct: '.513', gb: '19.0' },
  ],
  WEST: [
    { seed: 1, name: 'Oklahoma City', w: 60, l: 16, pct: '.789', gb: '-'   },
    { seed: 2, name: 'Denver',        w: 53, l: 23, pct: '.697', gb: '7.0' },
    { seed: 3, name: 'Minnesota',     w: 50, l: 26, pct: '.658', gb: '10.0' },
    { seed: 4, name: 'LA Clippers',   w: 47, l: 29, pct: '.618', gb: '13.0' },
    { seed: 5, name: 'Dallas',        w: 45, l: 31, pct: '.592', gb: '15.0' },
    { seed: 6, name: 'Phoenix',       w: 42, l: 34, pct: '.553', gb: '18.0' },
    { seed: 7, name: 'LA Lakers',     w: 40, l: 36, pct: '.526', gb: '20.0' },
    { seed: 8, name: 'Golden State',  w: 38, l: 38, pct: '.500', gb: '22.0' },
  ],
};

function initTabs() {
  const tabs = document.querySelectorAll('.widget-tabs .tab');
  const tbody = document.querySelector('.standings-table tbody');

  if (!tabs.length || !tbody) return;

  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      tabs.forEach(t => t.classList.remove('active'));
      tab.classList.add('active');

      const conference = tab.textContent.trim().toUpperCase();
      renderStandings(tbody, STANDINGS[conference] || []);
    });
  });
}

function renderStandings(tbody, rows) {
  tbody.innerHTML = rows.map((r, i) => `
    <tr class="${i === 0 ? 'clinched' : ''}">
      <td><span class="seed">${r.seed}</span> ${r.name}</td>
      <td>${r.w}</td>
      <td>${r.l}</td>
      <td>${r.pct}</td>
      <td>${r.gb}</td>
    </tr>
  `).join('');
}

// ------------------------------------------------------------
// Ticker: duplicate items so scroll loops seamlessly
// ------------------------------------------------------------
function initTickerDuplication() {
  const items = document.querySelector('.ticker-items');
  if (!items) return;

  // Clone the inner content and append so the animation loops
  const clone = items.cloneNode(true);
  const track = document.querySelector('.ticker-track');
  if (track) {
    const wrapper = document.createElement('div');
    wrapper.style.display = 'flex';
    wrapper.style.width = '200%';
    wrapper.style.animation = 'ticker-scroll 40s linear infinite';

    // Move original children into wrapper
    while (items.firstChild) {
      wrapper.appendChild(items.firstChild);
    }
    // Clone them
    const clonedGames = Array.from(wrapper.children).map(c => c.cloneNode(true));
    clonedGames.forEach(g => wrapper.appendChild(g));

    track.innerHTML = '';
    track.appendChild(wrapper);

    wrapper.addEventListener('mouseenter', () => {
      wrapper.style.animationPlayState = 'paused';
    });
    wrapper.addEventListener('mouseleave', () => {
      wrapper.style.animationPlayState = 'running';
    });
  }
}

// ------------------------------------------------------------
// Sticky header shadow on scroll
// ------------------------------------------------------------
function initStickyHeader() {
  const header = document.querySelector('.header');
  if (!header) return;

  window.addEventListener('scroll', () => {
    if (window.scrollY > 10) {
      header.style.boxShadow = '0 4px 16px rgba(0,0,0,0.6)';
    } else {
      header.style.boxShadow = '0 2px 8px rgba(0,0,0,0.5)';
    }
  }, { passive: true });
}

// ------------------------------------------------------------
// Search input: expand on focus
// ------------------------------------------------------------
function initSearchToggle() {
  const input = document.querySelector('.header-search input');
  if (!input) return;

  input.addEventListener('focus', () => {
    input.style.width = '200px';
  });

  input.addEventListener('blur', () => {
    input.style.width = '';
  });
}

// ------------------------------------------------------------
// Ticker games: highlight on click (mock score popup)
// ------------------------------------------------------------
function initScoreHighlight() {
  document.addEventListener('click', e => {
    const game = e.target.closest('.ticker-game');
    if (game) {
      game.style.background = 'rgba(204,0,0,0.15)';
      setTimeout(() => {
        game.style.background = '';
      }, 400);
    }

    // Story cards open a simple highlight effect
    const story = e.target.closest('.story-card h3, .video-body h4');
    if (story) {
      story.style.color = '#aa0000';
    }
  });
}

// ------------------------------------------------------------
// Live score clock simulation (updates LIVE game times)
// ------------------------------------------------------------
(function liveClock() {
  const liveStatuses = document.querySelectorAll('.status.live');
  if (!liveStatuses.length) return;

  setInterval(() => {
    liveStatuses.forEach(el => {
      const text = el.textContent;
      // Soccer: increment minute
      const soccerMatch = text.match(/LIVE · (\d+)'/);
      if (soccerMatch) {
        const min = Math.min(parseInt(soccerMatch[1]) + 1, 90);
        el.textContent = `LIVE · ${min}'`;
      }
    });
  }, 60000); // Update every minute
})();

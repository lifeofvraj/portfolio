(function () {
  var themeBtn = document.getElementById('theme');
  if (themeBtn) {
    themeBtn.onclick = function () {
      var e = document.documentElement;
      var d = e.dataset.theme ? e.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme:dark)').matches;
      e.dataset.theme = d ? 'light' : 'dark';
      this.setAttribute('aria-label', 'Switch to ' + (d ? 'night' : 'day') + ' mode');
    };
  }

  var grid = document.getElementById('resource-grid');
  if (!grid) return;

  var pills = document.querySelectorAll('[data-filter]');
  var search = document.getElementById('resource-search');
  var empty = document.getElementById('resource-empty');
  var cards = Array.prototype.slice.call(grid.querySelectorAll('[data-categories]'));
  var current = 'all';

  function apply() {
    var q = (search && search.value ? search.value : '').trim().toLowerCase();
    var shown = 0;
    cards.forEach(function (card) {
      var cats = (card.getAttribute('data-categories') || '').split(/\s+/);
      var hay = (card.getAttribute('data-search') || card.textContent || '').toLowerCase();
      var catOk = current === 'all' || cats.indexOf(current) !== -1;
      var qOk = !q || hay.indexOf(q) !== -1;
      var on = catOk && qOk;
      card.hidden = !on;
      if (on) shown += 1;
    });
    if (empty) empty.hidden = shown !== 0;
  }

  pills.forEach(function (btn) {
    btn.addEventListener('click', function () {
      current = btn.getAttribute('data-filter') || 'all';
      pills.forEach(function (other) {
        other.setAttribute('aria-pressed', other === btn ? 'true' : 'false');
      });
      apply();
    });
  });

  if (search) search.addEventListener('input', apply);
  apply();
})();

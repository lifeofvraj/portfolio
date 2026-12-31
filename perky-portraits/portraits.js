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

  var buttons = Array.prototype.slice.call(document.querySelectorAll('.shot button'));
  var box = document.getElementById('lb');
  if (!box || !buttons.length) return;
  var img = box.querySelector('img');
  var cap = box.querySelector('p');
  var i = 0;

  function show(n) {
    i = (n + buttons.length) % buttons.length;
    var pic = buttons[i].querySelector('img');
    img.src = pic.getAttribute('data-full') || pic.currentSrc || pic.src;
    img.alt = pic.alt;
    var caption = buttons[i].parentNode.querySelector('figcaption');
    cap.textContent = caption ? caption.textContent : pic.alt;
    box.hidden = false;
    document.body.style.overflow = 'hidden';
    box.querySelector('.x').focus();
  }
  function hide() {
    box.hidden = true;
    document.body.style.overflow = '';
    buttons[i].focus();
  }

  buttons.forEach(function (btn, n) {
    btn.addEventListener('click', function () { show(n); });
  });
  box.querySelector('.x').onclick = hide;
  box.querySelector('.prev').onclick = function () { show(i - 1); };
  box.querySelector('.next').onclick = function () { show(i + 1); };
  box.addEventListener('click', function (e) { if (e.target === box) hide(); });
  document.addEventListener('keydown', function (e) {
    if (box.hidden) return;
    if (e.key === 'Escape') hide();
    if (e.key === 'ArrowLeft') show(i - 1);
    if (e.key === 'ArrowRight') show(i + 1);
  });
})();

// Copy buttons: <button class="copy" data-copy="ID">. When the clipboard is
// unavailable (file://, plain http, permission denied) the command is
// selected instead, so it can still be copied by hand.
document.querySelectorAll('.copy').forEach(function (b) {
  var orig = b.textContent; // read once: a second click must not save 'Copied' as the label
  b.addEventListener('click', function () {
    var el = document.getElementById(b.dataset.copy);
    function select() {
      var r = document.createRange(); r.selectNodeContents(el);
      var s = window.getSelection(); s.removeAllRanges(); s.addRange(r);
      b.textContent = 'Selected';
      setTimeout(function () { b.textContent = orig; }, 1400);
    }
    if (!navigator.clipboard || !window.isSecureContext) { select(); return; }
    navigator.clipboard.writeText(el.textContent).then(function () {
      b.textContent = 'Copied';
      setTimeout(function () { b.textContent = orig; }, 1400);
    }, select);
  });
});

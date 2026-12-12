// Copia a prancha e as curvas de nível da página para a imagem de compartilhamento.
fetch('../index.html').then(function (r) { return r.text(); }).then(function (t) {
  var d = new DOMParser().parseFromString(t, 'text/html');
  document.getElementById('arte').appendChild(document.importNode(d.querySelector('.prancha'), true));
  document.getElementById('topo').innerHTML = d.querySelector('.topografia').innerHTML;
  document.documentElement.classList.add('parado');
  document.fonts.ready.then(function () { document.body.setAttribute('data-pronto', ''); });
});

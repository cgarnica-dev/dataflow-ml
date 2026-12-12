const $ = s => document.querySelector(s);
const form = $('#form');
let info;

async function init() {
  info = await (await fetch('/api/info')).json();
  $('#modelo').textContent = info.modelo;
  $('#origen').textContent = info.origen;
  const prov = $('#provincia');
  Object.keys(info.ubicaciones).forEach(p => prov.add(new Option(p, p)));
  prov.addEventListener('change', cargarCantones);
  cargarCantones();
}
function cargarCantones() {
  const c = $('#canton'); c.innerHTML = '';
  (info.ubicaciones[$('#provincia').value] || []).forEach(x => c.add(new Option(x, x)));
}
$('#ejemplo').addEventListener('click', () => {
  const e = info.ejemplo;
  for (const [k, v] of Object.entries(e)) {
    if (form.elements[k] && !['mes_sin', 'mes_cos', 'dia_semana'].includes(k)) form.elements[k].value = v;
  }
  $('#provincia').value = e.provincia; cargarCantones(); $('#canton').value = e.canton;
  form.elements.fecha.value = new Date().toISOString().slice(0, 10);
});
form.addEventListener('submit', async ev => {
  ev.preventDefault();
  const d = {};
  new FormData(form).forEach((v, k) => d[k] = ['fecha', 'provincia', 'canton'].includes(k) ? v : Number(v));
  const r = await fetch('/api/predict', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(d)});
  const j = await r.json();
  if (!r.ok) { alert('Error: ' + JSON.stringify(j.detail)); return; }
  $('#resultado').hidden = false;
  const b = $('#badge'); b.textContent = j.etiqueta; b.className = j.prediccion ? 'alto' : 'bajo';
  $('#prob').textContent = (j.probabilidad * 100).toFixed(1) + ' %';
  $('#entradas').textContent = JSON.stringify(j.entradas_modelo, null, 2);
  $('#resultado').scrollIntoView({behavior: 'smooth'});
});
init();

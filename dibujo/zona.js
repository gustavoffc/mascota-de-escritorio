// Zona de juego: los cinco caminan, se agarran, vuelan y rebotan dentro de la página.
// Son las mismas reglas que usa la mascota en el escritorio (programa/cuerpo.py).
const zona = document.querySelector("#zona"), dibujo = zona.getContext("2d");
const GRAVEDAD = 2100, REBOTE = .58, TOPE = 2400, MEDIO = 48, ALTO = 138, BARRA = 26;
const UNIDAD = .5, PIES = {x: 148 + 90, y: 274 + 110}, ANCHO_VISTA = 476; // el lugar de los pies en la hoja
const MODOS = {aire: "vuela", agarrada: "agarrada", camina: "camina", quieta: "quieta", cae: "cae"};
// Cada uno a su paso: píxeles por segundo y velocidad de las piernas
const QUIENES = {komugi: [62, 1], nemu: [24, .6], raika: [88, 1.25], mikan: [34, .8], fuyu: [44, 1]};
let ancho = 0, alto = 430, pisos = [], ventanas = [];

function medir() {
  const escala = devicePixelRatio || 1;
  ancho = zona.clientWidth;
  zona.width = ancho * escala; zona.height = alto * escala;
  ventanas = [[ancho * .07, 262, ancho * .27], [ancho * .56, 186, ancho * .34]];
  pisos = [...ventanas.map(([x, y, w]) => ({y, a: x, b: x + w})), {y: alto - BARRA, a: 0, b: ancho}];
}

class Mascota {
  constructor(quien, x) {
    this.quien = quien;
    [this.velocidad, this.ritmo] = QUIENES[quien];
    this.d = INDICE[`mover-${quien}`];
    this.hoja = Object.assign(new Image(), {src: `animaciones/mover-${quien}.png`});
    Object.assign(this, {x, y: 150, vx: 0, vy: 0, giro: 0, vgiro: 0, mira: Math.random() < .5 ? 1 : -1, falta: 0, golpe: 0, aplaste: 0, t: 0});
    this.pasar("aire");
  }
  pasar(modo) {
    if (this.modo !== modo) this.t = 0;
    this.modo = modo;
  }
  soltar(vx, vy) {
    this.vx = Math.max(-TOPE, Math.min(TOPE, vx));
    this.vy = Math.max(-TOPE, Math.min(TOPE, vy));
    this.vgiro = this.vx * .35;
    this.golpe = 0;
    this.pasar("aire");
  }
  saltar(altura) {
    this.soltar(0, -Math.sqrt(2 * GRAVEDAD * altura));
  }
  avanzar(dt) {
    this.t += dt * (this.modo === "camina" ? this.ritmo : 1);
    this.aplaste *= Math.exp(-9 * dt);
    if (this.modo === "agarrada") this.giro += (Math.max(-28, Math.min(28, this.vx * -.03)) - this.giro) * Math.min(1, dt * 10);
    else if (this.modo === "aire") this.volar(dt);
    else this.pasear(dt);
  }
  pasear(dt) {
    const piso = pisos.find(p => Math.abs(p.y - this.y) < 3 && this.x > p.a && this.x < p.b);
    if (!piso) return this.soltar(this.mira * 40, 0);
    this.falta -= dt;
    if (this.falta <= 0) {
      this.falta = 1.6 + Math.random() * 3.2;
      if (this.modo !== "quieta") return this.pasar("quieta");
      const suerte = Math.random(), arriba = pisos.filter(p => this.x > p.a + 30 && this.x < p.b - 30 && p.y < this.y - 10).sort((a, b) => b.y - a.y)[0];
      if (suerte < .35) this.mira = -this.mira;
      else if (suerte < .6 && arriba) return this.saltar(this.y - arriba.y + 26);
      this.pasar("camina");
    }
    if (this.modo !== "camina") return;
    const x = this.x + this.mira * this.velocidad * dt, margen = piso.a === 0 ? MEDIO : 26;
    if (x > piso.a + margen && x < piso.b - margen) this.x = x;
    else if ((x - (piso.a + piso.b) / 2) * this.mira > 0) {
      if (piso.a > 0 && Math.random() < .25) { this.soltar(this.mira * 170, -260); this.vgiro = 0; }
      else this.mira = -this.mira;
    } else this.x = x;
  }
  volar(dt) {
    const antes = this.y;
    this.vy += GRAVEDAD * dt;
    this.x += this.vx * dt;
    this.y += this.vy * dt;
    this.giro = ((this.giro + this.vgiro * dt + 180) % 360 + 360) % 360 - 180;
    if (this.x < MEDIO || this.x > ancho - MEDIO) {
      this.vx = Math.abs(this.vx) * REBOTE * (this.x < MEDIO ? 1 : -1);
      this.vgiro *= -.7;
      this.x = Math.max(MEDIO, Math.min(ancho - MEDIO, this.x));
      this.mira = this.vx < 0 ? -1 : 1;
    }
    if (this.y < ALTO && this.vy < 0 && antes >= ALTO) { this.y = ALTO; this.vy = -this.vy * REBOTE; }
    if (this.vy <= 0) return;
    const fondo = alto - BARRA, toca = pisos.filter(p => antes <= p.y + 1 && this.y >= p.y && this.x > p.a && this.x < p.b).sort((a, b) => a.y - b.y)[0];
    if (!toca && this.y < fondo) return;
    this.y = toca ? toca.y : fondo;
    this.golpe = Math.max(this.golpe, this.vy);
    const torcida = Math.abs(this.giro) > 14;
    if (this.vy > 330 || torcida) { // si quedó torcida, da un saltito más para enderezarse
      this.aplaste = Math.min(.42, this.vy / 2600);
      this.vy = -Math.max(this.vy * REBOTE, torcida ? 300 : 0);
      this.vx *= .78;
      // Si es el último rebote, se endereza justo antes de tocar el piso
      this.vgiro = -this.vy > 330 ? this.vgiro * .5 : -this.giro / (2 * -this.vy / GRAVEDAD);
    } else {
      this.vx = this.vy = this.vgiro = this.giro = 0;
      this.pasar(this.golpe > 620 ? "cae" : "quieta");
      this.falta = this.modo === "cae" ? 2 : .8;
    }
  }
  pintar() {
    if (!this.hoja.complete || !this.hoja.naturalWidth) return;
    const d = this.d, [desde, hasta] = d.tramos[MODOS[this.modo]], n = Math.floor(this.t * d.cps);
    const cuadro = this.modo === "cae" ? Math.min(desde + n, hasta - 1) : desde + n % (hasta - desde), k = UNIDAD * ANCHO_VISTA / d.ancho;
    dibujo.save();
    dibujo.translate(this.x, this.y);
    dibujo.scale(1 + this.aplaste * .5, 1 - this.aplaste);
    dibujo.translate(0, -ALTO / 2); dibujo.rotate(this.giro * Math.PI / 180); dibujo.translate(0, ALTO / 2);
    dibujo.scale(this.mira, 1);
    dibujo.drawImage(this.hoja, cuadro % d.columnas * d.ancho, Math.floor(cuadro / d.columnas) * d.alto, d.ancho, d.alto, -PIES.x * UNIDAD, -PIES.y * UNIDAD, d.ancho * k, d.alto * k);
    dibujo.restore();
  }
  toca(x, y) {
    return Math.hypot((x - this.x) / 54, (y - this.y + ALTO / 2) / 72) < 1;
  }
}

function fondo() {
  dibujo.setTransform(zona.width / ancho, 0, 0, zona.height / alto, 0, 0);
  dibujo.clearRect(0, 0, ancho, alto);
  for (const [x, y, w] of ventanas) {
    dibujo.fillStyle = "#eef3fa"; dibujo.beginPath(); dibujo.roundRect(x, y, w, alto - y - BARRA - 34, 7); dibujo.fill();
    dibujo.fillStyle = "#c9d7e8"; dibujo.beginPath(); dibujo.roundRect(x, y, w, 24, [7, 7, 0, 0]); dibujo.fill();
    dibujo.fillStyle = "#8fa5bf";
    for (const j of [16, 32, 48]) dibujo.fillRect(x + w - j, y + 8, 8, 8);
  }
  dibujo.fillStyle = "#16263a"; dibujo.fillRect(0, alto - BARRA, ancho, BARRA);
}

medir();
addEventListener("resize", medir);
const mascotas = Object.keys(QUIENES).map((quien, j) => new Mascota(quien, ancho * (.1 + j * .2)));
let agarre = null, visible = true, antes = performance.now();
const donde = ev => { const r = zona.getBoundingClientRect(); return [ev.clientX - r.left, ev.clientY - r.top]; };

zona.onpointerdown = ev => {
  const [x, y] = donde(ev), m = mascotas.findLast(m => m.toca(x, y));
  if (!m) return;
  mascotas.push(...mascotas.splice(mascotas.indexOf(m), 1)); // al frente
  agarre = {m, dx: x - m.x, dy: y - m.y, inicio: [x, y], movida: false, rastro: [[performance.now(), x, y]]};
  zona.setPointerCapture(ev.pointerId);
};
zona.onpointermove = ev => {
  const [x, y] = donde(ev);
  if (!agarre) { zona.style.cursor = mascotas.some(m => m.toca(x, y)) ? "grab" : ""; return; }
  const {m, rastro, inicio} = agarre, ahora = performance.now();
  zona.style.cursor = "grabbing";
  if (!agarre.movida && Math.hypot(x - inicio[0], y - inicio[1]) <= 6) return;
  agarre.movida = true;
  m.pasar("agarrada");
  rastro.push([ahora, x, y]);
  while (rastro.length > 2 && ahora - rastro[0][0] > 90) rastro.shift();
  m.x = Math.max(MEDIO, Math.min(ancho - MEDIO, x - agarre.dx));
  m.y = Math.min(alto - BARRA, y - agarre.dy);
};
const velocidad = () => {
  const {rastro} = agarre, [t0, x0, y0] = rastro[0], [t1, x1, y1] = rastro.at(-1);
  if (performance.now() - t1 > 90) return [0, 0]; // la mano se frenó antes de soltar
  const s = Math.max(.016, (t1 - t0) / 1000);
  return [(x1 - x0) / s, (y1 - y0) / s];
};
zona.onlostpointercapture = () => {
  if (!agarre) return;
  if (agarre.movida) agarre.m.soltar(...velocidad());
  else if (agarre.m.modo !== "aire") agarre.m.saltar(46);
  agarre = null;
};

new IntersectionObserver(([c]) => { visible = c.isIntersecting; }).observe(zona);
requestAnimationFrame(function cuadro(ahora) {
  let resta = Math.min(.1, Math.max(0, (ahora - antes) / 1000));
  antes = ahora;
  if (visible) {
    if (agarre?.movida) agarre.m.vx = velocidad()[0];
    for (; resta > 0; resta -= .016) for (const m of mascotas) m.avanzar(Math.min(.016, resta));
    fondo();
    for (const m of mascotas) m.pintar();
  }
  requestAnimationFrame(cuadro);
});


(function (global) {
"use strict";

var GLYPHS = "0101010123456789ABCDEF<>/{}#$=";

function mulberry32(seed) {
return function () {
seed |= 0;
seed = (seed + 1831565813) | 0;
var t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
}

function treePoints(rand, x, groundY, height, dens) {
var pts = [];
var trunkW = Math.max(1, height * 0.011);
var lean = (rand() - 0.5) * height * 0.03;
var layers = Math.round((24 + rand() * 12) * Math.min(1.6, height / 300 + 0.6));
var base = height * (0.04 + 0.1 * rand());

for (var i = 0; i < layers; i++) {
var t = base / height + (1 - base / height) * Math.pow(i / layers, 0.92) + (rand() - 0.5) * 0.012;
if (t > 1 || (rand() < 0.09 && t < 0.8)) continue;
var y = groundY - height * t;
var cx = x + lean * t;
var rad = height * 0.2 * Math.pow(1 - t, 0.95) * (0.75 + 0.5 * rand()) + height * 0.012;
var arms = 4 + Math.floor(rand() * 4);
var rot = rand() * Math.PI * 2;
for (var a = 0; a < arms; a++) {
var ang = rot + (a / arms) * Math.PI * 2 + (rand() - 0.5) * 0.6;
var reach = rad * (0.6 + 0.55 * rand());
var cos = Math.cos(ang);
var sin = Math.sin(ang);
var lift = 0.22 + 0.18 * rand() + (1 - t) * 0.12;
var sag = 0.06 + 0.08 * rand();
var steps = Math.max(5, Math.round(reach * dens * 0.22));
for (var s = 0; s < steps; s++) {
var u = (s + rand()) / steps;
var px = cx + cos * reach * u;
var py = y + reach * (lift * u * u - sag * u * u * u * u);
var bright = 0.5 + 0.35 * sin * u + 0.25 * t;
var jitterN = 1 + Math.round(dens * 0.9 * (1 - u * 0.35));
for (var j = 0; j < jitterN; j++) {
var jit = (2 + reach * 0.06) * (1 - u * 0.3);
pts.push([
px + (rand() - 0.5) * jit * 1.6,
py + (rand() - 0.35) * jit,
bright * (0.75 + 0.5 * rand()),
]);
}
}
}
}
for (var z = 0; z < height * 0.97; z += 1 / dens) {
pts.push([x + lean * (z / height) + (rand() - 0.5) * trunkW, groundY - z, -1]);
}
return pts;
}

function mountForest(canvas, observeEl, opts) {
opts = opts || {};
var reduced =
opts.reducedMotion === true ||
(typeof matchMedia === "function" &&
matchMedia("(prefers-reduced-motion: reduce)").matches);
var ctx = canvas.getContext("2d");
if (!ctx) return;

var w = 0;
var h = 0;
var cells = [];
var visible = false;
var startAt = null;
var baked = null;

function cssVar(name, fallback) {
var v = getComputedStyle(canvas).getPropertyValue(name).trim();
if (v) return v;
return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || fallback;
}

function colorFor(cell, alphaScale) {
var a = Math.min(1, alphaScale);
if (cell.hot) {
var hot = cssVar("--forest-hot", "26,237,118");
return "rgba(" + hot + "," + Math.min(0.5, a * 0.55) + ")";
}
var cool = cssVar("--forest-cool", "170,190,182");
return "rgba(" + cool + "," + a * 0.42 + ")";
}

function rebuild() {
w = canvas.clientWidth;
h = canvas.clientHeight;
if (w < 2 || h < 2) return;
var dpr = Math.min(window.devicePixelRatio || 1, 2);
canvas.width = Math.floor(w * dpr);
canvas.height = Math.floor(h * dpr);
ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
baked = null;

var rand = mulberry32(5);
var gx = 5;
var gy = 7;
var grid = {};
var samples = [];
var bands = [
{ n: 20, y: 1, h: [0.4, 0.62], p: 0.18, b: 0.32 },
{ n: 13, y: 1.02, h: [0.55, 0.82], p: 0.26, b: 0.55 },
{ n: 7, y: 1.05, h: [0.7, 1], p: 0.34, b: 0.85 },
];

bands.forEach(function (band, bi) {
for (var i = 0; i < band.n; i++) {
var x = ((i + rand()) / band.n) * w * 1.1 - w * 0.05;
var th = h * (band.h[0] + (band.h[1] - band.h[0]) * rand());
var pts = treePoints(rand, x, h * band.y, th, 0.5 + bi * 0.15);
pts.forEach(function (pt) {
if (rand() >= band.p) return;
var bright = pt[2] < 0 ? 0.6 : pt[2];
samples.push({
x: pt[0],
y: pt[1],
b: band.b * (0.45 + 0.55 * Math.min(1, bright)),
hot: rand() < 0.05,
});
});
}
});

samples.forEach(function (s) {
var key = Math.round(s.x / gx) + "," + Math.round(s.y / gy);
var prev = grid[key];
if (!prev || prev.b < s.b) {
s.x = Math.round(s.x / gx) * gx;
s.y = Math.round(s.y / gy) * gy;
s.ch = GLYPHS[(rand() * GLYPHS.length) | 0];
s.d = 0.1 + rand() * 1.1 + (1 - s.y / h) * 0.4;
s.sy = -rand() * h * 0.5 - 20;
grid[key] = s;
}
});

cells = Object.keys(grid).map(function (k) {
return grid[k];
});
cells.fs = gy + 0.5;
}

function paint(now) {
ctx.clearRect(0, 0, w, h);
if (startAt === null) return;
var elapsed = (now - startAt) / 1000;
ctx.font = "500 " + cells.fs + 'px "Geist Mono", ui-monospace, monospace';
ctx.textAlign = "center";
ctx.textBaseline = "middle";

if (elapsed > 2.9 || reduced) {
if (!baked) {
baked = document.createElement("canvas");
baked.width = canvas.width;
baked.height = canvas.height;
var bctx = baked.getContext("2d");
bctx.setTransform(canvas.width / w, 0, 0, canvas.height / h, 0, 0);
bctx.font = ctx.font;
bctx.textAlign = "center";
bctx.textBaseline = "middle";
cells.forEach(function (c) {
bctx.fillStyle = colorFor(c, c.b);
bctx.fillText(c.ch, c.x, c.y);
});
baked.ctx = bctx;
}
if (!reduced) {
for (var i = 0; i < cells.length * 0.003; i++) {
var c = cells[(Math.random() * cells.length) | 0];
c.ch = GLYPHS[(Math.random() * GLYPHS.length) | 0];
baked.ctx.clearRect(c.x - 3, c.y - cells.fs / 2, 6, cells.fs);
baked.ctx.fillStyle = colorFor(c, Math.min(1, c.b * 1.4));
baked.ctx.fillText(c.ch, c.x, c.y);
}
}
ctx.drawImage(baked, 0, 0, w, h);
return;
}

cells.forEach(function (c) {
var a = Math.min(1, Math.max(0, (elapsed - c.d) / 1.1));
if (a <= 0) return;
var ease = 1 - Math.pow(1 - a, 3);
var y = c.sy + (c.y - c.sy) * ease;
if (a < 1) {
var trail = 1 + 18 * (1 - a);
ctx.fillStyle = c.hot
? "rgba(" + cssVar("--forest-hot", "26,237,118") + "," + (0.2 + 0.25 * a) + ")"
: "rgba(" +
cssVar("--forest-cool", "170,190,182") +
"," +
(0.12 + 0.2 * a) +
")";
ctx.fillRect(c.x, y - trail, 1, trail);
} else {
ctx.fillStyle = colorFor(c, c.b);
ctx.fillText(c.ch, c.x, c.y);
}
});
}

function loop(ts) {
if (visible) paint(ts);
requestAnimationFrame(loop);
}

rebuild();
requestAnimationFrame(loop);
if (document.fonts && document.fonts.ready) {
document.fonts.ready.then(rebuild);
}
window.addEventListener("resize", rebuild);

if (typeof IntersectionObserver === "function" && observeEl) {
new IntersectionObserver(
function (entries) {
visible = entries[0].isIntersecting;
if (visible && startAt === null) startAt = performance.now();
},
{ threshold: 0.25 }
).observe(observeEl);
} else {
visible = true;
startAt = performance.now();
}
}

global.EndorForestCanvas = { mountForest: mountForest };
})(typeof window !== "undefined" ? window : globalThis);

(function(){
var layer=document.createElement('div');
layer.className='forest-layer';
var c=document.createElement('canvas');
c.className='forest-cv';
c.setAttribute('aria-hidden','true');
layer.appendChild(c);
document.body.prepend(layer);
if(window.EndorForestCanvas) EndorForestCanvas.mountForest(c, document.body);
})();

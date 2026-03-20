const canvas = document.getElementById('starfield');
const ctx = canvas.getContext('2d');

let W, H, stars = [], nebulas = [];

function resize() {
  W = canvas.width = window.innerWidth;
  H = canvas.height = window.innerHeight;
}

function initStars() {
  stars = Array.from({ length: 220 }, () => ({
    x: Math.random() * W,
    y: Math.random() * H,
    r: Math.random() * 1.4 + 0.2,
    alpha: Math.random() * 0.8 + 0.1,
    speed: Math.random() * 0.015 + 0.003,
    twinkle: Math.random() * Math.PI * 2,
    twinkleSpeed: Math.random() * 0.02 + 0.005,
    color: ['#7ee8fa','#a78bfa','#f9a8d4','#ffffff'][Math.floor(Math.random()*4)]
  }));
  nebulas = Array.from({ length: 5 }, () => ({
    x: Math.random() * W,
    y: Math.random() * H,
    r: Math.random() * 200 + 100,
    color: ['rgba(126,232,250,0.025)','rgba(167,139,250,0.03)','rgba(249,168,212,0.02)'][Math.floor(Math.random()*3)],
    dx: (Math.random() - 0.5) * 0.08,
    dy: (Math.random() - 0.5) * 0.08,
  }));
}

function draw() {
  ctx.clearRect(0, 0, W, H);

  nebulas.forEach(n => {
    const grd = ctx.createRadialGradient(n.x, n.y, 0, n.x, n.y, n.r);
    grd.addColorStop(0, n.color);
    grd.addColorStop(1, 'transparent');
    ctx.beginPath();
    ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2);
    ctx.fillStyle = grd;
    ctx.fill();
    n.x += n.dx; n.y += n.dy;
    if (n.x < -n.r) n.x = W + n.r;
    if (n.x > W + n.r) n.x = -n.r;
    if (n.y < -n.r) n.y = H + n.r;
    if (n.y > H + n.r) n.y = -n.r;
  });

  stars.forEach(s => {
    s.twinkle += s.twinkleSpeed;
    const alpha = s.alpha * (0.6 + 0.4 * Math.sin(s.twinkle));
    ctx.beginPath();
    ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
    ctx.globalAlpha = alpha;
    ctx.fillStyle = s.color;
    ctx.fill();
    ctx.globalAlpha = 1;
    s.y -= s.speed;
    if (s.y < -4) { s.y = H + 4; s.x = Math.random() * W; }
  });

  requestAnimationFrame(draw);
}

window.addEventListener('resize', () => { resize(); initStars(); });
resize();
initStars();
draw();
```

---

## `requirements.txt`
```
flask>=3.0.0
// Geometry comes from film/clouds.py. One vertex = 3 signed shorts + RGBA bytes.
// Reducing the draw count subsamples the same distribution on smaller screens.
const sources = new Map();
function cloud(name) {
  if (!sources.has(name)) {
    const task = fetch(`assets/models/${name}.bin`)
      .then(async (r) => {
        if (!r.ok) throw new Error('Missing point cloud');
        const bytes = await r.arrayBuffer();
        if (!bytes.byteLength || bytes.byteLength % 10) throw new Error('Invalid point cloud');
        return new Uint8Array(bytes);
      })
      .catch((e) => {
        sources.delete(name);
        throw e;
      });
    sources.set(name, task);
  }
  return sources.get(name);
}

const vertex = `
precision highp float;
attribute vec3 position;
attribute vec4 color;
uniform vec2 centre,scale;
uniform float yaw,pitch,tilt,size,clock,amount;
varying vec4 tone;
mat2 rotate(float a){ return mat2(cos(a),sin(a),-sin(a),cos(a)); }
void main(){
  vec3 p = position;
  float sparkle=fract(sin(dot(p.xy,vec2(39.425,19.81)))*1953.175);
  float pulse=.5+.5*cos(clock*.82+sparkle*28.+p.x*4.);
  float loose=smoothstep(.71,1.,sparkle);
  p+=amount*loose*loose*vec3(cos(15.*sparkle+clock*.24),sin(sparkle*23.+clock*.17),.31)*(.08+.36*pulse);
  p.xz=rotate(yaw)*p.xz;
  p.yz=rotate(pitch)*p.yz;
  p.xy=rotate(tilt)*p.xy;
  float perspective=1./(1.-.16*p.z);
  gl_Position=vec4(centre+p.xy*scale*perspective,-p.z*.39,1.);
  float exposed=.77+.36*p.z+.23*pulse;
  float glint=smoothstep(.95,1.,sparkle)*pulse;
  gl_PointSize=max(1.,size*perspective*(.72+.56*sparkle+1.32*glint));
  vec3 rgb=color.rgb*(.46+.62*color.a)*exposed;
  rgb=mix(rgb,vec3(.43,.73,.98),amount*.22*(1.-abs(color.r-color.b)));
  tone=vec4(rgb*(1.+glint*.68),mix(.92,.62,amount));
}`;
const fragment = `
precision mediump float;
varying vec4 tone;
void main(){
  float l=distance(gl_PointCoord,vec2(.5));
  if(l>.5)discard;
  gl_FragColor=vec4(tone.rgb,tone.a*(1.-smoothstep(.23,.51,l)));
}`;

function engine(canvas) {
  const gl = canvas.getContext('webgl', { alpha: true, antialias: false, powerPreference: 'low-power' });
  if (!gl) throw new Error('WebGL unavailable');
  const program = gl.createProgram();
  for (const [type, src] of [
    [gl.VERTEX_SHADER, vertex],
    [gl.FRAGMENT_SHADER, fragment],
  ]) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, src);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
    gl.attachShader(program, shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error('WebGL link failed');
  gl.useProgram(program);
  const pos = gl.getAttribLocation(program, 'position'),
    col = gl.getAttribLocation(program, 'color');
  gl.enableVertexAttribArray(pos);
  gl.enableVertexAttribArray(col);
  const u = Object.fromEntries(
    'centre scale yaw pitch tilt size clock amount'
      .split(' ')
      .map((k) => [k, gl.getUniformLocation(program, k)]),
  );
  gl.clearColor(0, 0, 0, 0);
  gl.enable(gl.BLEND);
  const buffers = new Map();
  let w = 1,
    h = 1,
    dpr = 1;
  function resize() {
    w = canvas.clientWidth;
    h = canvas.clientHeight;
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    gl.viewport(0, 0, canvas.width, canvas.height);
  }
  function load(name, vertices) {
    if (buffers.has(name)) return;
    const buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, vertices, gl.STATIC_DRAW);
    buffers.set(name, { buf, count: vertices.byteLength / 10 });
  }
  function draw(name, x, y, r, yaw, pitch, tilt, size, clock = 0, scatter = 0, fraction = 1) {
    if (!buffers.has(name) || !w || !h) return;
    const { buf, count } = buffers.get(name);
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.vertexAttribPointer(pos, 3, gl.SHORT, true, 10, 0);
    gl.vertexAttribPointer(col, 4, gl.UNSIGNED_BYTE, true, 10, 6);
    gl.uniform2f(u.centre, x * 2 - 1, 1 - y * 2);
    gl.uniform2f(u.scale, (r * 2) / w, (r * 2) / h);
    gl.uniform1f(u.yaw, yaw);
    gl.uniform1f(u.pitch, pitch);
    gl.uniform1f(u.tilt, tilt);
    gl.uniform1f(u.size, dpr * size);
    gl.uniform1f(u.clock, clock);
    gl.uniform1f(u.amount, scatter);
    gl.drawArrays(gl.POINTS, 0, Math.floor(count * fraction));
  }
  function clear(background) {
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    if (background) gl.disable(gl.DEPTH_TEST);
    else gl.enable(gl.DEPTH_TEST);
    gl.blendFuncSeparate(
      gl.SRC_ALPHA,
      background ? gl.ONE : gl.ONE_MINUS_SRC_ALPHA,
      gl.ONE,
      gl.ONE_MINUS_SRC_ALPHA,
    );
  }
  return { resize, draw, clear, load };
}

function stars() {
  let seed = 175;
  const random = () => {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
    return seed / 4294967296;
  };
  const data = new ArrayBuffer(9800 * 10),
    view = new DataView(data);
  for (let i = 0; i < 9800; i++) {
    const a = random() * 2 * Math.PI,
      r = 0.35 + 0.45 * random();
    let x = Math.cos(a) * r,
      y = Math.sin(a) * r * 0.49 + 0.26 * x + 0.24 * (random() - 0.5);
    if (i % 3 === 0) {
      x = random() * 2 - 1;
      y = random() * 2 - 1;
    }
    const z = 0.65 * (random() - 0.5);
    const base = i * 10;
    [x, y, z].forEach((n, j) => view.setInt16(base + j * 2, Math.round(n * 32767), true));
    const c = random() > 0.65 ? [218, 97, 35] : [79, 141, 197];
    c.forEach((n, j) => view.setUint8(base + 6 + j, n));
    view.setUint8(base + 9, random() * 232);
  }
  return new Uint8Array(data);
}

const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
export async function hero(canvas) {
  const ctx = engine(canvas);
  ctx.load('stars', stars());
  let running = true,
    last = 0,
    mouse = 0,
    sway = 0,
    frame = 0;
  function paint(ms) {
    frame = 0;
    if (document.hidden || !running) return;
    if (ms - last > 40 || !last || reduced.matches) {
      last = ms;
      const t = reduced.matches ? 0 : ms / 1000;
      const w = canvas.clientWidth,
        h = canvas.clientHeight,
        mobile = w <= 730;
      const base = Math.min(w, h * 1.69);
      sway += (mouse - sway) * 0.06;
      ctx.clear(true);
      ctx.draw(
        'stars',
        0.5,
        0.5,
        Math.max(w, h) * 0.74,
        0.13 * Math.sin(0.14 * t),
        0.15,
        Math.sin(0.065 * t) * 0.23,
        1.42,
        t,
        0.88,
        mobile ? 0.46 : 1,
      );
      if (mobile) {
        ctx.draw(
          'cook',
          0.19,
          0.2,
          base * 0.215,
          -0.34 + 0.29 * Math.sin(0.24 * t),
          0.1,
          -0.16,
          1.2,
          t,
          0.86,
          0.18,
        );
        ctx.draw('burger', 0.81, 0.81, base * 0.2, 0.35 * t, 0.22, 0.15, 1.19, t, 1, 0.16);
      } else {
        ctx.draw(
          'cook',
          0.135,
          0.447 + Math.sin(0.47 * t) * 0.018,
          base * 0.148,
          -0.34 + 0.19 * Math.sin(0.29 * t) + sway,
          0.08,
          -0.12,
          1.68,
          t,
          0.82,
          0.33,
        );
        ctx.draw(
          'burger',
          0.88,
          0.61 + 0.014 * Math.cos(0.4 * t),
          base * 0.111,
          0.26 * t + sway,
          0.24,
          0.1,
          1.56,
          t,
          0.95,
          0.23,
        );
      }
    }
    if (!reduced.matches) frame = requestAnimationFrame(paint);
  }
  function start() {
    if (!frame) frame = requestAnimationFrame(paint);
  }
  new ResizeObserver(() => {
    ctx.resize();
    last = 0;
    start();
  }).observe(canvas);
  new IntersectionObserver(([entry]) => {
    running = entry.isIntersecting;
    if (running) start();
  }).observe(canvas);
  reduced.addEventListener('change', start);
  document.addEventListener('visibilitychange', start);
  canvas.parentNode.addEventListener('pointermove', (e) => {
    if (!reduced.matches) mouse = 0.28 * (e.clientX / window.innerWidth - 0.5);
  });
  await Promise.all(
    ['cook', 'burger'].map(async (name) => {
      ctx.load(name, await cloud(name));
      last = 0;
      start();
    }),
  );
}

export function explorer(canvas) {
  const ctx = engine(canvas);
  const stage = canvas.parentNode;
  let yaw = 0,
    pitch = 0,
    drag = null,
    current = '',
    focus = '',
    zoom = 1;
  const presets = {
    cook: [-0.12, 0.09, 0.89],
    fryer: [-0.6, 0.35, 0.86],
    burger: [0.24, 0.18, 0.88],
    tray: [-0.36, 0.53, 0.99],
  };
  function paint() {
    ctx.clear(false);
    const r = Math.min(canvas.clientWidth, canvas.clientHeight) * 0.41 * zoom;
    ctx.draw(current, 0.5, 0.478, r, yaw, pitch, 0, Math.min(3.45, Math.max(2, r / 83)));
  }
  function reset() {
    [yaw, pitch, zoom] = presets[current] || [0, 0, 1];
    paint();
  }
  stage.querySelector('#reset').addEventListener('click', reset);
  new ResizeObserver(() => {
    ctx.resize();
    paint();
  }).observe(canvas);
  canvas.addEventListener('pointerdown', (e) => {
    if (!e.isPrimary) return;
    canvas.setPointerCapture(e.pointerId);
    drag = { x: e.clientX, y: e.clientY, yaw, pitch };
  });
  canvas.addEventListener('pointermove', (e) => {
    if (!e.isPrimary || !drag) return;
    yaw = drag.yaw - (e.clientX - drag.x) * 0.011;
    pitch = Math.max(-1.45, Math.min(1.45, drag.pitch + (e.clientY - drag.y) * 0.009));
    paint();
  });
  for (const type of ['lostpointercapture', 'pointercancel', 'pointerup'])
    canvas.addEventListener(type, () => {
      drag = null;
    });
  canvas.addEventListener('keydown', (e) => {
    if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Home'].includes(e.key)) return;
    e.preventDefault();
    if (e.key === 'Home') return reset();
    yaw += (e.key === 'ArrowLeft' ? 1 : e.key === 'ArrowRight' ? -1 : 0) * 0.16;
    pitch = Math.max(
      -1.45,
      Math.min(1.45, pitch + (e.key === 'ArrowUp' ? -0.14 : e.key === 'ArrowDown' ? 0.14 : 0)),
    );
    paint();
  });
  return async (name) => {
    focus = name;
    try {
      const vertices = await cloud(name);
      if (focus !== name) return;
      ctx.load(name, vertices);
      current = name;
      stage.classList.remove('static');
      stage.classList.add('loaded');
      ctx.resize();
      reset();
    } catch {
      if (focus === name) {
        stage.classList.remove('loaded');
        stage.classList.add('static');
      }
    }
  };
}

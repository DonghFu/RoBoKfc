import { hero, explorer } from './cloud.js';

const $ = (s) => document.querySelector(s);
const nav = $('#nav'),
  movie = $('#movie'),
  screen = $('#screen'),
  sound = $('#soundPlay');
const zh = () => document.documentElement.lang === 'zh-CN';
const text = (en, cn) => (zh() ? cn : en);
const sections = ['making', 'scenes', 'film'].map((id) => document.getElementById(id));
const anchors = Array.from(nav.querySelectorAll('.links a'));
function highlight() {
  nav.classList.toggle('scrolled', window.scrollY > 70);
  const active = sections.find((s) => s.getBoundingClientRect().top < window.innerHeight * 0.42);
  // Keep the two camera labels visible even in a short, landscape viewport.
  const view = screen.getBoundingClientRect();
  nav.classList.toggle(
    'over-film',
    view.top < 78 && view.bottom > Math.min(view.height * 0.55, innerHeight * 0.45),
  );
  anchors.forEach((link) => link.classList.toggle('active', !!active && link.hash === '#' + active.id));
}
window.addEventListener('scroll', highlight, { passive: true });
window.addEventListener('resize', highlight);
highlight();

const chapters = [
  { time: 0, image: 'fry', title: ['Fry the potatoes', '薯条下锅'] },
  { time: 5.5, image: 'drain', title: ['Lift and drain', '提篮沥油'] },
  { time: 8.5, image: 'burger', title: ['Build the burger', '组装汉堡'] },
  { time: 18.5, image: 'tray', title: ['Serve the tray', '双臂出餐'] },
];
const scenes = [
  {
    name: 'cook',
    image: 'start',
    title: ['Robot', '机器人'],
    label: 'CREW',
    copy: [
      'A pair of cameras sits beneath the cap. Each arm bends at the elbow to keep the gripper over its target.',
      '红帽下是一对摄像头。机械臂按夹爪目标位置计算肩、肘姿态，让两只夹爪能各自对准食材。',
    ],
  },
  {
    name: 'fryer',
    image: 'drain',
    title: ['Basket', '炸篮'],
    label: 'FRYER',
    copy: [
      'The jaws hold the handle through the whole dip. A short shake over the fryer lets the last drops fall through the mesh.',
      '夹爪从下锅到出锅都握着同一处把手。提篮后在锅口轻抖，油滴从底部网眼落回锅里。',
    ],
  },
  {
    name: 'burger',
    image: 'burger',
    title: ['Burger', '汉堡'],
    label: 'ASSEMBLY',
    copy: [
      'The fillet lands on lettuce and tomato. The other arm brings the sesame bun across and releases it just above the crust.',
      '鸡排先落到生菜和番茄上。另一只夹爪从旁边拿起芝麻面包，对准鸡排，轻轻合上。',
    ],
  },
  {
    name: 'tray',
    image: 'tray',
    title: ['Tray', '托盘'],
    label: 'PICKUP',
    copy: [
      'Both grippers travel together. The tray slides towards the customer with the burger in front and the drink tucked behind.',
      '两只夹爪同步向前推。汉堡放在托盘前面，饮料和薯条摆在后面，最后一起松手。',
    ],
  },
];
let chosen = 0;
hero($('#particles')).catch(() => {
  $('#particles').hidden = true;
  $('#top').classList.add('flat');
});
let setScene;
const syncHints = () => {
  const still = $('#stage').classList.contains('static');
  $('#sceneHint').hidden = still;
  $('#stillHint').hidden = !still;
};
new MutationObserver(syncHints).observe($('#stage'), { attributes: true, attributeFilter: ['class'] });
try {
  setScene = explorer($('#model'));
} catch {
  $('#stage').classList.add('static');
}
function choose(i, load = true) {
  chosen = i;
  const scene = scenes[i];
  $('#sceneName').textContent = scene.label;
  $('#fallback').src = `assets/media/${scene.image}.jpg`;
  $('#fallback').alt = zh() ? scene.copy[1] : scene.copy[0];
  $('#choices')
    .querySelectorAll('button')
    .forEach((el, j) => {
      el.setAttribute('aria-pressed', String(j === i));
      el.querySelector('span').hidden = i !== j;
    });
  if (load) setScene?.(scene.name);
}
function renderLanguage() {
  document.title = text(
    'RoBoKfc · A Robot on the Crazy Thursday Shift',
    'RoBoKfc · 疯狂星期四，机器人值班',
  );
  $('#model').ariaLabel = text(
    'Point cloud. Drag or use arrow keys to rotate. Use Home to reset.',
    '场景点云。拖动或使用方向键旋转，按 Home 重置。',
  );
  $('#chapters').replaceChildren();
  for (const [i, ch] of chapters.entries()) {
    const button = document.createElement('button');
    button.className = 'chapter';
    const stamp = '00:' + String(Math.floor(ch.time)).padStart(2, '0') + (ch.time % 1 ? '.5' : '');
    button.innerHTML = `<img src="assets/media/${ch.image}.jpg" loading="lazy" alt=""><span><span class="timing">${stamp}</span><b>${text(...ch.title)}</b></span>`;
    button.addEventListener('click', () => play(ch.time, !movie.muted));
    $('#chapters').appendChild(button);
  }
  $('#choices').replaceChildren();
  for (const [i, s] of scenes.entries()) {
    const button = document.createElement('button');
    button.className = 'choice';
    button.innerHTML = `<strong>${text(...s.title)}</strong><svg><use href="#arrow"/></svg><span>${text(...s.copy)}</span>`;
    button.addEventListener('click', () => choose(i));
    $('#choices').appendChild(button);
  }
  choose(chosen, false);
  updateTime();
}
$('#language').addEventListener('click', () => {
  document.documentElement.lang = zh() ? 'en' : 'zh-CN';
  const url = new URL(location.href);
  url.searchParams.set('lang', zh() ? 'zh' : 'en');
  history.replaceState(null, '', url);
  renderLanguage();
});
renderLanguage();
const lazy = new IntersectionObserver(
  (entries) => {
    if (entries[0].isIntersecting) {
      choose(chosen);
      lazy.disconnect();
    }
  },
  { rootMargin: '480px' },
);
lazy.observe($('#stage'));

let userStarted = false,
  pausedByScroll = false,
  wasVisible = false;
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const saveData = navigator.connection?.saveData;
function updateTime() {
  const t = movie.currentTime || 0;
  const next = chapters.findIndex((chapter) => chapter.time > t);
  const i = next === -1 ? chapters.length - 1 : Math.max(0, next - 1);
  const section = chapters[i] || chapters[0];
  const end = chapters[i + 1]?.time || movie.duration || 24;
  const frac = Math.min(1, Math.max(0, (t - section.time) / (end - section.time)));
  $('#chapters')
    .querySelectorAll('button')
    .forEach((el, j) => {
      el.setAttribute('aria-current', String(i === j));
      el.style.setProperty('--progress', j === i ? frac : 0);
    });
}
const showScreen = () =>
  screen.scrollIntoView({ block: 'center', behavior: reduceMotion.matches ? 'instant' : 'smooth' });
function play(start, withSound) {
  userStarted = true;
  pausedByScroll = false;
  if (Number.isFinite(start)) movie.currentTime = start;
  movie.muted = !withSound;
  sound.hidden = true;
  movie.play().catch(() => {
    movie.controls = true;
  });
  showScreen();
}
$('#watch').addEventListener('click', (e) => {
  e.preventDefault();
  history.replaceState(null, '', '#film');
  play(0, true);
});
sound.addEventListener('click', () => {
  movie.muted = false;
  userStarted = true;
  sound.hidden = true;
  movie.play().catch(() => {
    movie.controls = true;
  });
});
movie.addEventListener('timeupdate', updateTime);
movie.addEventListener('seeked', updateTime);
movie.addEventListener('volumechange', () => {
  if (!movie.muted) {
    userStarted = true;
    sound.hidden = true;
  }
});
movie.addEventListener('pause', () => (sound.hidden = true));
movie.addEventListener('play', () => (sound.hidden = userStarted || !movie.muted));
movie.addEventListener('error', () => (sound.hidden = true));
new IntersectionObserver(
  ([entry]) => {
    if (entry.intersectionRatio > 0.38) {
      const first = !wasVisible;
      wasVisible = true;
      if ((first && !userStarted && !reduceMotion.matches && !saveData) || pausedByScroll) {
        pausedByScroll = false;
        movie.play().catch(() => (sound.hidden = true));
      }
    } else if (entry.intersectionRatio === 0 && !movie.paused && !document.fullscreenElement) {
      pausedByScroll = true;
      movie.pause();
    }
  },
  { threshold: [0, 0.38] },
).observe(movie);

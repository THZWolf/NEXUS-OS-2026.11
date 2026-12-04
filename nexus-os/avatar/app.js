import * as THREE from './three.module.js';

const $ = (id) => document.getElementById(id);
const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ------------------------------------------------------------------ */
/* Estado da interface                                                 */
/* ------------------------------------------------------------------ */

const chat = {
  history: [],
  busy: false,
  voice: false,
  started: false,
};

const ui = {
  messages: $('messages'),
  form: $('chat-form'),
  input: $('input'),
  send: $('send'),
  suggestions: $('suggestions'),
  clear: $('clear'),
  voice: $('voice'),
  openGlobe: $('open-globe'),
  stateBadge: $('state-badge'),
  stateLabel: $('state-label'),
  clock: $('clock'),
  engine: $('engine'),
  enginePill: $('engine-pill'),
  model: $('model-name'),
  ram: $('ram'),
  globeState: $('globe-state'),
  online: $('online'),
  chatName: $('chat-name'),
  avatarName: $('avatar-name'),
  dotOllama: $('dot-ollama'),
  dotGlobe: $('dot-globe'),
  ollamaText: $('ollama-text'),
  globeText: $('globe-text'),
  renderNote: $('render-note'),
};

const STATE_LABELS = {
  idle: 'EM ESPERA',
  listening: 'OUVINDO',
  thinking: 'PENSANDO',
  speaking: 'FALANDO',
};

let avatarState = 'idle';

function setState(next) {
  if (!STATE_LABELS[next]) return;
  avatarState = next;
  ui.stateLabel.textContent = STATE_LABELS[next];
  ui.stateBadge.className = `state-badge ${next === 'idle' ? '' : next}`.trim();
  if (window.__nexusAvatar) window.__nexusAvatar.setState(next);
}

/* ------------------------------------------------------------------ */
/* Cena 3D                                                             */
/* ------------------------------------------------------------------ */

function initScene() {
  const canvas = $('scene');
  const wrap = $('canvas-wrap');
  if (!canvas || !wrap) return;

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: false,
      alpha: true,
      powerPreference: 'low-power',
      preserveDrawingBuffer: false,
    });
  } catch (error) {
    document.body.classList.add('no-webgl');
    ui.renderNote.textContent = 'fallback CSS';
    return;
  }
  if (!renderer.getContext()) {
    document.body.classList.add('no-webgl');
    ui.renderNote.textContent = 'fallback CSS';
    return;
  }

  renderer.setPixelRatio(1);
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.setClearColor(0x000000, 0);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(42, 1, 0.1, 60);
  camera.position.set(0, 0, 7.8);

  const core = new THREE.Group();
  scene.add(core);

  /* textura radial para brilho e partículas */
  const dot = (() => {
    const c = document.createElement('canvas');
    c.width = c.height = 64;
    const ctx = c.getContext('2d');
    const g = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
    g.addColorStop(0, 'rgba(255,255,255,1)');
    g.addColorStop(0.28, 'rgba(190,255,236,0.9)');
    g.addColorStop(0.62, 'rgba(90,220,190,0.25)');
    g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 64, 64);
    return new THREE.CanvasTexture(c);
  })();

  const glow = new THREE.Sprite(
    new THREE.SpriteMaterial({
      map: dot,
      color: 0x72e0c1,
      transparent: true,
      opacity: 0.5,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    })
  );
  glow.scale.set(8.2, 8.2, 1);
  core.add(glow);

  /* núcleo escuro */
  core.add(
    new THREE.Mesh(
      new THREE.SphereGeometry(0.96, 32, 24),
      new THREE.MeshBasicMaterial({ color: 0x03100f, transparent: true, opacity: 0.86 })
    )
  );

  /* casca holográfica com shader */
  const uniforms = {
    uTime: { value: 0 },
    uColorA: { value: new THREE.Color(0x2bd8b4) },
    uColorB: { value: new THREE.Color(0x86b9ff) },
    uOpacity: { value: 0.9 },
  };
  const shellMaterial = new THREE.ShaderMaterial({
    uniforms,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    vertexShader: `
      varying vec3 vN;
      varying vec3 vP;
      void main() {
        vN = normalize(normalMatrix * normal);
        vP = position;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform float uTime;
      uniform vec3 uColorA;
      uniform vec3 uColorB;
      uniform float uOpacity;
      varying vec3 vN;
      varying vec3 vP;
      void main() {
        float fresnel = pow(1.0 - abs(dot(normalize(vN), vec3(0.0, 0.0, 1.0))), 2.1);
        float scan = 0.5 + 0.5 * sin(vP.y * 16.0 - uTime * 2.2);
        float grid = smoothstep(0.55, 0.95, abs(sin(vP.x * 8.0)) * abs(sin(vP.y * 8.0)));
        vec3 color = mix(uColorA, uColorB, clamp(scan * 0.6 + grid * 0.3, 0.0, 1.0));
        float alpha = (fresnel * 0.62 + 0.035 + grid * 0.045) * uOpacity;
        gl_FragColor = vec4(color, alpha);
      }
    `,
  });
  const shell = new THREE.Mesh(new THREE.SphereGeometry(1.56, 64, 40), shellMaterial);
  core.add(shell);

  /* malhas de wireframe */
  const wire = new THREE.Mesh(
    new THREE.IcosahedronGeometry(1.64, 3),
    new THREE.MeshBasicMaterial({
      color: 0x72e0c1,
      wireframe: true,
      transparent: true,
      opacity: 0.14,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    })
  );
  core.add(wire);

  const outerWire = new THREE.Mesh(
    new THREE.IcosahedronGeometry(2.14, 1),
    new THREE.MeshBasicMaterial({
      color: 0x86b9ff,
      wireframe: true,
      transparent: true,
      opacity: 0.11,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    })
  );
  core.add(outerWire);

  /* anéis orbitais */
  const rings = [];
  const ringSpecs = [
    { radius: 2.28, tiltX: Math.PI / 2.05, tiltY: 0.18, color: 0x72e0c1, opacity: 0.4, speed: 0.1 },
    { radius: 2.62, tiltX: Math.PI / 1.55, tiltY: -0.46, color: 0x86b9ff, opacity: 0.26, speed: -0.07 },
    { radius: 2.94, tiltX: 1.18, tiltY: 0.92, color: 0x72e0c1, opacity: 0.14, speed: 0.045 },
  ];
  const satelliteGeometry = new THREE.SphereGeometry(0.045, 10, 8);
  ringSpecs.forEach((spec) => {
    const ring = new THREE.Mesh(
      new THREE.TorusGeometry(spec.radius, 0.006, 6, 180),
      new THREE.MeshBasicMaterial({
        color: spec.color,
        transparent: true,
        opacity: spec.opacity,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      })
    );
    ring.rotation.set(spec.tiltX, spec.tiltY, 0);
    ring.userData.speed = spec.speed;
    ring.userData.radius = spec.radius;
    ring.userData.angle = Math.random() * Math.PI * 2;
    ring.userData.spin = 0.25 + Math.random() * 0.2;

    const satellite = new THREE.Mesh(
      satelliteGeometry,
      new THREE.MeshBasicMaterial({
        color: spec.color,
        transparent: true,
        opacity: 0.95,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      })
    );
    satellite.userData.ring = ring;
    ring.add(satellite);
    ring.userData.satellite = satellite;
    core.add(ring);
    rings.push(ring);
  });

  /* partículas */
  const particleGroup = new THREE.Group();
  core.add(particleGroup);

  function makeParticles(count, inner, outer, size, opacity) {
    const positions = new Float32Array(count * 3);
    const colors = new Float32Array(count * 3);
    const mint = new THREE.Color(0x72e0c1);
    const blue = new THREE.Color(0x86b9ff);
    const temp = new THREE.Color();
    for (let i = 0; i < count; i += 1) {
      const radius = inner + Math.random() * (outer - inner);
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos(2 * Math.random() - 1);
      positions[i * 3] = radius * Math.sin(phi) * Math.cos(theta);
      positions[i * 3 + 1] = radius * Math.sin(phi) * Math.sin(theta);
      positions[i * 3 + 2] = radius * Math.cos(phi);
      temp.copy(mint).lerp(blue, Math.random());
      colors[i * 3] = temp.r;
      colors[i * 3 + 1] = temp.g;
      colors[i * 3 + 2] = temp.b;
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    const material = new THREE.PointsMaterial({
      size,
      map: dot,
      vertexColors: true,
      transparent: true,
      opacity,
      alphaTest: 0.01,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      sizeAttenuation: true,
    });
    const points = new THREE.Points(geometry, material);
    particleGroup.add(points);
    return points;
  }

  makeParticles(820, 2.0, 3.35, 0.055, 0.78);
  const innerParticles = makeParticles(240, 1.0, 2.0, 0.035, 0.5);
  innerParticles.rotation.set(0.3, 0.6, 0.2);

  /* grade de chão */
  const grid = new THREE.GridHelper(13, 26, 0x1c6a61, 0x123c3c);
  grid.position.y = -2.55;
  grid.material.transparent = true;
  grid.material.opacity = 0.22;
  scene.add(grid);

  /* arcos de dados */
  for (let i = 0; i < 4; i += 1) {
    const points = [];
    const tilt = new THREE.Euler(Math.random() * Math.PI, Math.random() * Math.PI, 0);
    for (let j = 0; j <= 96; j += 1) {
      const angle = (j / 96) * Math.PI * 2;
      const vector = new THREE.Vector3(Math.cos(angle) * 2.02, Math.sin(angle) * 2.02, 0);
      vector.applyEuler(tilt);
      points.push(vector);
    }
    const line = new THREE.Line(
      new THREE.BufferGeometry().setFromPoints(points),
      new THREE.LineBasicMaterial({
        color: i % 2 ? 0x86b9ff : 0x72e0c1,
        transparent: true,
        opacity: 0.08,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      })
    );
    core.add(line);
  }

  /* cores por estado */
  const palettes = {
    idle: [0x2bd8b4, 0x86b9ff],
    listening: [0x86b9ff, 0xc7a6ff],
    thinking: [0xffbd70, 0xff7d83],
    speaking: [0xb2f3dd, 0x72e0c1],
  };
  const targetA = new THREE.Color(palettes.idle[0]);
  const targetB = new THREE.Color(palettes.idle[1]);
  const currentA = targetA.clone();
  const currentB = targetB.clone();
  let sceneState = 'idle';

  function setSceneState(next) {
    const palette = palettes[next] || palettes.idle;
    targetA.setHex(palette[0]);
    targetB.setHex(palette[1]);
    sceneState = next;
  }

  /* tamanho */
  function resize() {
    const width = Math.max(wrap.clientWidth, 1);
    const height = Math.max(wrap.clientHeight, 1);
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
  }
  resize();
  if (window.ResizeObserver) new ResizeObserver(resize).observe(wrap);
  window.addEventListener('resize', resize);

  /* interação suave com o ponteiro */
  const pointer = { x: 0, y: 0 };
  window.addEventListener(
    'pointermove',
    (event) => {
      pointer.x = event.clientX / window.innerWidth - 0.5;
      pointer.y = event.clientY / window.innerHeight - 0.5;
    },
    { passive: true }
  );

  /* loop */
  let last = 0;
  function animate(now) {
    requestAnimationFrame(animate);
    if (document.hidden) return;
    if (now - last < 33) return;
    const delta = Math.min((now - last) / 1000, 0.12);
    last = now;
    const time = now / 1000;

    uniforms.uTime.value = time;
    currentA.lerp(targetA, 0.035);
    currentB.lerp(targetB, 0.035);
    uniforms.uColorA.value.copy(currentA);
    uniforms.uColorB.value.copy(currentB);

    const speed = prefersReduced ? 0.02 : sceneState === 'thinking' ? 0.85 : sceneState === 'speaking' ? 0.48 : 0.18;
    core.rotation.y += delta * speed;
    core.rotation.x = Math.sin(time * 0.12) * 0.1;
    wire.rotation.y -= delta * speed * 0.55;
    outerWire.rotation.y += delta * speed * 0.24;
    outerWire.rotation.z = Math.sin(time * 0.09) * 0.12;
    innerParticles.rotation.y += delta * 0.3;

    const pulse =
      sceneState === 'thinking'
        ? 1 + Math.sin(time * 3.4) * 0.035
        : sceneState === 'speaking'
          ? 1 + Math.sin(time * 7.5) * 0.026
          : 1 + Math.sin(time * 1.1) * 0.012;
    core.scale.setScalar(pulse);
    glow.material.opacity = 0.34 + (sceneState === 'thinking' ? 0.2 : 0.06) + Math.sin(time * 1.5) * 0.03;
    glow.material.color.copy(currentA);

    rings.forEach((ring) => {
      const speedBoost = sceneState === 'thinking' ? 2.4 : 1;
      ring.rotation.z += delta * ring.userData.speed * speedBoost;
      ring.userData.angle += delta * ring.userData.spin * speedBoost;
      const satellite = ring.userData.satellite;
      satellite.position.set(
        Math.cos(ring.userData.angle) * ring.userData.radius,
        Math.sin(ring.userData.angle) * ring.userData.radius,
        0
      );
    });

    if (!prefersReduced) {
      camera.position.x += (pointer.x * 0.72 - camera.position.x) * 0.04;
      camera.position.y += (-pointer.y * 0.48 - camera.position.y) * 0.04;
    }
    camera.lookAt(0, 0, 0);
    renderer.render(scene, camera);
  }

  const gl = renderer.getContext();
  ui.renderNote.textContent = `ativo · ${gl instanceof WebGL2RenderingContext ? 'webgl2' : 'webgl1'}`;
  requestAnimationFrame(animate);

  window.__nexusAvatar = { setState: setSceneState };
}

/* ------------------------------------------------------------------ */
/* Chat                                                                */
/* ------------------------------------------------------------------ */

function scrollMessages() {
  ui.messages.scrollTop = ui.messages.scrollHeight;
}

function addMessage(role, text) {
  const wrap = document.createElement('div');
  wrap.className = `msg ${role}`;
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.textContent = text;
  wrap.appendChild(bubble);
  ui.messages.appendChild(wrap);
  scrollMessages();
  return { wrap, bubble };
}

function addTyping() {
  const wrap = document.createElement('div');
  wrap.className = 'msg assistant typing';
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.innerHTML = '<span class="dots"><i></i><i></i><i></i></span><span class="label">pensando localmente…</span>';
  wrap.appendChild(bubble);
  ui.messages.appendChild(wrap);
  scrollMessages();
  return wrap;
}

function setTypingLabel(wrap, text) {
  const label = wrap.querySelector('.label');
  if (label) label.textContent = text;
}

function trimHistory() {
  if (chat.history.length > 10) chat.history = chat.history.slice(-10);
}

function greet() {
  addMessage(
    'assistant',
    'Olá. Eu sou o Nexus — seu avatar de IA local. Converso com o modelo qwen2.5:0.5b aqui dentro do NEXUS OS, sem enviar nada para a internet. Como posso ajudar?'
  );
}

async function loadHistory() {
  try {
    const response = await fetch('/api/history', { cache: 'no-store' });
    if (!response.ok) throw new Error('history');
    const data = await response.json();
    const messages = Array.isArray(data.messages) ? data.messages : [];
    if (messages.length) {
      messages.slice(-8).forEach((message) => {
        if (message && (message.role === 'user' || message.role === 'assistant')) {
          addMessage(message.role, String(message.content || ''));
          chat.history.push({ role: message.role, content: String(message.content || '') });
        }
      });
      chat.started = true;
      ui.suggestions.hidden = true;
    } else {
      greet();
    }
    trimHistory();
  } catch (error) {
    greet();
  }
}

function autoGrow() {
  ui.input.style.height = 'auto';
  ui.input.style.height = `${Math.min(ui.input.scrollHeight, 120)}px`;
  ui.send.disabled = chat.busy || !ui.input.value.trim();
}

function setBusy(busy) {
  chat.busy = busy;
  ui.send.disabled = busy || !ui.input.value.trim();
  ui.messages.setAttribute('aria-busy', busy ? 'true' : 'false');
}

async function typeText(element, text) {
  if (prefersReduced) {
    element.textContent = text;
    scrollMessages();
    return;
  }
  await new Promise((resolve) => {
    let index = 0;
    const step = () => {
      index = Math.min(text.length, index + 3);
      element.textContent = text.slice(0, index);
      scrollMessages();
      if (index < text.length) {
        window.setTimeout(step, 12);
      } else {
        resolve();
      }
    };
    step();
  });
}

function speak(text) {
  if (!chat.voice || !('speechSynthesis' in window)) return;
  try {
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text.slice(0, 700));
    utterance.lang = 'pt-BR';
    utterance.rate = 1.05;
    utterance.pitch = 0.95;
    utterance.onend = () => {
      if (avatarState === 'speaking') setState('idle');
    };
    window.speechSynthesis.speak(utterance);
  } catch (error) {
    /* voz é opcional */
  }
}

async function sendMessage() {
  const text = ui.input.value.trim();
  if (!text || chat.busy) return;

  chat.started = true;
  ui.suggestions.hidden = true;
  chat.history.push({ role: 'user', content: text });
  addMessage('user', text);
  ui.input.value = '';
  autoGrow();
  setBusy(true);
  setState('thinking');

  const typing = addTyping();
  const slowTimer = window.setTimeout(() => setTypingLabel(typing, 'processando localmente…'), 15000);
  const verySlowTimer = window.setTimeout(
    () => setTypingLabel(typing, 'modelo lento por pouca RAM — aguarde…'),
    45000
  );

  try {
    const response = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ messages: chat.history.slice(-6) }),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(data.error || `Falha local (HTTP ${response.status}).`);
    }
    typing.remove();
    const reply = String(data.reply || '').trim();
    if (!reply) throw new Error('O modelo local não retornou texto.');
    const { bubble } = addMessage('assistant', '');
    await typeText(bubble, reply);
    chat.history.push({ role: 'assistant', content: reply });
    trimHistory();
    setState('speaking');
    speak(reply);
    window.setTimeout(() => {
      if (avatarState === 'speaking') setState('idle');
    }, 1800);
  } catch (error) {
    typing.remove();
    addMessage('system', `Não foi possível responder: ${error.message}`);
    setState('idle');
  } finally {
    window.clearTimeout(slowTimer);
    window.clearTimeout(verySlowTimer);
    setBusy(false);
    ui.input.focus();
  }
}

/* ------------------------------------------------------------------ */
/* Status, personalidade e ações                                       */
/* ------------------------------------------------------------------ */

function setDot(element, state) {
  if (!element) return;
  element.className = `dot ${state}`;
}

async function refreshStatus() {
  try {
    const response = await fetch('/api/status', { cache: 'no-store' });
    if (!response.ok) throw new Error('status');
    const status = await response.json();
    ui.ram.textContent = `${status.ram_used_mb} / ${status.ram_total_mb} MB`;
    ui.globeState.textContent = status.globe ? 'online' : 'offline';
    ui.model.textContent = status.model || 'qwen2.5:0.5b';
    ui.engine.textContent = status.loaded_model ? 'modelo carregado' : 'modelo ocioso';
    ui.enginePill.classList.toggle('off', !status.ollama);
    ui.online.innerHTML = `<i></i> ${status.ollama ? 'online' : 'offline'}`;
    ui.online.classList.toggle('off', !status.ollama);
    setDot(ui.dotOllama, status.ollama ? 'ok' : 'bad');
    setDot(ui.dotGlobe, status.globe ? 'ok' : 'mid');
    ui.ollamaText.textContent = status.ollama ? 'online' : 'offline';
    ui.globeText.textContent = status.globe ? 'online' : 'offline';
  } catch (error) {
    ui.engine.textContent = 'sem conexão';
    ui.enginePill.classList.add('off');
    ui.online.innerHTML = '<i></i> offline';
    ui.online.classList.add('off');
    setDot(ui.dotOllama, 'bad');
    setDot(ui.dotGlobe, 'mid');
    ui.ollamaText.textContent = 'offline';
    ui.globeText.textContent = 'offline';
  }
}

async function applyPersonality() {
  try {
    const response = await fetch('/api/personality', { cache: 'no-store' });
    const profile = await response.json();
    if (profile.accent) document.documentElement.style.setProperty('--accent', profile.accent);
    if (profile.glow) document.documentElement.style.setProperty('--glow', profile.glow);
    if (profile.name) {
      ui.avatarName.textContent = profile.name;
      ui.chatName.textContent = profile.name;
      document.title = `${profile.name} · NEXUS Avatar 3D`;
      const mini = document.querySelector('.avatar-mini');
      if (mini) mini.textContent = profile.name.slice(0, 1).toUpperCase();
    }
    if (profile.model) ui.model.textContent = profile.model;
  } catch (error) {
    /* mantém os padrões */
  }
}

function updateClock() {
  ui.clock.textContent = new Date().toLocaleTimeString('pt-BR', {
    hour: '2-digit',
    minute: '2-digit',
  });
}

function toggleVoice() {
  if (!('speechSynthesis' in window)) {
    addMessage('system', 'A síntese de voz não está disponível neste navegador.');
    return;
  }
  chat.voice = !chat.voice;
  ui.voice.setAttribute('aria-pressed', String(chat.voice));
  const label = ui.voice.lastChild;
  if (label && label.nodeType === Node.TEXT_NODE) {
    label.textContent = ` Voz: ${chat.voice ? 'on' : 'off'}`;
  }
  if (chat.voice) {
    speak('Voz ativada.');
  } else {
    window.speechSynthesis.cancel();
    if (avatarState === 'speaking') setState('idle');
  }
}

function openGlobe() {
  window.open('http://127.0.0.1:3001/', '_blank', 'noopener');
}

async function clearConversation() {
  if (chat.busy) return;
  try {
    await fetch('/api/clear', { method: 'POST' });
  } catch (error) {
    /* segue limpando a interface */
  }
  ui.messages.innerHTML = '';
  chat.history = [];
  chat.started = false;
  ui.suggestions.hidden = false;
  greet();
  addMessage('system', 'Histórico local apagado.');
  setState('idle');
}

function bindUI() {
  ui.form.addEventListener('submit', (event) => {
    event.preventDefault();
    sendMessage();
  });
  ui.input.addEventListener('input', autoGrow);
  ui.input.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      sendMessage();
    }
  });
  ui.input.addEventListener('focus', () => {
    if (avatarState === 'idle') setState('listening');
  });
  ui.input.addEventListener('blur', () => {
    if (avatarState === 'listening') setState('idle');
  });
  ui.suggestions.addEventListener('click', (event) => {
    const button = event.target.closest('button');
    if (!button) return;
    ui.input.value = button.textContent || '';
    autoGrow();
    sendMessage();
  });
  ui.clear.addEventListener('click', clearConversation);
  ui.voice.addEventListener('click', toggleVoice);
  ui.openGlobe.addEventListener('click', openGlobe);
}

/* ------------------------------------------------------------------ */
/* Boot                                                                */
/* ------------------------------------------------------------------ */

applyPersonality();
bindUI();
initScene();
loadHistory();
refreshStatus();
updateClock();
window.setInterval(refreshStatus, 20000);
window.setInterval(updateClock, 1000);
window.setTimeout(() => {
  fetch('/api/warm', { method: 'POST' }).catch(() => {});
}, 1200);
autoGrow();

/* Estado compartilhado da interface do Avatar NEXUS. */

export const $ = (id) => document.getElementById(id);
export const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

export const chat = {
  history: [],
  busy: false,
  voice: false,
  started: false,
};

export const ui = {
  messages: $('messages'),
  form: $('chat-form'),
  input: $('input'),
  send: $('send'),
  suggestions: $('suggestions'),
  clear: $('clear'),
  voice: $('voice'),
  openGlobe: $('open-globe'),
  openDashboard: $('open-dashboard'),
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

export let avatarState = 'idle';

export function setState(next) {
  if (!STATE_LABELS[next]) return;
  avatarState = next;
  ui.stateLabel.textContent = STATE_LABELS[next];
  ui.stateBadge.className = `state-badge ${next === 'idle' ? '' : next}`.trim();
  if (window.__nexusAvatar) window.__nexusAvatar.setState(next);
}

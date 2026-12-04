/* Estado do sistema, personalidade e relógio da interface. */

import { ui } from './state.js';

function setDot(element, state) {
  if (!element) return;
  element.className = `dot ${state}`;
}

export async function refreshStatus() {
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

export async function applyPersonality() {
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

export function updateClock() {
  ui.clock.textContent = new Date().toLocaleTimeString('pt-BR', {
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function initStatus() {
  applyPersonality();
  refreshStatus();
  updateClock();
  window.setInterval(refreshStatus, 20000);
  window.setInterval(updateClock, 1000);
}

/* Chat local: mensagens, histórico, voz e ações da conversa. */

import { avatarState, chat, prefersReduced, setState, ui } from './state.js';

function scrollMessages() {
  ui.messages.scrollTop = ui.messages.scrollHeight;
}

export function addMessage(role, text) {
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

export function autoGrow() {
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

function openDashboard() {
  window.open('/dashboard', '_blank', 'noopener');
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
  if (ui.openDashboard) ui.openDashboard.addEventListener('click', openDashboard);
}

export function initChat() {
  bindUI();
  loadHistory();
  autoGrow();
}

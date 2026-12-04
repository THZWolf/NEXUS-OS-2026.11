/* Entrada do Avatar NEXUS: liga cena 3D, chat e estado do sistema. */

import { initChat } from './js/chat.js';
import { initScene } from './js/scene.js';
import { initStatus } from './js/status.js';

initStatus();
initChat();
initScene();

window.setTimeout(() => {
  fetch('/api/warm', { method: 'POST' }).catch(() => {});
}, 1200);

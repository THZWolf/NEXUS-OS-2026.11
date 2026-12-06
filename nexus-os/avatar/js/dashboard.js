/* Dashboard NEXUS: troca os dados demonstrativos por estado local ao vivo. */

(function () {
  'use strict';

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  function setText(element, value) {
    if (element) element.textContent = value;
  }

  function findCard(title) {
    return $$('.sidecard').find((card) => {
      const heading = card.querySelector('h3');
      return heading && heading.textContent.toLowerCase().includes(title.toLowerCase());
    });
  }

  function findSection(title) {
    return $$('.section-title').find((section) =>
      section.textContent.toLowerCase().includes(title.toLowerCase())
    );
  }

  function setBadge(element, text, warn = false) {
    if (!element) return;
    element.textContent = text;
    element.classList.toggle('warn', warn);
  }

  function clock() {
    const now = new Date();
    const time = now.toLocaleTimeString('pt-BR', {
      hour: '2-digit',
      minute: '2-digit',
    });
    setText($('#clockTop'), time);
    setText($('#clockMobile'), time);
    const date = now.toLocaleDateString('pt-BR', {
      weekday: 'long',
      day: '2-digit',
      month: 'long',
    });
    setText($('#dateText'), date.charAt(0).toUpperCase() + date.slice(1));
  }

  function uptime(seconds) {
    const total = Math.max(0, Number(seconds) || 0);
    const days = Math.floor(total / 86400);
    const hours = Math.floor((total % 86400) / 3600);
    const minutes = Math.floor((total % 3600) / 60);
    if (days > 0) return `${days}d ${hours}h`;
    if (hours > 0) return `${hours}h ${minutes}min`;
    return `${minutes}min`;
  }

  function memory(status) {
    const used = Number(status.ram_used_mb) || 0;
    const total = Number(status.ram_total_mb) || 0;
    const percent = total ? Math.round((used / total) * 100) : 0;
    return { used, total, percent };
  }

  function disk(status) {
    const used = Number(status.disk_used_gb) || 0;
    const total = Number(status.disk_total_gb) || 0;
    const percent = Number(status.disk_percent) || 0;
    return { used, total, percent };
  }

  async function json(url) {
    const response = await fetch(url, { cache: 'no-store' });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return response.json();
  }

  function renderNetwork(status) {
    const card = $('.network');
    if (!card) return;
    setText(card.querySelector('.network-name'), 'Nexus local');
    setText(
      card.querySelector('.network-sub'),
      status.ollama
        ? 'Loopback 127.0.0.1 · Ollama online'
        : 'Loopback 127.0.0.1 · Ollama offline'
    );
    setBadge(
      card.querySelector('.badge'),
      status.ollama ? '● ONLINE' : '● OFFLINE',
      !status.ollama
    );
    const meta = card.querySelector('.net-meta span');
    setText(meta, 'LOCAL · SEM NUVEM');
    const bars = $$('.network-bars i', card);
    bars.forEach((bar, index) => {
      bar.style.opacity = status.ollama ? String(0.45 + index * 0.14) : '0.18';
    });
  }

  function renderResources(status) {
    const card = findCard('Recursos do sistema');
    if (!card) return;
    const ram = memory(status);
    const storage = disk(status);
    const label = card.querySelector('.label');
    setText(label, 'AO VIVO');

    const rows = $$('.sysline', card);
    if (rows[0]) {
      setText(rows[0].querySelector('span'), 'Memória');
      setText(rows[0].querySelector('b'), `${ram.used} / ${ram.total} MB`);
    }
    if (rows[1]) {
      setText(rows[1].querySelector('span'), 'Armazenamento');
      setText(
        rows[1].querySelector('b'),
        `${storage.used.toFixed(1)} / ${storage.total.toFixed(1)} GB`
      );
    }
    if (rows[2]) {
      setText(rows[2].querySelector('span'), 'Uptime');
      setText(rows[2].querySelector('b'), uptime(status.uptime_s));
    }

    const bars = $$('.storage i', card);
    if (bars[0]) bars[0].style.width = `${ram.percent}%`;
    if (bars[1]) bars[1].style.width = `${storage.percent}%`;

    let extra = card.querySelector('[data-nexus-extra]');
    if (!extra) {
      extra = document.createElement('div');
      extra.className = 'sysline';
      extra.setAttribute('data-nexus-extra', 'true');
      const name = document.createElement('span');
      const value = document.createElement('b');
      extra.append(name, value);
      card.appendChild(extra);
    }
    setText(extra.querySelector('span'), 'Modelo / Globo');
    setText(
      extra.querySelector('b'),
      `${status.loaded_model ? 'carregado' : 'ocioso'} · ${status.globe ? 'online' : 'offline'}`
    );
  }

  function renderSecurity(status, report) {
    const card = findCard('Security posture');
    if (!card) return;
    const ok = report ? report.status === 'ok' : Boolean(status.ollama);
    const badges = $$('.badge', card);
    setBadge(badges[0], ok ? '● LOCAL OK' : '● ATENÇÃO', !ok);
    if (badges[1]) setBadge(badges[1], '● AO VIVO', false);
    setText(
      card.querySelector('p'),
      report
        ? 'Serviços, portas, RAM e disco verificados em 127.0.0.1. Nenhum dado sai da máquina.'
        : 'Estado local consultado em 127.0.0.1. Nenhum dado sai da máquina.'
    );
  }

  function renderActivity(report) {
    const card = $('.activity') || findCard('Atividade recente');
    if (!card || !report || !Array.isArray(report.checks)) return;
    const list = card.querySelector('.activity-list');
    if (!list) return;
    list.textContent = '';
    report.checks.slice(0, 4).forEach((check) => {
      const row = document.createElement('div');
      row.className = 'activity-row';

      const icon = document.createElement('div');
      icon.className = 'activity-icon';
      icon.textContent = check.ok ? '✓' : check.required ? '!' : '·';

      const text = document.createElement('div');
      const title = document.createElement('strong');
      title.textContent = String(check.label || check.id || 'Verificação');
      const detail = document.createElement('small');
      detail.textContent = String(check.detail || '');
      text.append(title, detail);

      const time = document.createElement('time');
      time.textContent = check.ok ? 'ok' : check.required ? 'falha' : 'aviso';

      row.append(icon, text, time);
      list.appendChild(row);
    });
  }

  function render(status, report) {
    if (!status) {
      const card = $('.network');
      if (card) {
        setText(card.querySelector('.network-name'), 'Nexus local');
        setText(
          card.querySelector('.network-sub'),
          'Abra por http://127.0.0.1:8766/dashboard'
        );
        setBadge(card.querySelector('.badge'), '● OFFLINE', true);
      }
      const resources = findCard('Recursos do sistema');
      if (resources) setText(resources.querySelector('.label'), 'SEM DADOS');
      return;
    }

    setText($('.status-items .signal'), status.ollama ? 'Online' : 'Offline');
    const percent = memory(status).percent;
    const topRam = $$('.status-items .sysitem').find((item) => item.textContent.includes('%'));
    if (topRam) {
      const textNode = Array.from(topRam.childNodes).find(
        (node) => node.nodeType === Node.TEXT_NODE && node.textContent.trim()
      );
      if (textNode) textNode.textContent = `◒ ${percent}%`;
    }

    renderNetwork(status);
    renderResources(status);
    renderSecurity(status, report);
    renderActivity(report);

    const systemTitle = findSection('Visão do sistema');
    if (systemTitle) setText(systemTitle.querySelector('.label'), 'AO VIVO');
    const welcomeStat = $('.welcome-stat');
    if (welcomeStat) setText(welcomeStat, 'LOCAL · NEXUS OS 2026.11');
  }

  async function refresh() {
    clock();
    const results = await Promise.allSettled([
      json('/api/status'),
      json('/api/diagnostics'),
    ]);
    const status = results[0].status === 'fulfilled' ? results[0].value : null;
    const report = results[1].status === 'fulfilled' ? results[1].value : null;
    render(status, report);
  }

  clock();
  refresh();
  window.setInterval(clock, 1000);
  window.setInterval(refresh, 30000);
})();

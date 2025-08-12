document.addEventListener('DOMContentLoaded', () => {
  const modelSelector = document.getElementById('modelSelector');
  const switchModelBtn = document.getElementById('switchModelBtn');
  const refreshStatusBtn = document.getElementById('refreshStatusBtn');
  const currentModelBadge = document.getElementById('currentModel');
  const testMessageInput = document.getElementById('testMessage');
  const sendTestBtn = document.getElementById('sendTestBtn');
  const testResult = document.getElementById('testResult');
  const historyContainer = document.getElementById('messageHistory');
  const themeToggle = document.getElementById('themeToggle');

  const gptLocalStatus = document.getElementById('gptLocalStatus');
  const gptLocalTime = document.getElementById('gptLocalTime');
  const openaiStatus = document.getElementById('openaiStatus');
  const openaiTime = document.getElementById('openaiTime');
  const clinicorpStatus = document.getElementById('clinicorpStatus');
  const clinicorpTime = document.getElementById('clinicorpTime');

  const totalRequests = document.getElementById('totalRequests');
  const successRate = document.getElementById('successRate');
  const avgResponseTime = document.getElementById('avgResponseTime');
  const failedRequests = document.getElementById('failedRequests');

  // Conversations elements
  const convFilters = document.querySelectorAll('.conv-filter');
  const convSearch = document.getElementById('convSearch');
  const convTotal = document.getElementById('convTotal');
  const convAgents = document.getElementById('convAgents');
  const convChannels = document.getElementById('convChannels');
  const conversationsList = document.getElementById('conversationsList');
  let currentConvFilter = 'unresolved';

  // Theme
  function applyTheme(theme) {
    const body = document.body;
    if (theme === 'dark') {
      body.classList.remove('theme-light');
      body.classList.add('theme-dark');
      themeToggle.querySelector('span').textContent = 'Claro';
      themeToggle.querySelector('i').className = 'fas fa-sun me-1';
    } else {
      body.classList.remove('theme-dark');
      body.classList.add('theme-light');
      themeToggle.querySelector('span').textContent = 'Escuro';
      themeToggle.querySelector('i').className = 'fas fa-moon me-1';
    }
    localStorage.setItem('dashboardTheme', theme);
  }
  const savedTheme = localStorage.getItem('dashboardTheme') || 'light';
  applyTheme(savedTheme);
  themeToggle?.addEventListener('click', () => {
    applyTheme(document.body.classList.contains('theme-dark') ? 'light' : 'dark');
  });

  function setBadge(el, status, timeEl, responseTime) {
    el.classList.remove('bg-success', 'bg-danger', 'bg-warning', 'bg-secondary');
    let text = 'Desconhecido';
    let badge = 'bg-secondary';
    if (status === 'online') { text = 'Online'; badge = 'bg-success'; }
    else if (status === 'offline') { text = 'Offline'; badge = 'bg-danger'; }
    else if (status === 'not_configured') { text = 'Não Configurado'; badge = 'bg-warning'; }
    else if (status === 'error') { text = 'Erro'; badge = 'bg-danger'; }
    el.textContent = text;
    el.classList.add(badge);
    if (timeEl) timeEl.textContent = responseTime ? `${responseTime.toFixed(2)}s` : '';
  }

  async function fetchStatus() {
    try {
      const res = await fetch('/api/status');
      const data = await res.json();
      currentModelBadge.textContent = data.current_model;
      setBadge(gptLocalStatus, data.gpt_local.status, gptLocalTime, data.gpt_local.response_time);
      setBadge(openaiStatus, data.openai_api.status, openaiTime, data.openai_api.response_time);
      setBadge(clinicorpStatus, data.clinicorp.status, clinicorpTime, data.clinicorp.response_time);
      // sidebar footer badges
      const sbZapi = document.getElementById('sbZapi');
      const sbOpenai = document.getElementById('sbOpenai');
      const sbClinicorp = document.getElementById('sbClinicorp');
      applySidebarBadge(sbZapi, (data.zapi && data.zapi.status) || 'unknown');
      applySidebarBadge(sbOpenai, data.openai_api.status);
      applySidebarBadge(sbClinicorp, data.clinicorp.status);
      totalRequests.textContent = data.total_requests || 0;
      const success = data.successful_requests || 0;
      const total = data.total_requests || 0;
      const failed = data.failed_requests || 0;
      const rate = total ? (success / total) * 100 : 0;
      successRate.textContent = `${rate.toFixed(0)}%`;
      failedRequests.textContent = failed;
    } catch (e) {
      console.error('Erro ao buscar status', e);
    }
  }

  function applySidebarBadge(el, status) {
    if (!el) return;
    el.classList.remove('bg-success','bg-danger','bg-warning','bg-secondary');
    let text = '-'; let badge = 'bg-secondary';
    if (status === 'online') { text = 'Online'; badge = 'bg-success'; }
    else if (status === 'offline') { text = 'Offline'; badge = 'bg-danger'; }
    else if (status === 'not_configured') { text = 'N/C'; badge = 'bg-warning'; }
    else if (status === 'error') { text = 'Erro'; badge = 'bg-danger'; }
    el.textContent = text;
    el.classList.add(badge);
  }

  async function fetchMessages() {
    try {
      const res = await fetch('/api/messages?limit=50');
      const data = await res.json();
      if (!data.success) return;
      const msgs = data.messages;
      if (!Array.isArray(msgs) || msgs.length === 0) {
        historyContainer.innerHTML = '<p class="text-muted text-center">Nenhuma mensagem ainda</p>';
        return;
      }
      historyContainer.innerHTML = msgs.map(m => {
        const badge = m.direction === 'in' ? 'primary' : (m.status === 'completed' ? 'success' : 'warning');
        const time = new Date(m.timestamp).toLocaleTimeString();
        const rt = m.response_time ? ` | Tempo: ${m.response_time.toFixed(2)}s` : '';
        const phone = m.phone ? ` | ${m.phone}` : '';
        return `
          <div class="message-item mb-2 p-2 border rounded">
            <div class="d-flex justify-content-between align-items-center">
              <span class="message-text">${escapeHtml(m.content || '')}</span>
              <span class="badge bg-${badge}">${m.direction === 'in' ? 'entrada' : 'saída'}</span>
            </div>
            <small class="text-muted">${time}${phone}${rt}</small>
          </div>`;
      }).join('');
    } catch (e) {
      console.error('Erro ao buscar mensagens', e);
    }
  }

  function renderConversations(list, stats) {
    convTotal.textContent = stats?.total ?? 0;
    convAgents.textContent = stats?.agents ?? 0;
    convChannels.textContent = stats?.channels ?? 0;
    if (!Array.isArray(list) || list.length === 0) {
      conversationsList.innerHTML = '<p class="text-muted text-center">Nenhuma conversa encontrada</p>';
      return;
    }
    conversationsList.innerHTML = list.map(c => {
      const statusBadge = c.status === 'resolved' ? 'success' : 'warning';
      const statusText = c.status === 'resolved' ? 'Resolvida' : 'Não Resolvida';
      const time = new Date(c.last_timestamp).toLocaleString();
      return `
        <div class="card mb-2">
          <div class="card-body d-flex align-items-center justify-content-between">
            <div>
              <div class="fw-semibold">${escapeHtml(c.phone)}</div>
              <div class="text-muted small">${escapeHtml(c.last_content || '')}</div>
              <div class="text-muted small"><i class="fa-solid fa-robot me-1"></i>${escapeHtml(c.agent)}</div>
            </div>
            <div class="text-end">
              <div class="small text-muted">${time}</div>
              <span class="badge bg-${statusBadge}">${statusText}</span>
            </div>
          </div>
        </div>`;
    }).join('');
  }

  async function fetchConversations() {
    const filter = currentConvFilter;
    const q = convSearch.value.trim();
    try {
      const res = await fetch(`/api/conversations?filter=${encodeURIComponent(filter)}&q=${encodeURIComponent(q)}`);
      const data = await res.json();
      if (data.success) {
        renderConversations(data.conversations, data.stats);
      }
    } catch (e) {
      console.error('Erro ao buscar conversas', e);
    }
  }

  function escapeHtml(str) {
    return (str || '').replace(/[&<>"']/g, s => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;','\'':'&#39;'}[s]));
  }

  async function testService(service) {
    const form = new FormData();
    form.append('service', service);
    const res = await fetch('/api/test-connection', { method: 'POST', body: form });
    return res.json();
  }

  refreshStatusBtn?.addEventListener('click', async () => {
    await testService('gpt_local');
    await testService('openai_api');
    await testService('clinicorp');
    await fetchStatus();
    await fetchMessages();
  });

  switchModelBtn?.addEventListener('click', async () => {
    const model = modelSelector.value;
    const form = new FormData();
    form.append('model', model);
    try {
      const res = await fetch('/api/switch-model', { method: 'POST', body: form });
      const data = await res.json();
      if (data.success) {
        currentModelBadge.textContent = data.current_model;
        showToast(`Modelo alterado para: ${data.current_model}`);
      } else {
        showToast(`Erro ao alternar: ${data.error}`);
      }
    } catch (e) {
      showToast('Falha ao alternar modelo');
    }
  });

  sendTestBtn?.addEventListener('click', async () => {
    const msg = testMessageInput.value.trim();
    if (!msg) return;
    const form = new FormData();
    form.append('message', msg);
    try {
      const res = await fetch('/api/send-test-message', { method: 'POST', body: form });
      const data = await res.json();
      if (data.success) {
        testResult.innerHTML = `<div class="alert alert-success">${data.response}</div>`;
      } else {
        testResult.innerHTML = `<div class="alert alert-danger">${data.error || 'Erro'}</div>`;
      }
      await fetchStatus();
      await fetchMessages();
      await fetchConversations();
    } catch (e) {
      testResult.innerHTML = `<div class="alert alert-danger">Falha ao enviar teste</div>`;
    }
  });

  convFilters.forEach(btn => btn.addEventListener('click', async () => {
    convFilters.forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    currentConvFilter = btn.dataset.filter;
    await fetchConversations();
  }));

  convSearch?.addEventListener('input', () => {
    // debounce simples
    clearTimeout(window.__convDebounce);
    window.__convDebounce = setTimeout(fetchConversations, 300);
  });

  function showToast(message) {
    const toastEl = document.getElementById('notificationToast');
    const toastBody = document.getElementById('toastMessage');
    toastBody.textContent = message;
    const toast = new bootstrap.Toast(toastEl);
    toast.show();
  }

  // Inicializa
  fetchStatus();
  fetchMessages();
  fetchConversations();
  // Atualização periódica
  setInterval(() => { fetchMessages(); fetchConversations(); }, 5000);
});

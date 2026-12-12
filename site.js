const form = document.getElementById('leadForm');
if (form?.hasAttribute('data-enabled') && window.isSecureContext && typeof crypto.randomUUID === 'function') {
  const ref = new URLSearchParams(location.search).get('utm_source')?.toLowerCase();
  const source = ['yandex', 'vk', 'max'].includes(ref) ? ref : ref ? 'other' : 'direct';
  document.addEventListener('click', event => {
    if (!event.target.closest('a[href^="https://max.ru/"], button[data-copy="+79673004422"]')) return;
    if (navigator.sendBeacon) {
      navigator.sendBeacon('/api/activity', new Blob([JSON.stringify({ source })], {
        type: 'application/json',
      }));
    }
  });
  const { name, phone, message, service, consent } = form.elements;
  const submit = form.querySelector('[type=submit]');
  const status = document.getElementById('formStatus');
  let previousPayload = '';
  let requestId = '';

  function showStatus(text, state = '') {
    status.hidden = !text;
    status.textContent = text;
    status.dataset.state = state;
  }

  document.getElementById('consultDialog').addEventListener('consultation:open', () => {
    if (!submit.disabled && status.dataset.state === 'success') showStatus('');
  });
  form.addEventListener('input', event => {
    event.target.setCustomValidity?.('');
    if (!submit.disabled) showStatus('');
  });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (submit.disabled) return;
    if (!name.value.trim()) {
      name.setCustomValidity('Введите ваше имя.');
      name.reportValidity();
      return;
    }
    const digits = phone.value.replace(/\D/g, '');
    if (digits.length < 10 || digits.length > 15 || !/^\+?[\d\s().-]+$/.test(phone.value.trim())) {
      phone.setCustomValidity('Введите телефон из 10–15 цифр.');
      phone.reportValidity();
      return;
    }

    const payload = {
      name: name.value.trim(),
      phone: phone.value.trim(),
      service: service.value,
      message: message.value.trim(),
      consent: consent.checked,
      consentVersion: form.dataset.consentVersion,
      source,
    };
    const snapshot = JSON.stringify(payload);
    if (snapshot !== previousPayload) {
      requestId = crypto.randomUUID();
      previousPayload = snapshot;
    }
    submit.disabled = true;
    form.setAttribute('aria-busy', 'true');
    showStatus('Отправляем заявку…');
    try {
      const response = await fetch(form.action, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...payload, id: requestId }),
        signal: AbortSignal.timeout(15000),
      });
      const result = await response.json();
      if (!response.ok || result.id !== requestId) {
        showStatus(result.error ?? 'Не удалось отправить заявку. Попробуйте ещё раз.', 'error');
        return;
      }
      if ([name.value.trim(), phone.value.trim(), service.value, message.value.trim(), consent.checked]
        .every((value, index) => value === [payload.name, payload.phone, payload.service, payload.message, payload.consent][index])) {
        form.reset();
      }
      previousPayload = '';
      showStatus('Заявка принята. Мы свяжемся с вами по указанному номеру.', 'success');
    } catch {
      showStatus('Не удалось подтвердить отправку. Данные в форме сохранены. Попробуйте ещё раз.', 'error');
    } finally {
      submit.disabled = false;
      form.removeAttribute('aria-busy');
    }
  });
  form.hidden = false;
}

const adminStatus = document.getElementById('adminStatus');
if (adminStatus) {
  document.querySelectorAll('button[data-action]').forEach(button => {
    button.addEventListener('click', async () => {
      const { id, action } = button.dataset;
      if (action === 'delete' && !window.confirm('Удалить эту заявку?')) return;
      button.disabled = true;
      adminStatus.textContent = 'Сохраняем…';
      try {
        const response = await fetch('/admin/lead', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ id, action }),
          signal: AbortSignal.timeout(15000),
        });
        if (!response.ok) throw new Error();
        location.reload();
      } catch {
        adminStatus.textContent = 'Не удалось сохранить изменение. Попробуйте ещё раз.';
        button.disabled = false;
      }
    });
  });
}

const copyServiceDraft = document.querySelector('[data-service-draft]');
if (copyServiceDraft) {
  const draftField = document.getElementById('serviceDraft');
  const draftFeedback = document.getElementById('serviceDraftStatus');
  copyServiceDraft.hidden = false;
  copyServiceDraft.addEventListener('click', async () => {
    if (!draftField.value.trim()) {
      draftFeedback.textContent = 'Добавьте текст сообщения.';
      draftField.focus();
      return;
    }
    try {
      await navigator.clipboard.writeText(draftField.value.trim());
      draftFeedback.textContent = 'Сообщение скопировано.';
    } catch {
      draftField.focus();
      draftField.select();
      draftFeedback.textContent = 'Текст выделен. Скопируйте его с клавиатуры или через меню телефона.';
    }
  });
}

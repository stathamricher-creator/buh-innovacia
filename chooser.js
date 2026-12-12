(() => {
  'use strict';

  const recommendations = {
    restore: {
      title: 'Восстановление бухучёта',
      summary: 'Подходит, если в учёте за прошлые периоды есть пробелы, часть документов потерялась или расчёты требуют сверки.',
      anchor: './vosstanovlenie-ucheta.html',
      points: ['За какой период нужно восстановить учёт', 'Какие данные или документы уже есть'],
      draft: 'Здравствуйте! Хочу обсудить восстановление бухучёта. Период, за который нужна помощь: …',
    },
    acc: {
      title: 'Бухгалтерское обслуживание',
      summary: 'Подходит для регулярной работы с первичными документами, платежами, зарплатой и отчётностью.',
      anchor: './buhgalterskoe-obsluzhivanie.html',
      points: ['ИП или ООО и чем занимается бизнес', 'Что нужно передать на обслуживание'],
      draft: 'Здравствуйте! Интересует бухгалтерское обслуживание. У меня ИП или ООО, нужна помощь с …',
    },
    hr: {
      title: 'Кадровое обслуживание',
      summary: 'Подходит, если нужно оформить сотрудников, подготовить договоры или наладить кадровое делопроизводство.',
      anchor: './kadrovoe-obsluzhivanie.html',
      points: ['Сколько сотрудников нужно сопровождать', 'Какая кадровая задача сейчас самая срочная'],
      draft: 'Здравствуйте! Нужна помощь с кадровыми документами. Хочу обсудить …',
    },
    management: {
      title: 'Управленческий учёт',
      summary: 'Подходит, если нужно увидеть прибыль по направлениям, спланировать бюджет или избежать кассовых разрывов.',
      anchor: './upravlencheskiy-uchet.html',
      points: ['Какие показатели важно видеть регулярно', 'Что сейчас используете для учёта и планирования'],
      draft: 'Здравствуйте! Хочу обсудить управленческий учёт. Сейчас главная задача — …',
    },
    reg: {
      title: 'Регистрация ООО и ИП',
      summary: 'Подходит, если вы открываете бизнес и хотите обсудить форму, налогообложение и регистрационные документы.',
      anchor: './registraciya-ooo-ip.html',
      points: ['Что планируете открыть и чем заниматься', 'Есть ли уже выбранная форма: ИП или ООО'],
      draft: 'Здравствуйте! Нужна помощь с регистрацией бизнеса. Планирую заниматься …',
    },
    other: {
      title: 'Консультация',
      summary: 'Расскажите, что сейчас мешает в работе. По описанию задачи будет проще определить, какая помощь нужна.',
      anchor: '#faq',
      points: ['От чьего лица обращаетесь', 'Какой вопрос хочется решить в первую очередь'],
      draft: 'Здравствуйте! Хочу обсудить, какая помощь с учётом нужна моему бизнесу. Моя задача — …',
    },
  };
  const chooser = document.getElementById('choose-service');
  const options = document.getElementById('chooseOptions');
  const title = document.getElementById('recommendationTitle');
  const summary = document.getElementById('recommendationSummary');
  const actions = document.getElementById('recommendationActions');
  const checklist = document.getElementById('recommendationPrep');
  const points = document.getElementById('recommendationPoints');
  const link = document.getElementById('recommendationLink');
  const consult = document.getElementById('recommendationConsult');

  const artwork = document.getElementById('recommendationArt');
  const defaultArtwork = artwork.src;
  function updateRecommendation() {
    const key = options.querySelector('input:checked')?.value;
    if (!Object.hasOwn(recommendations, key)) return;
    const recommendation = recommendations[key];
    const model = document.getElementById('work-' + key)?.querySelector('.work-visual img');
    artwork.src = model?.src || defaultArtwork;
    title.textContent = recommendation.title;
    summary.textContent = recommendation.summary;
    link.href = recommendation.anchor;
    link.textContent = key === 'other' ? 'Частые вопросы' : 'Подробнее об услуге';
    consult.dataset.service = key;
    points.replaceChildren(...recommendation.points.map(point => {
      const item = document.createElement('li');
      item.textContent = point;
      return item;
    }));
    if (result?.classList && !document.documentElement.classList.contains('economy')) {
      result.classList.remove('filling');
      requestAnimationFrame(() => result.classList.add('filling'));
    }
    const copyFeedback = document.getElementById('copyRecommendationStatus');
    if (copyFeedback) copyFeedback.textContent = '';
    checklist.hidden = false;
    actions.hidden = false;
  }

  options.addEventListener('change', updateRecommendation);
  window.addEventListener('pageshow', updateRecommendation);
  chooser.hidden = false;
  options.hidden = false;
  const result = document.getElementById('chooserResult');
  if (result) result.hidden = false;
  const copyRecommendation = document.getElementById('copyRecommendation');
  copyRecommendation?.addEventListener('click', async () => {
    const key = options.querySelector('input:checked')?.value;
    if (!Object.hasOwn(recommendations, key)) return;
    const feedback = document.getElementById('copyRecommendationStatus');
    try {
      await navigator.clipboard.writeText(recommendations[key].draft);
      feedback.textContent = 'Черновик скопирован.';
    } catch {
      consult.click();
      document.getElementById('consultMessage').open = true;
      const draftField = document.getElementById('consultDraft');
      draftField.focus();
      draftField.select();
    }
  });
  document.getElementById('chooseServiceLink').hidden = false;
  updateRecommendation();
  if (location.hash === '#choose-service') chooser.scrollIntoView();

  const dialog = document.getElementById('consultDialog');
  const prep = document.getElementById('consultMessage');
  const draft = document.getElementById('consultDraft');
  const copy = document.getElementById('copyConsultDraft');
  const status = document.getElementById('consultDraftStatus');
  let selected = '';

  function updateDraft(key) {
    if (key === selected || (key !== 'feedback' && !Object.hasOwn(recommendations, key))) return;
    const wasFeedback = selected === 'feedback';
    selected = key;
    draft.value = key === 'feedback'
      ? 'Здравствуйте! Хочу поделиться отзывом о БУХ-ИННОВАЦИИ. Я обращался за … В работе мне запомнилось …'
      : recommendations[key].draft;
    if (key === 'feedback' || wasFeedback) prep.open = key === 'feedback';
    status.textContent = '';
  }
  dialog.addEventListener('consultation:open', event => {
    updateDraft(event.detail.service);
    prep.hidden = false;
  });
  const serviceSelect = document.getElementById('leadForm').elements.service;
  serviceSelect.addEventListener('change', () => {
    const context = document.getElementById('modalContext');
    context.textContent = serviceSelect.value === 'other'
      ? 'Расскажите, какая бухгалтерская задача стоит перед вами.'
      : serviceSelect.selectedOptions[0].textContent;
    updateDraft(serviceSelect.value);
  });
  draft.addEventListener('input', () => { status.textContent = ''; });
  copy.addEventListener('click', async () => {
    const message = draft.value.trim();
    if (!message) {
      status.textContent = 'Добавьте текст сообщения.';
      draft.focus();
      return;
    }
    try {
      await navigator.clipboard.writeText(message);
      status.textContent = 'Сообщение скопировано. Вставьте его в чате MAX.';
    } catch {
      draft.focus();
      draft.select();
      status.textContent = 'Текст выделен. Скопируйте его с клавиатуры или через меню телефона.';
    }
  });
})();

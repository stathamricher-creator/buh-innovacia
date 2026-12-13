(() => {
  'use strict';

  const recommendations = {
    restore: {
      title: 'Восстановление бухучёта',
      summary: 'Подходит, если в учёте за прошлые периоды есть пробелы, часть документов потерялась или расчёты требуют сверки.',
      anchor: './vosstanovlenie-ucheta.html',
      draft: 'Здравствуйте! Хочу обсудить восстановление бухучёта. Подскажите, с чего начать?',
    },
    acc: {
      title: 'Бухгалтерское обслуживание',
      summary: 'Подходит для регулярной работы с первичными документами, платежами, зарплатой и отчётностью.',
      anchor: './buhgalterskoe-obsluzhivanie.html',
      draft: 'Здравствуйте! Интересует бухгалтерское обслуживание. Подскажите, что входит в обслуживание?',
    },
    hr: {
      title: 'Кадровое обслуживание',
      summary: 'Подходит, если нужно оформить сотрудников, подготовить договоры или наладить кадровое делопроизводство.',
      anchor: './kadrovoe-obsluzhivanie.html',
      draft: 'Здравствуйте! Нужна помощь с кадровыми документами. Как можно обсудить детали?',
    },
    management: {
      title: 'Управленческий учёт',
      summary: 'Подходит, если нужно увидеть прибыль по направлениям, спланировать бюджет или избежать кассовых разрывов.',
      anchor: './upravlencheskiy-uchet.html',
      draft: 'Здравствуйте! Хочу обсудить управленческий учёт. Как подготовиться к первому разговору?',
    },
    reg: {
      title: 'Регистрация ООО и ИП',
      summary: 'Подходит, если вы открываете бизнес и хотите обсудить форму, налогообложение и регистрационные документы.',
      anchor: './registraciya-ooo-ip.html',
      draft: 'Здравствуйте! Нужна помощь с регистрацией бизнеса. Что нужно подготовить для регистрации?',
    },
    other: {
      title: 'Консультация',
      summary: 'Расскажите, что сейчас мешает в работе. По описанию задачи будет проще определить, какая помощь нужна.',
      anchor: '#faq',
      draft: 'Здравствуйте! Хочу обсудить, какая помощь с учётом нужна моему бизнесу. Подскажите, с чего начать?',
    },
  };
  const $ = id => document.getElementById(id);
  const business = [
    ['ip', 'ИП', 'Я ИП.'],
    ['ooo', 'ООО', 'Обращаюсь от ООО.'],
    ['start', 'Бизнес ещё не зарегистрирован', 'Планирую открыть бизнес.'],
  ];
  const tasks = [
    ['acc', 'Передать текущий учёт и отчётность'],
    ['hr', 'Оформить сотрудников или кадровые документы'],
    ['management', 'Разобраться с прибылью и платежами'],
    ['restore', 'Проверить или восстановить прошлые периоды'],
    ['reg', 'Зарегистрировать ИП или ООО'],
    ['other', 'Пока не знаю, с чего начать'],
  ];
  // Each branch asks for one concrete detail. Nothing from this form leaves the page.
  const followup = {
    acc: ['Что хотите передать?', [
      'Хочу передать ведение учёта и сдачу отчётности.',
      'Нужна помощь с первичными документами и банком.',
      'Хочу обсудить расчёт зарплаты и налогов.',
      'Нужна помощь со сверками и запросами по учёту.',
    ]],
    hr: ['Какой кадровый вопрос нужно решить?', [
      'Нужно оформить приём, перевод или увольнение сотрудника.',
      'Нужно проверить трудовые договоры и локальные документы.',
      'Хочу обсудить документы и сроки по иностранным сотрудникам.',
      'Нужно восстановить кадровое делопроизводство.',
    ]],
    management: ['Что важно увидеть в цифрах?', [
      'Хочу понять прибыль и рентабельность по направлениям.',
      'Нужен платёжный календарь для контроля кассовых разрывов.',
      'Хочу наладить бюджетирование и сравнивать план с фактом.',
    ]],
    restore: ['Что произошло с учётом?', [
      'Учёт вёлся с перерывами, нужно проверить прошлые периоды.',
      'Часть первичных документов потерялась, нужна помощь с восстановлением.',
      'Не сходятся расчёты, нужно найти причину расхождений.',
    ]],
    reg: ['На каком этапе регистрация?', [
      'Нужна помощь с выбором между ИП и ООО.',
      'Хочу зарегистрировать ИП и подобрать налоговый режим.',
      'Нужна помощь с подбором ОКВЭД и регистрацией ООО.',
    ]],
    other: ['Какой результат сейчас важнее?', [
      'Хочу наладить учёт и сдачу отчётности.',
      'Нужно привести в порядок документы сотрудников.',
      'Хочу разобраться, куда уходят деньги.',
      'Нужно понять, что осталось незакрытым за прошлые периоды.',
      'Хочу подготовить документы для открытия бизнеса.',
      'Хочу описать ситуацию и вместе определить, какая помощь нужна.',
    ]],
  };
  function recommendationFor([who, task, choice]) {
    const intro = business.find(([key]) => key === who)[2];
    const key = task === 'other' ? tasks[choice][0] : task;
    const topic = followup[task][1][choice];
    return { key, text: 'Здравствуйте! ' + intro + ' ' + topic + ' Подскажите, что подготовить для консультации?' };
  }

  let step = 0;
  let previousStep = 0;
  let answers = [];
  let previousPath = '';
  const message = $('message');
  const box = $('chooseOptions').querySelector('.options');
  const result = $('chooserResult');
  const consult = $('recommendationConsult');
  const copyStatus = $('copyRecommendationStatus');
  const numberOfSteps = 3;

  function question() {
    if (step === 0) return ['Какая у вас форма бизнеса?', business];
    if (step === 1) {
      const options = answers[0] === 'start'
        ? ['reg', 'acc', 'hr', 'management', 'other'].map(key => tasks.find(([id]) => id === key))
        : tasks;
      return ['С чем нужна помощь?', options];
    }
    const [title, options] = followup[answers[1]];
    return [title, options.map((label, index) => [String(index), label])];
  }
  function focusStep(node) {
    node.focus({preventScroll:true});
    const rect = node.getBoundingClientRect();
    if (rect.top < 120 || rect.top > innerHeight / 3) $('quiz').scrollIntoView({block:'start'});
  }
  function showStep(moveFocus = true) {
    $('quiz').dataset.direction=step<previousStep?'back':'forward';
    previousStep=step;
    result.hidden = true;
    $('questionPage').hidden = false;
    const [title, options] = question();
    $('stepCount').textContent = 'Вопрос ' + (step + 1) + ' из ' + numberOfSteps;
    $('promptTitle').textContent = title;
    $('promptTitle').setAttribute('aria-describedby', 'stepCount');
    document.querySelectorAll('.progress i').forEach((el, i) => el.classList.toggle('current', i <= step));
    box.replaceChildren(...options.map(([value, text]) => {
      const label = document.createElement('label');
      const radio = document.createElement('input');
      radio.type = 'radio';
      radio.name = 'answer';
      radio.value = value;
      radio.required = true;
      radio.checked = answers[step] === value;
      label.append(radio, text);
      return label;
    }));
    $('quizBack').hidden = !step;
    $('quizNext').textContent = step === 2 ? 'Показать результат' : 'Далее';
    if (moveFocus) focusStep($('promptTitle'));
  }

  function showResult() {
    previousStep=numberOfSteps;
    $('quiz').dataset.direction='forward';
    const { key, text } = recommendationFor(answers);
    const item = recommendations[key];
    $('questionPage').hidden = true;
    result.hidden = false;
    $('recommendationTitle').textContent = item.title;
    $('recommendationSummary').textContent = item.summary;
    $('recommendationLink').href = item.anchor;
    $('recommendationLink').textContent = key === 'other' ? 'Частые вопросы' : 'Подробнее об услуге';
    consult.dataset.service = key;
    const path = answers.join('/');
    if (path !== previousPath) message.value = text;
    previousPath = path;
    copyStatus.textContent = '';
    focusStep($('recommendationTitle'));
  }
  $('questions').addEventListener('submit', event => {
    event.preventDefault();
    const radio = box.querySelector('input:checked');
    if (!radio) return;
    if (answers[step] !== radio.value) answers.splice(step, answers.length, radio.value);
    if (++step === numberOfSteps) showResult();
    else showStep();
  });
  function goBack() {
    if(step<=0)return;
    const current = box.querySelector('input:checked');
    if (step < numberOfSteps && current && current.value !== answers[step]) {
      answers.splice(step, answers.length, current.value);
    }
    step--;
    showStep();
  }
  $('quizBack').addEventListener('click', goBack);
  $('editAnswers').addEventListener('click', goBack);
  $('restart').addEventListener('click', () => {
    step = 0;
    answers = [];
    previousPath = message.value = '';
    showStep();
  });
  showStep(false);
  $('quiz').hidden = false;
  message.addEventListener('input', () => {copyStatus.textContent = '';});
  $('copyRecommendation').addEventListener('click', async () => {
    if (!message.value.trim()) {
      copyStatus.textContent = 'Добавьте текст сообщения.';
      message.focus();
      return;
    }
    try {
      await navigator.clipboard.writeText(message.value.trim());
      copyStatus.textContent = 'Текст скопирован. Найдите нас в MAX по номеру +7 967 300-44-22 и вставьте сообщение.';
    } catch {
      message.focus();
      message.select();
      copyStatus.textContent = 'Текст выделен. Скопируйте его с клавиатуры или через меню телефона.';
    }
  });
  if (location.hash === '#choose-service') $('choose-service').scrollIntoView();

  const dialog = document.getElementById('consultDialog');
  const prep = document.getElementById('consultMessage');
  const draft = document.getElementById('consultDraft');
  const copy = document.getElementById('copyConsultDraft');
  const status = document.getElementById('consultDraftStatus');
  let selected = '';

  function updateDraft(key) {
    if (key === selected || (key !== 'feedback' && !Object.hasOwn(recommendations, key))) return;
    const wasFeedback = selected === 'feedback' || selected === 'quiz';
    selected = key;
    draft.value = key === 'feedback'
      ? 'Здравствуйте! Хочу поделиться отзывом о БУХ-ИННОВАЦИИ. Подскажите, куда его можно отправить?'
      : recommendations[key].draft;
    if (key === 'feedback' || wasFeedback) prep.open = key === 'feedback';
    status.textContent = '';
  }
  dialog.addEventListener('consultation:open', event => {
    if (event.detail.fromQuiz) {
      selected = 'quiz';
      draft.value = message.value;
      status.textContent = '';
      prep.open = true;
    } else updateDraft(event.detail.service);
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
  draft.addEventListener('input', () => {
    status.textContent = '';
    if (selected === 'quiz') {
      message.value = draft.value;
      copyStatus.textContent = '';
    }
  });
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

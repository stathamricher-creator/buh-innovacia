export const escapeHtml = value => String(value).replace(/[&<>"']/g, char => ({
  '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
})[char]);

function layout(title, content, script = '') {
  return `<!doctype html>
<html lang="ru" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${title} — БУХ-ИННОВАЦИЯ</title>
  <link rel="stylesheet" href="/pages.css">
  <script>try { const t = localStorage.getItem('buh-theme'); document.documentElement.dataset.theme = t === 'dark' || (!t && matchMedia('(prefers-color-scheme: dark)').matches) ? 'dark' : 'light'; } catch {}</script>
  ${script}
</head>
<body>
  <header class="bar glass"><a href="/">БУХ-ИННОВАЦИЯ</a><a href="/">На главную</a></header>
  <main class="glass page">
    <h1>${title}</h1>
    ${content}
  </main>
</body>
</html>`;
}

export function renderLegal(path, { address, email, retentionDays, version, production, leadsEnabled, staticSite = false }) {
  const title = path === '/privacy'
    ? 'Политика обработки персональных данных'
    : 'Согласие на обработку персональных данных';
  const notice = staticSite || leadsEnabled === false
    ? '<p class="notice">На этой версии сайта консультации доступны через MAX. Приём заявок через форму и счётчики обращений здесь отключены.</p>'
    : production ? '' : '<p class="notice">Черновик для согласования с оператором.</p>';
  const safeEmail = escapeHtml(email);
  const contact = email ? `<a href="mailto:${safeEmail}">${safeEmail}</a>` : '[email для обращений]';
  const operator = `ООО «БУХ-ИННОВАЦИЯ», ИНН 2311366770, КПП 231101001. Адрес: ${address ? escapeHtml(address) : '[юридический адрес]'}. Почта для обращений: ${contact}.`;
  const content = path === '/privacy' ? `
    <h2>Оператор</h2>
    <p>${operator}</p>
    <h2>Какие данные и зачем мы обрабатываем</h2>
    <p>Если вы заполняете форму консультации, мы обрабатываем ваше имя, телефон, выбранную услугу и описание задачи, если вы его указали. Для учёта обращения сохраняем его номер и время поступления, статус и версию согласия. Цель обработки — рассмотреть ваше обращение и связаться с вами по нему. Основание для обработки через форму — ваше согласие.</p>
    <p>Для ограничения количества запросов сайт кратковременно обрабатывает IP-адрес в оперативной памяти. Настройка цвета сайта сохраняется в браузере. Для оценки работы сайта оператор считает переходы к MAX, клики по кнопке копирования номера и принятые заявки по общим категориям источников. В этих счётчиках хранятся только дата, категория, действие и количество, без телефона, имени, IP-адреса или идентификатора заявки. При переходе в MAX действуют правила этого сервиса. Форма сайта передаёт заявку в систему оператора.</p>
    <h2>Как мы работаем с данными</h2>
    <p>Оператор собирает, записывает, систематизирует, хранит, уточняет, извлекает, использует, блокирует, удаляет и уничтожает данные. Обработка ведётся с использованием средств автоматизации. Доступ к заявкам предоставляется уполномоченным сотрудникам для работы с обращениями. Для сбора, записи, систематизации, накопления, хранения, уточнения и извлечения данных граждан РФ используются базы данных на территории РФ.</p>
    <p>Оператор ограничивает доступ к заявкам, использует защищённое соединение и удаляет заявки из рабочей базы по истечении срока хранения. Передача данных допускается уполномоченным органам в предусмотренных законом случаях. Публикация данных, рекламные рассылки и трансграничная передача в рамках формы не предусмотрены.</p>
    <h2>Срок хранения</h2>
    <p>Данные хранятся до достижения цели обработки, в пределах ${retentionDays} календарных дней со дня обращения. При отзыве согласия оператор прекращает основанную на нём обработку и уничтожает данные в предусмотренные законом сроки, если для дальнейшей обработки отсутствует иное законное основание.</p>
    <h2>Права и обращения</h2>
    <p>Вы вправе запросить сведения об обработке ваших данных, потребовать их уточнения, блокирования или уничтожения в предусмотренных законом случаях, отозвать согласие и обжаловать действия оператора в Роскомнадзоре или суде. Пишите на ${contact} или направьте обращение по адресу оператора. Укажите сведения, по которым оператор сможет найти вашу заявку и ответить вам.</p>
    <p><a href="./consent.html">Согласие на обработку персональных данных</a></p>` : `
    <p>Отправляя форму с отмеченным полем согласия, я свободно и в своём интересе даю согласие следующему оператору.</p>
    <p>${operator}</p>
    <p>Цель — рассмотрение моего обращения за консультацией и связь со мной по этому обращению.</p>
    <p>Согласие распространяется на имя, телефон, выбранную услугу, описание задачи, если оно указано, а также номер и время поступления заявки, статус и версию согласия.</p>
    <p>Разрешаю сбор, запись, систематизацию, накопление, хранение, уточнение, извлечение, использование, блокирование, удаление и уничтожение указанных данных с использованием средств автоматизации. Согласие действует до достижения цели обработки, в пределах ${retentionDays} календарных дней со дня отправки заявки.</p>
    <p>Отозвать согласие можно письмом на ${contact} или обращением по адресу оператора. Дальнейшая обработка после отзыва возможна на иных основаниях, установленных законом.</p>
    <p><a href="./privacy.html">Политика обработки персональных данных</a></p>`;
  const page = layout(title, `${notice}<p class="version">Редакция ${version}</p>${content}`);
  return staticSite
    ? page.replaceAll('href="/"', 'href="./"').replace('href="/pages.css"', 'href="./pages.css"')
    : page;
}

export function renderAdmin({ leads, services, page, pages, activity, filter, count, newCount }) {
  const selectOptions = (options, selected) => Object.entries(options)
    .map(([value, name]) => `<option value="${escapeHtml(value)}"${value === selected ? ' selected' : ''}>${escapeHtml(name)}</option>`).join('');
  const pageUrl = next => {
    const params = new URLSearchParams({ page: String(next) });
    if (filter.status) params.set('status', filter.status);
    if (filter.service) params.set('service', filter.service);
    return '?' + escapeHtml(params.toString());
  };
  const sourceNames = { direct: 'Без метки', yandex: 'Яндекс', vk: 'VK', max: 'MAX', other: 'Другой источник' };
  const totals = activity.map(({ source, event, count }) => `<li>${sourceNames[source]} · ${event === 'lead' ? 'Заявки' : 'Клики по контактам MAX'} · ${count}</li>`).join('');
  const cards = leads.map(lead => {
    const id = escapeHtml(lead.id);
    const date = new Intl.DateTimeFormat('ru-RU', {
      dateStyle: 'medium', timeStyle: 'short', timeZone: 'Europe/Moscow',
    }).format(lead.received_at);
    const pending = lead.status === 'new';
    const dial = lead.phone.trim().replace(/[^+\d]/g, '');
    const phone = escapeHtml(lead.phone);
    const contact = /^\+?\d{10,15}$/.test(dial) ? `<a href="tel:${dial}">${phone}</a>` : phone;
    return `<article class="lead">
      <h2>${escapeHtml(services[lead.service] ?? services.other)}</h2>
      <p>${date} МСК · <span class="lead-status${pending ? ' lead-status-new' : ''}">${pending ? 'Новая' : 'Обработана'}</span></p>
      <p><strong>${escapeHtml(lead.name)}</strong> · ${contact}</p>
      ${lead.message ? `<p class="message">${escapeHtml(lead.message)}</p>` : ''}
      <p class="version">Заявка ${id} · Согласие ${escapeHtml(lead.consent_version)}</p>
      <div class="actions">
        <button data-id="${id}" data-action="${pending ? 'process' : 'reopen'}">${pending ? 'Отметить обработанной' : 'Вернуть в новые'}</button>
        <button data-id="${id}" data-action="delete">Удалить</button>
      </div>
    </article>`;
  }).join('');
  return layout('Заявки на консультацию', `
    <form class="admin-filter" action="/admin" method="get" aria-label="Фильтры заявок">
      <label>Статус<select name="status">${selectOptions({ '': 'Все статусы', new: 'Новые', processed: 'Обработанные' }, filter.status)}</select></label>
      <label>Услуга<select name="service">${selectOptions({ '': 'Все услуги', ...services }, filter.service)}</select></label>
      <div class="actions"><button type="submit">Показать</button><a href="/admin">Сбросить</a></div>
    </form>
    <p class="version">Новых заявок всего: ${newCount}. Найдено по фильтрам: ${count}.</p>
    <details>
      <summary>Обращения за последние 30 дней</summary>
      ${totals ? `<ul>${totals}</ul>` : '<p>Данных пока нет.</p>'}
    </details>
    <p id="adminStatus" role="status"></p>
    ${cards || '<p>Подходящих заявок пока нет.</p>'}
    ${pages > 1 ? `<nav class="actions" aria-label="Страницы заявок">
      ${page > 1 ? `<a href="${pageUrl(page - 1)}">Назад</a>` : ''}
      <span>${page} из ${pages}</span>
      ${page < pages ? `<a href="${pageUrl(page + 1)}">Вперёд</a>` : ''}
    </nav>` : ''}
  `, '<script src="/site.js" defer></script>');
}

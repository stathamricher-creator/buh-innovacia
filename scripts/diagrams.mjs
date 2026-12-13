// Coordinates are in the same 420×154 page grid on home and service pages.
const diagrams = {
  acc: {
    title: 'Сверка с банком',
    desc: 'Два акта сверены с поступлениями. Для третьего акта платёж пока не найден.',
    content: `
      <text x="12" y="21">Документ</text><text x="286" y="21">Выписка</text>
      <path d="M12 32H408" class="rule"/>
      <rect class="diagram-row" x="6" y="39" width="408" height="32" rx="7"/><rect class="diagram-row" x="6" y="78" width="408" height="32" rx="7"/><path d="M107 53H260M107 92H260" class="ink"/>
      <path d="M107 131H260" class="ink dash"/><rect class="diagram-pending" x="280" y="115" width="128" height="30" rx="6"/>
      <g class="data">
        <text x="12" y="60">Акт №1</text><text x="278" y="60">12 000 ₽</text>
        <text x="12" y="99">Акт №2</text><text x="278" y="99">36 000 ₽</text>
        <text x="12" y="138">Акт №3</text><text x="286" y="138" class="diagram-pending-text">Проверить</text>
      </g>
      <g class="diagram-ok"><circle cx="397" cy="55" r="11"/><circle cx="397" cy="94" r="11"/></g><g class="pen diagram-check"><path d="m391 55 4 4 8-8m-12 47 4 4 8-8"/></g>`,
  },
  management: {
    title: 'Платёжный календарь',
    desc: 'Остаток на 10 июня составляет 30 000 ₽. Платёж 45 000 ₽ создаёт разрыв 15 000 ₽. Поступление 35 000 ₽ закрывает его.',
    content: `
      <text x="6" y="19">Остаток, тыс. ₽</text>
      <rect class="diagram-gap-zone" x="10" y="80" width="400" height="57" rx="4"/><path d="M10 80H410" class="rule dash"/><text x="8" y="73">0</text>
      <path d="M65 39.5L211 100.25L350 53" class="pen"/>
      <g class="diagram-ok"><circle cx="65" cy="39.5" r="6"/><circle cx="350" cy="53" r="6"/></g><circle class="diagram-deficit" cx="211" cy="100.25" r="6"/>
      <g class="data"><text x="80" y="40">+30</text><text x="322" y="34">+20</text>
        <rect class="diagram-pending" x="225" y="111" width="147" height="25" rx="6"/><text x="232" y="129" class="diagram-pending-text">−15 · разрыв</text>
      </g>
      <g text-anchor="middle"><text x="65" y="146">10 июня</text><text x="211" y="146">11 июня</text><text x="350" y="146">12 июня</text></g>`,
  },
  hr: {
    title: 'Кадровые события',
    desc: 'При приёме готовим договор, к отпуску уточняем даты, при переводе оформляем изменения.',
    content: `
      <path class="ink" d="M68 74H355"/><g class="diagram-row"><circle cx="68" cy="74" r="20"/><circle cx="210" cy="74" r="20"/><circle cx="355" cy="74" r="20"/></g>
      <g class="diagram-ok"><circle cx="68" cy="74" r="13"/><circle cx="210" cy="74" r="13"/><circle cx="355" cy="74" r="13"/></g><g class="pen diagram-check"><path d="M62 74l4 4 8-8M204 74l4 4 8-8M349 74l4 4 8-8"/></g>
      <g text-anchor="middle">
        <g class="data"><text x="68" y="36">Приём</text><text x="210" y="36">Отпуск</text><text x="355" y="36">Перевод</text></g>
        <text x="68" y="123">Договор</text><text x="210" y="123">Даты</text><text x="355" y="123">Изменения</text>
      </g>`,
  },
  restore: {
    title: 'Проверка по периодам',
    desc: 'В мае не хватает акта, а в июне выписки. Видно, какие документы нужно восстановить.',
    content: `
      <path class="rule" d="M12 38H407M12 91H407M12 146H407M134 9V146M224 9V146M316 9V146"/>
      <g text-anchor="middle"><text x="178" y="26">Апрель</text><text x="269" y="26">Май</text><text x="362" y="26">Июнь</text></g>
      <g class="data"><text x="12" y="70">Акт</text><text x="12" y="125">Выписка</text></g>
      <g class="diagram-ok"><circle cx="178" cy="65" r="14"/><circle cx="362" cy="65" r="14"/><circle cx="178" cy="119" r="14"/><circle cx="269" cy="119" r="14"/></g><path class="pen diagram-check" d="M171 65l5 5 10-10M355 65l5 5 10-10M171 119l5 5 10-10M262 119l5 5 10-10"/>
      <g class="diagram-pending"><rect x="236" y="49" width="66" height="30" rx="6"/><rect x="329" y="105" width="66" height="30" rx="6"/></g>
      <g class="diagram-pending-text"><text x="251" y="70">Нет</text><text x="344" y="126">Нет</text></g>`,
  },
  reg: {
    title: 'Подготовка к регистрации',
    desc: 'Выбираем ИП или ООО, затем коды ОКВЭД и налоги. Собираем документы для подачи.',
    content: `
      <rect class="diagram-row" x="144" y="46" width="124" height="62" rx="9"/><g class="ink"><rect x="6" y="15" width="77" height="44" rx="7"/><rect x="6" y="95" width="77" height="44" rx="7"/>
      <path d="M83 37H112V117H83M112 77H143m-8-7 8 7-8 7M268 77H308m-8-7 8 7-8 7"/>
      <path d="M324 29h58l23 24v72h-81zm58 0v24h23M338 68h50M338 81h32"/></g>
      <g class="data" text-anchor="middle"><text x="44" y="44">ИП</text><text x="44" y="124">ООО</text>
      <text x="206" y="71">ОКВЭД</text><text x="206" y="95">и налоги</text></g>
      <path class="pen" d="m364 106 9 8 20-23"/>`,
  },
};
export function diagram(key) {
  const { title, desc, content } = diagrams[key];
  return `<figure class="scheme">
        <figcaption>${title}<span class="sample">Пример</span></figcaption>
        <svg viewBox="0 0 420 154" role="img" aria-label="${desc}">${content}
        </svg>
        <p>${desc}</p>
      </figure>`;
}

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

// Optical 3.1 — one visible cinematic scene, one owner, deterministic cleanup.
// The original still is always present; four native H264 scenes use browser decoding.
(()=>{
 const wrap=document.querySelector('[data-oi-service-motion]');
 if(!wrap)return;
 const stage=wrap.closest('.object-stage'),picture=wrap.querySelector('picture'),poster=picture.querySelector('img');
 const replay=stage.querySelector('[data-service-replay]'),template=wrap.querySelector('template');
 const root=document.documentElement,reduce=matchMedia('(prefers-reduced-motion: reduce)'),forced=matchMedia('(forced-colors: active)'),mobile=matchMedia('(max-width:480px)');
 let visible=false,ready=false,attempted=false,active=null,settled=null,token=0,timer=0,frameId=0,theme=root.dataset.theme,band=mobile.matches;
 const still=()=>reduce.matches||forced.matches||root.classList.contains('economy')||navigator.connection?.saveData===true;
 const allowed=()=>ready&&visible&&!document.hidden&&!still();
 function label(state){
  if(wrap.dataset.cinemaState!==state)wrap.dataset.cinemaState=state;
  const hide=still()||!ready;
  if(replay.hidden!==hide)replay.hidden=hide;
  const running=state==='loading'||state==='playing';
  const accessible=running?'Остановить сцену':'Воспроизвести сцену';
  const caption=running?'Остановить':'Повторить сцену',span=replay.querySelector('span');
  if(replay.getAttribute('aria-label')!==accessible)replay.setAttribute('aria-label',accessible);
  if(span.textContent!==caption)span.textContent=caption;
  if(replay.classList.contains('is-playing')!==running)replay.classList.toggle('is-playing',running);
 }
 function release(settle=false,state='poster'){
  ++token;clearTimeout(timer);
  if(active){
   if(active instanceof HTMLVideoElement){
    if(frameId&&active.cancelVideoFrameCallback)active.cancelVideoFrameCallback(frameId);
    frameId=0;active.pause();active.removeAttribute('src');active.load();
   }else active.removeAttribute('src');
   active.remove();active=null;
  }
  if(!settle||!settled?.complete||!settled.naturalWidth){settled?.remove();settled=null}
  label(settled?'settled':state);
 }
 function play(){
  if(!allowed()||active)return;
  attempted=true;release();delete wrap.dataset.presentedTime;const id=++token;
  if(template){
   const film=template.content.querySelector('video').cloneNode(true);
   const dark=root.dataset.theme==='dark';
   const src=mobile.matches?(dark?film.dataset.mobileDarkMp4:film.dataset.mobileMp4):(dark?film.dataset.darkMp4:film.dataset.mp4);
   if(!src||!film.canPlayType('video/mp4')){label('unsupported');return}
   film.muted=true;film.defaultMuted=true;film.playsInline=true;film.preload='auto';
   active=film;
   settled=new Image();settled.className='oi-motion-art oi-cinema-still';settled.alt='';settled.width=settled.height=896;settled.decoding='async';
   wrap.append(settled,film);settled.src=film.dataset.motionPoster;
   label('loading');
   let lastPresented=-1,completionQueued=false;
   const complete=()=>{
    if(id!==token||active!==film||completionQueued)return;
    completionQueued=true;
    // Do not turn a stalled film into a successful completion. Only a genuine
    // ended event or a presented final frame at the decoded duration qualifies.
    requestAnimationFrame(()=>requestAnimationFrame(()=>{if(id===token&&active===film)release(true,'settled')}));
   };
   const onFrame=(_now,meta)=>{
    if(id!==token||active!==film||!allowed())return;
    if(wrap.dataset.cinemaState!=='playing')label('playing');
    lastPresented=meta.mediaTime;
    wrap.dataset.presentedTime=String(lastPresented);
    if(Number.isFinite(film.duration)&&lastPresented>=film.duration-1/24-.004&&film.currentTime>=film.duration-.05){complete();return}
    frameId=film.requestVideoFrameCallback(onFrame);
   };
   const reveal=()=>{if(id===token&&active===film&&allowed())label('playing')};
   film.addEventListener('playing',()=>{
    if(id!==token||!allowed())return;
    if(film.requestVideoFrameCallback)frameId=film.requestVideoFrameCallback(onFrame);else requestAnimationFrame(()=>requestAnimationFrame(reveal));
   },{once:true});
   film.addEventListener('ended',complete,{once:true});
   film.addEventListener('timeupdate',()=>{if(Number.isFinite(film.duration)&&film.currentTime>=film.duration-.01&&lastPresented>=film.duration-1/24-.004)complete()});
   film.addEventListener('error',()=>{if(id===token)release(false,'error')},{once:true});
   film.src=src;film.play().catch(()=>{if(id===token)release(false,'error')});
   timer=setTimeout(()=>{if(id===token)release(false,'timeout')},12000);
  }else{
   const px=poster.getBoundingClientRect().width*Math.max(1,devicePixelRatio),tier=px<=384?384:px<=640?640:896;
   const src=picture.dataset['motion'+tier];if(!src){label('unsupported');return}
   const img=new Image();img.className='oi-motion-art oi-cinema-frame';img.alt='';img.width=img.height=tier;img.decoding='async';
   active=img;wrap.append(img);label('loading');
   img.addEventListener('load',()=>{
    if(id!==token)return;if(!allowed()){release();return}
    clearTimeout(timer);label('playing');
    timer=setTimeout(()=>{if(id===token)release(false,'settled')},1600);
   },{once:true});
   img.addEventListener('error',()=>{if(id===token)release(false,'error')},{once:true});
   img.src=src;timer=setTimeout(()=>{if(id===token)release(false,'timeout')},12000);
  }
 }
 function sync(){
  if(!allowed()){if(active||settled||still())release();return}
  if(replay.hidden)replay.hidden=false;
  if(!attempted)play();
 }
 replay.addEventListener('click',()=>{if(active)release();else if(allowed())play()});
 const unlock=async()=>{
  try{await poster.decode()}catch{return}
  requestAnimationFrame(()=>requestAnimationFrame(()=>{ready=true;label('poster');sync()}));
 };
 if(document.readyState==='complete')unlock();else window.addEventListener('load',unlock,{once:true});
 if('IntersectionObserver' in window)new IntersectionObserver(([e])=>{visible=e.isIntersecting&&e.intersectionRatio>=.25;sync()},{threshold:.25}).observe(wrap);
 else visible=true;
 for(const q of [reduce,forced])q.addEventListener('change',sync);
 navigator.connection?.addEventListener?.('change',sync);
 document.addEventListener('visibilitychange',sync);
 new MutationObserver(()=>{
  const next=root.dataset.theme;
  // A single authenticated RGBA final still is used by both film themes.
  // Keep the decoded transparent still when the background changes.
  // An active baked-background film must still be released immediately.
  if(next!==theme){theme=next;if(active)release()}
  sync();
 }).observe(root,{attributes:true,attributeFilter:['class','data-theme']});
 mobile.addEventListener('change',()=>{if(band!==mobile.matches){band=mobile.matches;if(active||settled)release()}sync()});
 window.addEventListener('pagehide',()=>release());window.addEventListener('pageshow',sync);
 label('poster');
})();


// Home cinema: one decoder across all five native service scenes. A quick
// scroll never starts five downloads. The poster remains until real playback.
(()=>{
 const cards=[...document.querySelectorAll('[data-home-cinema]')];
 if(!cards.length||!('IntersectionObserver' in window))return;
 const root=document.documentElement;
 const reduced=matchMedia('(prefers-reduced-motion: reduce)'),forced=matchMedia('(forced-colors: active)'),phone=matchMedia('(max-width:680px)');
 const still=()=>reduced.matches||forced.matches||root.classList.contains('economy')||navigator.connection?.saveData===true;
 let current=null,pending=0,sequence=0;
 const ratios=new Map(),attempted=new Set();
 const update=(card,state)=>{
  card.dataset.homeCinemaState=state;
  const btn=card.querySelector('.oi-home-replay');
  btn.hidden=still();
  btn.querySelector('span').textContent=state==='playing'||state==='loading'?'Остановить':'Повторить сцену';
  btn.setAttribute('aria-label',(state==='playing'||state==='loading'?'Остановить сцену: ':'Повторить сцену: ')+card.querySelector('.oi-home-kicker').textContent.replace('В работе · ',''));
 };
 function stop(state='poster'){
  ++sequence;clearTimeout(pending);pending=0;
  if(!current)return;
  const {card,media,timer}=current;current=null;clearTimeout(timer);
  if(media instanceof HTMLVideoElement){media.pause();media.removeAttribute('src');media.load()}else media.removeAttribute('src');
  media.remove();update(card,state);
 }
 const eligible=card=>!still()&&!document.hidden&&(ratios.get(card)||0)>=.45;
 function play(card){
  if(!eligible(card))return;
  stop();const token=++sequence,screen=card.querySelector('.oi-home-screen');
  const media=screen.querySelector('template').content.firstElementChild.cloneNode(true);
  const video=media instanceof HTMLVideoElement;
  const dark=root.dataset.theme==='dark';
  const src=video?(phone.matches?(dark?media.dataset.mobileDarkMp4:media.dataset.mobileMp4):(dark?media.dataset.darkMp4:media.dataset.mp4)):(phone.matches?media.dataset.motion640:media.dataset.motion896);
  if(!src)return;
  attempted.add(card);
  current={card,media,timer:0};update(card,'loading');
  const valid=()=>current?.media===media&&sequence===token&&eligible(card);
  const reveal=()=>{if(valid())update(card,'playing')};
  const end=()=>{if(current?.media===media&&sequence===token)stop('settled')};
  media.addEventListener('error',()=>{if(current?.media===media&&sequence===token)stop('error')},{once:true});
  if(video){
   media.muted=true;media.defaultMuted=true;media.playsInline=true;
   media.addEventListener('playing',()=>{if(media.requestVideoFrameCallback)media.requestVideoFrameCallback(reveal);else requestAnimationFrame(reveal)},{once:true});
   media.addEventListener('ended',end,{once:true});
  }else media.addEventListener('load',()=>{if(!valid())return;reveal();clearTimeout(current.timer);current.timer=setTimeout(end,1850)},{once:true});
  screen.append(media);current.timer=setTimeout(()=>{if(current?.media===media)stop('timeout')},10000);
  media.src=src;if(video)media.play().catch(()=>{if(current?.media===media)stop('error')});
 }
 function choose(){
  clearTimeout(pending);pending=0;
  if(current&&!eligible(current.card))stop();
  if(current||still()||document.hidden)return;
  const candidate=cards.filter(c=>eligible(c)&&!attempted.has(c)).sort((a,b)=>ratios.get(b)-ratios.get(a))[0];
  if(candidate)pending=setTimeout(()=>{pending=0;if(!current&&eligible(candidate))play(candidate)},180);
 }
 const observer=new IntersectionObserver(entries=>{
  for(const entry of entries){
   ratios.set(entry.target,entry.intersectionRatio);
   // Replay after genuinely leaving the scene, not a few pixels of threshold jitter.
   if(entry.intersectionRatio===0)attempted.delete(entry.target);
  }
  choose();
 },{threshold:[0,.25,.45,.65,.85,1]});
 cards.forEach(card=>{
  observer.observe(card);update(card,'poster');
  card.querySelector('.oi-home-replay').addEventListener('click',()=>{if(current?.card===card)stop();else play(card)});
 });
 function preference(){stop();cards.forEach(card=>update(card,'poster'));choose()}
 reduced.addEventListener('change',preference);forced.addEventListener('change',preference);phone.addEventListener('change',preference);
 document.addEventListener('visibilitychange',preference);
 window.addEventListener('pagehide',()=>stop());
 new MutationObserver(preference).observe(root,{attributes:true,attributeFilter:['data-theme','class']});
 navigator.connection?.addEventListener?.('change',preference);
})();

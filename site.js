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
 const template=wrap.querySelector('template');
 const root=document.documentElement,reduce=matchMedia('(prefers-reduced-motion: reduce)'),forced=matchMedia('(forced-colors: active)'),mobile=matchMedia('(max-width:480px)');
 let visible=false,ready=false,attempted=false,active=null,settled=null,token=0,timer=0,frameId=0,theme=root.dataset.theme,band=mobile.matches,preferImage=false,finishing=false;
 const still=()=>reduce.matches||forced.matches||root.classList.contains('economy')||navigator.connection?.saveData===true;
 const allowed=()=>ready&&visible&&!document.hidden&&!still();
 function label(state){if(wrap.dataset.cinemaState!==state)wrap.dataset.cinemaState=state}
 function release(settle=false,state='poster'){
  ++token;clearTimeout(timer);finishing=false;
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
 function finish(id,hasFinal){
  if(id!==token||finishing)return;
  finishing=true;clearTimeout(timer);
  if(active instanceof HTMLVideoElement)active.pause();
  label(hasFinal&&settled?.complete&&settled.naturalWidth?'finishing-final':'finishing');
  timer=setTimeout(()=>{if(id===token)release(hasFinal,'settled')},320);
 }
 function play(){
  if(!allowed()||active)return;
  attempted=true;release();delete wrap.dataset.presentedTime;const id=++token;
  if(template&&!mobile.matches&&!preferImage){
   const film=template.content.querySelector('video').cloneNode(true);
   const dark=root.dataset.theme==='dark';
   const src=mobile.matches?(dark?film.dataset.mobileDarkMp4:film.dataset.mobileMp4):(dark?film.dataset.darkMp4:film.dataset.mp4);
   if(!src||!film.canPlayType('video/mp4')){preferImage=true;attempted=false;play();return}
   film.muted=true;film.defaultMuted=true;film.playsInline=true;film.autoplay=true;film.preload='auto';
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
    requestAnimationFrame(()=>requestAnimationFrame(()=>{if(id===token&&active===film)finish(id,true)}));
   };
   const revealFrame=()=>{if(id===token&&active===film&&allowed()&&!finishing&&film.readyState>=2)label('playing')};
   const onFrame=(_now,meta)=>{
    if(id!==token||active!==film||!allowed())return;
    revealFrame();
    lastPresented=meta.mediaTime;
    wrap.dataset.presentedTime=String(lastPresented);
    if(Number.isFinite(film.duration)&&lastPresented>=film.duration-1/24-.004&&film.currentTime>=film.duration-.05){complete();return}
    frameId=film.requestVideoFrameCallback(onFrame);
   };
   const reveal=()=>{if(id===token&&active===film&&allowed()&&!finishing)label('playing')};
   film.addEventListener('playing',()=>{
    if(id!==token||!allowed())return;
    if(film.requestVideoFrameCallback)frameId=film.requestVideoFrameCallback(onFrame);else requestAnimationFrame(()=>requestAnimationFrame(reveal));
   },{once:true});
   film.addEventListener('ended',()=>{if(wrap.dataset.cinemaState==='playing')complete();else recover()},{once:true});
   film.addEventListener('timeupdate',()=>{if(film.currentTime>.04)revealFrame();if(Number.isFinite(film.duration)&&film.currentTime>=film.duration-.01&&lastPresented>=film.duration-1/24-.004)complete()});
   const recover=()=>{if(id!==token)return;release();preferImage=true;attempted=false;if(allowed())play()};
   film.addEventListener('error',recover,{once:true});
   film.src=src;film.play().catch(recover);
   timer=setTimeout(()=>{if(id===token)recover()},6000);
  }else{
   const px=poster.getBoundingClientRect().width*Math.max(1,devicePixelRatio),tier=px<=384?384:px<=640?640:896;
   const filmData=template?.content.querySelector('video')?.dataset;
   const src=filmData?(root.dataset.theme==='dark'?filmData.autoDark:filmData.autoLight):picture.dataset['motion'+tier];if(!src){label('unsupported');return}
   if(filmData?.motionPoster){settled=new Image();settled.className='oi-motion-art oi-cinema-still';settled.alt='';settled.width=settled.height=896;settled.decoding='async';wrap.append(settled);settled.src=filmData.motionPoster}
   const img=new Image();img.className='oi-motion-art oi-cinema-frame';img.alt='';img.width=img.height=tier;img.decoding='async';
   active=img;wrap.append(img);label('loading');
   img.addEventListener('load',()=>{
    if(id!==token)return;if(!allowed()){release();return}
    if(!img.complete||!img.naturalWidth){release(false,'error');return}
    clearTimeout(timer);
    requestAnimationFrame(()=>requestAnimationFrame(()=>{if(id!==token||!allowed())return;label('playing');timer=setTimeout(()=>{if(id===token)finish(id,!!filmData)},1850)}));
   },{once:true});
   img.addEventListener('error',()=>{if(id===token)release(false,'error')},{once:true});
   img.src=src;timer=setTimeout(()=>{if(id===token)release(false,'timeout')},12000);
  }
 }
 function sync(){
  if(!allowed()){if(active){release();attempted=false}else if(still()&&settled)release();return}
  if(!attempted)play();
 }
 const unlock=async()=>{
  try{await poster.decode()}catch{return}
  requestAnimationFrame(()=>requestAnimationFrame(()=>{ready=true;label('poster');sync()}));
 };
 unlock();
 if('IntersectionObserver' in window)new IntersectionObserver(([e])=>{visible=e.isIntersecting&&e.intersectionRatio>=(visible ? .12 : .35);if(e.intersectionRatio===0){attempted=false;preferImage=false}sync()},{threshold:[0,.12,.35]}).observe(wrap);
 else visible=true;
 for(const q of [reduce,forced])q.addEventListener('change',sync);
 navigator.connection?.addEventListener?.('change',sync);
 document.addEventListener('visibilitychange',sync);
 new MutationObserver(()=>{
  const next=root.dataset.theme;
  // A single authenticated RGBA final still is used by both film themes.
  // Keep the decoded transparent still when the background changes.
  // An active baked-background film must still be released immediately.
  if(next!==theme){theme=next;if(active){release();attempted=false}preferImage=false}
  sync();
 }).observe(root,{attributes:true,attributeFilter:['class','data-theme']});
 mobile.addEventListener('change',()=>{if(band!==mobile.matches){band=mobile.matches;if(active){release();attempted=false}}sync()});
 window.addEventListener('pagehide',()=>{if(active)attempted=false;release()});window.addEventListener('pageshow',sync);
 label('poster');
})();


// Home cinema: automatic, finite playback; only one active decoder.
(()=>{
 const cards=[...document.querySelectorAll('[data-home-cinema]')];
 if(!cards.length||!('IntersectionObserver' in window))return;
 const root=document.documentElement;
 const reduced=matchMedia('(prefers-reduced-motion: reduce)'),forced=matchMedia('(forced-colors: active)'),phone=matchMedia('(max-width:680px)');
 const still=()=>reduced.matches||forced.matches||root.classList.contains('economy')||navigator.connection?.saveData===true;
 let current=null,pending=0,sequence=0,activePage=true,warm=null,warmURL='';
 const ratios=new Map(),attempted=new Set(),imageFallback=new Set();
 const update=(card,state)=>{card.dataset.homeCinemaState=state};
 function stop(state='poster'){
  ++sequence;clearTimeout(pending);pending=0;
  if(!current)return;
  const {card,media,timer,final}=current;current=null;clearTimeout(timer);
  if(media instanceof HTMLVideoElement){media.pause();media.removeAttribute('src');media.load()}else media.removeAttribute('src');
  media.remove();
  if(state!=='settled'||!final?.complete||!final.naturalWidth)final?.remove();
  if(state==='poster')attempted.delete(card);
  update(card,state);
 }
 const eligible=card=>activePage&&!still()&&!document.hidden&&(ratios.get(card)||0)>=(current?.card===card ? .12 : .35);
 function play(card){
  if(!eligible(card))return;
  stop();const token=++sequence,screen=card.querySelector('.oi-home-screen');
  screen.querySelector('.oi-home-final')?.remove();
  const authored=screen.querySelector('template').content.firstElementChild;
  const data=authored.dataset,dark=root.dataset.theme==='dark';
  const useImage=authored instanceof HTMLVideoElement&&(phone.matches||imageFallback.has(card));
  const media=useImage?new Image():authored.cloneNode(true);
  if(useImage){media.className='oi-home-film';media.alt='';media.width=media.height=640;media.decoding='async'}
  const video=media instanceof HTMLVideoElement;
  const finance=!!data.motionFull;
  const full=finance&&screen.getBoundingClientRect().width*Math.max(1,devicePixelRatio)>640;
  const src=finance?(full?data.motionFull:data.motion640):useImage?(dark?data.autoDark:data.autoLight):video?(dark?data.darkMp4:data.mp4):(phone.matches?data.motion640:data.motion896);
  if(!src){attempted.add(card);update(card,'unsupported');return;}
  attempted.add(card);
  let final=null;
  const finalSrc=finance?(full?data.posterFull:data.poster640):data.motionPoster;
  if(finalSrc){final=new Image();final.className='oi-home-final';final.alt='';final.width=finance?authored.width:896;final.height=finance?authored.height:896;final.decoding='async';screen.append(final);final.src=finalSrc}
  current={card,media,timer:0,final};update(card,'loading');
  const valid=()=>current?.media===media&&sequence===token&&eligible(card)&&!current.finishing;
  const reveal=()=>{if(valid()&&(video?media.readyState>=2:media.complete&&media.naturalWidth))update(card,'playing')};
  const end=()=>{
   if(current?.media!==media||sequence!==token||current.finishing)return;
   current.finishing=true;clearTimeout(current.timer);if(video)media.pause();
   update(card,final?.complete&&final.naturalWidth?'finishing-final':'finishing');
   current.timer=setTimeout(()=>{if(current?.media===media&&sequence===token){stop('settled');choose()}},320)
  };
  const error=()=>{if(current?.media===media&&sequence===token){if(video){imageFallback.add(card);stop();if(eligible(card)){play(card);return}}else stop('error');choose()}};
  media.addEventListener('error',error,{once:true});
  if(video){
   media.muted=true;media.defaultMuted=true;media.playsInline=true;media.autoplay=true;
   media.addEventListener('playing',()=>{if(media.requestVideoFrameCallback)media.requestVideoFrameCallback(reveal);else requestAnimationFrame(reveal)},{once:true});
   media.addEventListener('timeupdate',()=>{if(media.currentTime>.04)reveal()});
   media.addEventListener('ended',()=>{if(card.dataset.homeCinemaState==='playing')end();else error()},{once:true});
  }else media.addEventListener('load',()=>{if(!valid()||!media.naturalWidth)return;requestAnimationFrame(()=>requestAnimationFrame(()=>{if(!valid())return;reveal();clearTimeout(current.timer);current.timer=setTimeout(end,finance?Number(data.durationMs):1850)}))},{once:true});
  screen.append(media);current.timer=setTimeout(error,video?6000:finance?20000:10000);
  media.src=src;if(video)media.play().catch(error);
 }
 function choose(){
  clearTimeout(pending);pending=0;
  if(current&&!eligible(current.card))stop();
  if(current||still()||document.hidden||!activePage)return;
  const candidate=cards.filter(c=>eligible(c)&&!attempted.has(c)&&(ratios.get(c)||0)>=.35).sort((a,b)=>ratios.get(b)-ratios.get(a))[0];
  if(candidate)pending=setTimeout(()=>{pending=0;if(!current&&eligible(candidate))play(candidate)},100);
 }
 const observer=new IntersectionObserver(entries=>{
  for(const entry of entries){
   ratios.set(entry.target,entry.intersectionRatio);
   if(entry.intersectionRatio===0){attempted.delete(entry.target);imageFallback.delete(entry.target);entry.target.querySelector('.oi-home-final')?.remove();update(entry.target,'poster')}
  }
  choose();
 },{threshold:[0,.12,.25,.35,.55,.75,1]});
 cards.forEach(card=>{observer.observe(card);update(card,'poster')});
 // Warm a single nearby image request, not an offscreen animation decoder.
 const near=new Set(),warmed=new Set();
 function clearWarm(){warm?.remove();warm=null;warmURL=''}
 function warmNext(){
  if(still()||document.hidden||!activePage||!phone.matches){clearWarm();return}
  if(warm)return;
  const card=[...near].filter(c=>!attempted.has(c)&&c!==current?.card).sort((a,b)=>Math.abs(a.getBoundingClientRect().top-innerHeight)-Math.abs(b.getBoundingClientRect().top-innerHeight))[0];
  const d=card?.querySelector('template')?.content.firstElementChild?.dataset;
  if(d?.motionFull)return;
  const url=(d&&(root.dataset.theme==='dark'?d.autoDark:d.autoLight))||d?.motion640;
  if(!url||warmed.has(url))return;
  warmed.add(url);warm=document.createElement('link');warm.rel='preload';warm.as='image';warm.href=url;warm.fetchPriority='low';warmURL=url;
  warm.addEventListener('load',clearWarm,{once:true});warm.addEventListener('error',clearWarm,{once:true});document.head.append(warm);
 }
 const warmObserver=new IntersectionObserver(entries=>{
  for(const entry of entries){if(entry.isIntersecting)near.add(entry.target);else near.delete(entry.target)}
  warmNext();
 },{rootMargin:'320px 0px'});
 cards.forEach(card=>warmObserver.observe(card));
 function preference(){stop();clearWarm();if(still()){cards.forEach(card=>{card.querySelector('.oi-home-final')?.remove();update(card,'poster')})}choose();warmNext()}
 reduced.addEventListener('change',preference);forced.addEventListener('change',preference);phone.addEventListener('change',preference);
 document.addEventListener('visibilitychange',preference);
 window.addEventListener('pagehide',()=>{activePage=false;stop();clearWarm()});window.addEventListener('pageshow',()=>{activePage=true;choose()});
 new MutationObserver(preference).observe(root,{attributes:true,attributeFilter:['data-theme','class']});
 navigator.connection?.addEventListener?.('change',preference);
})();

(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const model = JSON.parse(byId('model').textContent);
  const scenes = [...document.querySelectorAll('main > .scene')];
  const fmt = value => Number(value).toFixed(1);
  const people = {
    depresion: {value:14.9, label:'Con síntomas depresivos', population:'personas de 20 años o más, en 2023'},
    malestar: {value:8.1, label:'Con malestar psicológico', population:'personas de 12 a 65 años, en 2025'},
    atencion: {value:6.5, label:'Recibieron tratamiento profesional', population:'personas de 12 a 65 años, en 2025'}
  };
  function showPeople(key) {
    const entry = people[key], n = Math.round(entry.value);
    byId('pop-label').textContent = entry.label;
    byId('pop-value').textContent = fmt(entry.value) + ' %';
    byId('pop-caption').textContent = 'Unas ' + n + ' de cada 100 ' + entry.population + '. Las figuras redondean al entero más cercano.';
    document.querySelectorAll('.unit').forEach((unit,i) => unit.classList.toggle('counted', i<n));
  }
  const world = {
    especialistas: {label:'Psiquiatras por 100 mil habitantes · Atlas 2024', max:12, note:'Personal declarado por cada país a la OMS. La disponibilidad nacional puede variar dentro de cada territorio.'},
    mortalidad: {label:'Muertes por suicidio por 100 mil habitantes', max:12, note:'OCDE, 2023 o año más próximo. Tasas estandarizadas por edad y redondeadas. Los registros y su clasificación pueden variar entre países.'},
    personal: {label:'Personal de salud mental por 100 mil habitantes · Atlas 2024', max:35, note:'La categoría incluye a psiquiatras. El Atlas recoge lo que reportó cada país sobre las profesiones cubiertas.'}
  };
  function showWorld(key) {
    const config = world[key];
    byId('world-label').textContent = config.label;
    byId('world-note').textContent = config.note;
    const bars = Object.entries(model.world[key]).map(([name,val]) => {
      const row = document.createElement('div'), label = document.createElement('span');
      const rail = document.createElement('div'), fill = document.createElement('i'), value = document.createElement('strong');
      row.className = 'worldrow';
      label.textContent = name === 'Promedio OCDE' ? 'Media OCDE' : name;
      rail.className = 'rail'; rail.setAttribute('aria-hidden','true'); fill.style.width = (100*val/config.max)+'%';
      rail.append(fill); value.textContent = key==='mortalidad' ? String(val) : fmt(val);
      row.append(label, rail, value);
      return row;
    });
    byId('world-bars').replaceChildren(...bars);
  }
  const wideReading = matchMedia('(min-width: 900px) and (min-height: 600px)');
  let scrollPeople = false;
  let peopleKey = 'depresion';
  function choose(group, key) {
    const controls = document.querySelector('[data-choices="'+group+'"]');
    controls.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.key===key)));
    const panels = document.querySelector('[data-panels="'+group+'"]');
    if (panels) for (const child of panels.children) {
      child.hidden = !(group==='people' && scrollPeople) && child.dataset.key !== key;
      if (group==='people') child.classList.toggle('selected-step',child.dataset.key===key);
    }
    if (group==='people') { peopleKey=key; showPeople(key); }
    if (group==='world') showWorld(key);
  }
  document.querySelectorAll('[data-choices]').forEach(group => {
    group.addEventListener('click', event => {
      const button = event.target.closest('button');
      if (!button) return;
      choose(group.dataset.choices,button.dataset.key);
      if (group.dataset.choices==='people' && scrollPeople) {
        document.querySelector('[data-panels="people"] > [data-key="'+button.dataset.key+'"]').scrollIntoView({block:'center'});
      }
    });
    choose(group.dataset.choices,group.querySelector('button').dataset.key);
  });
  function year() {
    const group = byId('sex').value, chosen = Number(byId('year').value);
    const entries = Object.entries(model.series[group]);
    const x = yr => 30 + (yr-2016)*44, y = rate => 142-rate*9;
    byId('trend-line').setAttribute('points', entries.map(([yr,rate]) => x(yr)+','+y(rate)).join(' '));
    const rate = model.series[group][chosen];
    byId('trend-mark').setAttribute('cx',x(chosen)); byId('trend-mark').setAttribute('cy',y(rate));
    byId('trend-value').textContent = fmt(rate); byId('selected-year').textContent = chosen;
    byId('year').setAttribute('aria-valuetext', chosen+', '+fmt(rate)+' muertes por 100 mil habitantes');
    document.querySelector('.trend').setAttribute('aria-label',group+' en '+chosen+': '+fmt(rate)+' muertes por 100 mil habitantes.');
  }
  byId('sex').addEventListener('change',year); byId('year').addEventListener('input',year); year();
  byId('state').addEventListener('change', event => {
    const name = event.target.value;
    byId('state-value').textContent = name+' · '+fmt(model.states[name])+' muertes por 100 mil habitantes en 2025.';
  });
  byId('region').addEventListener('change', event => {
    const name = event.target.value, values = model.regions[name];
    byId('region-value').textContent = name+' · '+fmt(values['Malestar psicológico'])+' % reportó malestar y '+fmt(values['Tratamiento profesional por salud mental'])+' % recibió tratamiento.';
  });
  const menu=byId('menu'), toggle=byId('menu-toggle'), bar=byId('slidebar');
  let presenting=false, active=0, ticking=false;
  const navlinks=[...menu.querySelectorAll('a')];
  function closeMenu() { menu.hidden=true; toggle.setAttribute('aria-expanded','false'); }
  toggle.addEventListener('click', () => {
    menu.hidden = !menu.hidden; toggle.setAttribute('aria-expanded',String(!menu.hidden));
  });
  document.addEventListener('click', event => {
    if (!menu.hidden && !event.target.closest('#menu,#menu-toggle')) closeMenu();
  });
  function mark(index) {
    active=index;
    navlinks.forEach((a,i) => {if(i===index) a.setAttribute('aria-current','location'); else a.removeAttribute('aria-current');});
    byId('progress').style.transform = 'scaleX('+index/(scenes.length-1)+')';
    byId('position').textContent = (index+1)+' / '+scenes.length+' · '+scenes[index].dataset.name;
    byId('prev').disabled = index===0; byId('next').disabled = index===scenes.length-1;
  }
  function readingLayout() {
    scrollPeople = wideReading.matches && !presenting;
    document.documentElement.classList.toggle('scroll-people',scrollPeople);
    choose('people',peopleKey);
  }
  function trackPeople() {
    if(!scrollPeople) return;
    const section = byId('panorama').getBoundingClientRect();
    const mid = innerHeight * .50;
    if(section.top >= mid || section.bottom <= mid) return;
    const steps = [...document.querySelector('[data-panels="people"]').children];
    const distance = element => {
      const b = element.getBoundingClientRect();
      return Math.abs((b.top+b.bottom)/2-mid);
    };
    const nearest = steps.reduce((a,b) => distance(a)<=distance(b)?a:b);
    if(nearest.dataset.key!==peopleKey) choose('people',nearest.dataset.key);
  }
  wideReading.addEventListener('change',readingLayout);
  function scrollUpdate() {
    if(presenting || ticking) return;
    ticking=true;
    requestAnimationFrame(() => {
      ticking=false;
      if(presenting) return;
      let current=0;
      scenes.forEach((s,i) => {if(s.getBoundingClientRect().top<=innerHeight*.42) current=i;});
      mark(current); trackPeople();
    });
  }
  function go(index) {
    if(index<0||index>=scenes.length) return;
    scenes.forEach((s,i) => {s.hidden = presenting && i!==index;});
    mark(index); closeMenu();
    if(presenting) { window.scrollTo(0,0); document.title=scenes[index].dataset.name+' · ¿Cómo se siente México?'; }
  }
  function endPresentation() {
    presenting=false; document.body.classList.remove('presenting');bar.hidden=true;readingLayout();
    go(active);document.title='¿Cómo se siente México? · Cuaderno parlamentario';
    scenes[active].scrollIntoView(); const target=scenes[active].querySelector('h1,h2');
    target.setAttribute('tabindex','-1');target.focus({preventScroll:true});
  }
  byId('present-start').addEventListener('click',() => {
    presenting=true;document.body.classList.add('presenting');bar.hidden=false;readingLayout();
    go(0);byId('next').focus({preventScroll:true});
  });
  byId('exit').addEventListener('click',endPresentation);
  byId('next').addEventListener('click',()=>go(active+1));byId('prev').addEventListener('click',()=>go(active-1));
  document.addEventListener('click', event => {
    const link=event.target.closest('a[href^="#"]');
    if (!link) return;
    closeMenu();
    if(!presenting) return;
    const section=document.querySelector(link.hash)?.closest('.scene');
    if(section) {event.preventDefault();go(scenes.indexOf(section));}
  });
  document.addEventListener('keydown', event => {
    if(event.key==='Escape' && !menu.hidden) {closeMenu();toggle.focus();return;}
    if(!presenting||event.altKey||event.ctrlKey||event.metaKey) return;
    if(event.key==='Escape'){endPresentation();return;}
    if(!menu.hidden||event.target.closest('select,input,textarea,[data-choices]')) return;
    if(event.key==='ArrowRight'||event.key==='ArrowLeft') {event.preventDefault();go(active+(event.key==='ArrowRight'?1:-1));}
  });
  addEventListener('scroll',scrollUpdate,{passive:true});addEventListener('resize',scrollUpdate);
  document.documentElement.classList.add('ready');readingLayout();mark(0);scrollUpdate();
})();

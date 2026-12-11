(() => {
  'use strict';
  const model = JSON.parse(document.getElementById('datos-interactivos').textContent);
  const number = value => Number(value).toFixed(1);
  const setBars = (area, entries, maximum, unit) => {
    const rows = area.querySelectorAll('.barrow');
    entries.forEach(([label, value], index) => {
      rows[index].querySelector('.label').textContent = label;
      rows[index].querySelector('.fill').style.width = (100 * value / maximum) + '%';
      rows[index].querySelector('.value').textContent = number(value) + unit;
    });
  };
  const region = document.getElementById('region-select');
  region.addEventListener('change', () => {
    const area = document.getElementById('region-bars');
    const [m,t] = model.regions[region.value];
    setBars(area,[['Malestar',m[0]],['Tratamiento',t[0]]],16,' %');
    document.getElementById('region-result').textContent = region.value + ' · IC 95 % de malestar: '+ number(m[1])+'–'+number(m[2])+' %. De tratamiento: '+number(t[1])+'–'+number(t[2])+' %.';
  });
  const state = document.getElementById('state-select');
  state.addEventListener('change', () => {
    const rates=model.states[state.value];
    setBars(document.getElementById('state-bars'),[['Estandarizada',rates[1]],['Bruta',rates[0]]],15,'');
    document.getElementById('state-result').textContent=state.value+' · Tasas por 100 mil habitantes, 2025.';
  });
  const selector = document.getElementById('serie');
  selector.addEventListener('change', () => {
    const selection = selector.value;
    for (const line of document.querySelectorAll('.curve')) {
      line.style.display = line.dataset.series===selection ? '' : 'none';
    }
    const values=model.trend[selection];
    document.getElementById('trend-headline').textContent = number(values[9]);
    document.getElementById('trend-group').textContent = selection;
    document.getElementById('trend-description').textContent=selection+' · 2016: '+number(values[0])+'. 2025: '+number(values[9])+'. Tasas por 100 mil.';
  });
  document.documentElement.classList.add('js');
})();

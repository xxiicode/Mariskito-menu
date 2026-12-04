'use strict';
const data=window.MARISKITO_MENU, by=id=>document.getElementById(id);
const spanishPageTitle=document.title;
const words={
es:{skip:'Ir a la carta',title:'Carta digital',intro:'Pescados, mariscos y los clásicos de Mariskito.',see:'Ver la carta',contact:'Consultar por WhatsApp',menu:'MENÚ',choose:'¿Qué se te antoja?',currency:'Precios en pesos argentinos',search:'Buscar un plato o bebida',map:'Cómo llegar',sauce:'Salsas para acompañar la pasta',included:'Incluida',empty:'No encontramos resultados. Probá con otro nombre.',count:'resultados',categories:'Categorías'},
en:{skip:'Skip to the menu',title:'Our menu',intro:'Fish, seafood and Mariskito favourites.',see:'Browse the menu',contact:'Contact us on WhatsApp',menu:'MENU',choose:'What are you in the mood for?',currency:'Prices in Argentine pesos',search:'Search food and drinks',map:'Get directions',sauce:'Choose a sauce for your pasta',included:'Included',empty:'No results. Try a different search.',count:'results',categories:'Categories'}};
let lang=new URLSearchParams(location.search).get('lang')==='en'?'en':'es';
const price=new Intl.NumberFormat('es-AR',{maximumFractionDigits:0});
const money=n=>'$\u00a0'+price.format(n);
const fold=s=>(s||'').normalize('NFD').replace(/\p{M}/gu,'').toLowerCase();
function el(tag,cls,contents){const n=document.createElement(tag);if(cls)n.className=cls;if(contents!==undefined)n.textContent=contents;return n}
function title(g){return lang==='en'?g.en:g.name}
function hit(r,g,q){return q.split(/\s+/).every(w=>fold([r.name,r.en,g.name,g.en].join(' ')).includes(w))}
function row(it,sauce=false){const li=el('li','row');li.append(el('span','name',lang==='en'?it.en:it.name),el('span','price',sauce?(it.price?'＋ '+money(it.price):words[lang].included):money(it.price)));return li}
function render(){
 const w=words[lang];document.documentElement.lang=lang==='en'?'en':'es-AR';document.title=lang==='en'?'Mariskito Max | Fish and seafood in Puerto Madryn':spanishPageTitle;
 document.querySelectorAll('[data-t]').forEach(n=>n.textContent=w[n.dataset.t]);
 const l=by('lang');l.textContent=lang==='en'?'ES':'EN';l.setAttribute('aria-label',lang==='en'?'Ver carta en español':'Read the menu in English');
 const input=by('search');input.placeholder=w.search;
 const nav=by('categories');nav.setAttribute('aria-label',w.categories);nav.replaceChildren();const container=by('items');container.replaceChildren();
 const q=fold(input.value.trim());let count=0;for(const g of data.groups){
 const sauceMatch=g.id==='pastas'&&q&&data.sauces.some(s=>hit(s,{name:'Salsas',en:'Sauces'},q));const list=g.items.filter(r=>!q||sauceMatch||hit(r,g,q));if(!list.length)continue;
 count+=list.length;const link=el('a',null,title(g));link.href='#'+g.id;nav.append(link);const group=el('section','group');group.id=g.id;group.setAttribute('aria-labelledby','title-'+g.id);
 const heading=el('h3',null,title(g));heading.id='title-'+g.id;const ul=el('ul');for(const r of list)ul.append(row(r));group.append(heading,ul);
 if(g.id==='pastas'&&data.sauces.length){const aside=el('div','sauces');const u=el('ul');for(const s of data.sauces)u.append(row(s,true));aside.append(el('h4',null,w.sauce),u);group.append(aside)}
 container.append(group);
 }
 if(!count)container.append(el('p','empty',w.empty));by('result-count').textContent=q?count+' '+w.count:'';
}
by('lang').addEventListener('click',()=>{lang=lang==='en'?'es':'en';const u=new URL(location.href);if(lang==='en')u.searchParams.set('lang','en');else u.searchParams.delete('lang');history.replaceState(null,'',u);render()});
by('search').addEventListener('input',render);render();

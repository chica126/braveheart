(function(){
  var body=document.body; body.classList.remove('no-js');
  var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var hasIO='IntersectionObserver' in window;
  function $(s,c){return (c||document).querySelector(s)}
  function $$(s,c){return [].slice.call((c||document).querySelectorAll(s))}

  /* linktochat: same lead attribution as braveheart.co.id */
  var src=encodeURIComponent(location.href.split('#')[0]);
  $$('[data-lc]').forEach(function(a){ a.href='https://app.linktochat.id/api/pr/'+a.dataset.lc+'?source='+src+'&isRedirect=true'; });

  /* image skeletons */
  $$('.doc-photo img,.pkg-img img,.art-img img,.oot-img img,.award-img img,.bx-img img,.tech-img img,.story-img img,.dp-photo img,.post-hero img').forEach(function(im){
    if(im.complete && im.naturalWidth) return;
    var box=im.parentElement; box.classList.add('sk');
    var done=function(){box.classList.remove('sk')};
    im.addEventListener('load',done); im.addEventListener('error',function(){ if(!im.dataset.remote||im.src===im.dataset.remote) done(); });
  });

  /* mobile menu */
  var nav=$('#nav'), tog=nav&&$('.nav-toggle',nav), mm=$('#mmenu');
  if(tog&&mm){
    var links=$$('.m-link',mm), step=Math.min(60,Math.floor(400/Math.max(links.length,1)));
    links.forEach(function(l,i){ l.style.transitionDelay=(i*step)+'ms'; });
    var setMenu=function(open){ body.classList.toggle('nav-open',open); tog.setAttribute('aria-expanded',open); tog.setAttribute('aria-label',open?'Tutup menu':'Buka menu'); mm.setAttribute('aria-hidden',!open); body.style.overflow=open?'hidden':''; };
    tog.addEventListener('click',function(){ setMenu(!body.classList.contains('nav-open')); });
    mm.addEventListener('click',function(e){ if(e.target.closest('a')) setMenu(false); });
    document.addEventListener('keydown',function(e){ if(e.key==='Escape') setMenu(false); });
  }

  /* scroll reveals, once */
  var rv=$$('.reveal');
  if(hasIO && !reduce){
    var io=new IntersectionObserver(function(es){ es.forEach(function(e){ if(e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target);} }); },{rootMargin:'0px 0px -10% 0px'});
    rv.forEach(function(el){ io.observe(el); });
  } else rv.forEach(function(el){ el.classList.add('in'); });

  /* current section in nav (home only, hash links) */
  var navLinks=$$('.nav-links a').filter(function(a){ return a.getAttribute('href').charAt(0)==='#'; });
  if(hasIO && navLinks.length){
    var so=new IntersectionObserver(function(es){ es.forEach(function(e){ if(e.isIntersecting){ navLinks.forEach(function(a){ a.setAttribute('aria-current', a.getAttribute('href')==='#'+e.target.id ? 'true':'false'); }); } }); },{rootMargin:'-45% 0px -50% 0px'});
    navLinks.forEach(function(a){ var s=document.getElementById(a.getAttribute('href').slice(1)); if(s) so.observe(s); });
    var top=$('#top'); if(top) new IntersectionObserver(function(es){ if(es[0].isIntersecting) navLinks.forEach(function(x){ x.setAttribute('aria-current','false'); }); },{rootMargin:'-45% 0px -50% 0px'}).observe(top);
  }

  /* tagline: word by word on scroll, rAF throttled */
  var tg=$('#tagline');
  if(tg){
    var hl=(tg.dataset.hl||'').split('|');
    tg.innerHTML=tg.textContent.trim().split(/\s+/).map(function(w){ return '<span class="w'+(hl.indexOf(w)>-1?' hl':'')+'">'+w+'</span>'; }).join(' ');
    var ws=$$('.w',tg);
    if(reduce) ws.forEach(function(w){ w.classList.add('on'); });
    else{
      var ticking=false, upd=function(){ ticking=false; var line=window.innerHeight*0.62; ws.forEach(function(w){ w.classList.toggle('on', w.getBoundingClientRect().top<line); }); };
      window.addEventListener('scroll',function(){ if(!ticking){ ticking=true; requestAnimationFrame(upd);} },{passive:true}); upd();
    }
  }

  /* sticky mobile CTA */
  var mcta=$('#mcta'), firstSec=$('main > section'), fin=$('.final');
  if(hasIO && mcta && firstSec){
    var heroOut=false, finIn=false, sync=function(){ mcta.classList.toggle('show', heroOut && !finIn); };
    new IntersectionObserver(function(es){ heroOut=!es[0].isIntersecting; sync(); }).observe(firstSec);
    if(fin) new IntersectionObserver(function(es){ finIn=es[0].isIntersecting; sync(); }).observe(fin);
  }

  /* doctor filter (doctor directory page) */
  var grid=$('#doc-grid');
  if(grid && $('[data-filter-loc]')){
    var loc='all', grp='all', cards=$$('.doc',grid), cnt=$('#doc-count'), empty=$('#doc-empty'), ecta=$('#empty-cta');
    var LOCN={saharjo:'Saharjo',antasari:'Antasari','taman-mini':'Taman Mini',depok:'Depok',tangerang:'Tangerang'};
    var params=new URLSearchParams(location.search);
    var applyF=function(){
      var n=0;
      cards.forEach(function(c){ var ok=(loc==='all'||c.dataset.loc.split(' ').indexOf(loc)>-1)&&(grp==='all'||c.dataset.group===grp); c.hidden=!ok; if(ok)n++; });
      cnt.textContent='Menampilkan '+n+' dokter';
      empty.classList.toggle('show',n===0);
      var where=loc==='all'?'BraveHeart':'Brawijaya Hospital '+LOCN[loc];
      ecta.href='https://api.whatsapp.com/send?phone=6287714425196&text='+encodeURIComponent('Halo BraveHeart Care, saya ingin konsultasi jantung di '+where+'. Mohon informasi dokter dan jadwalnya.');
    };
    var press=function(attr,val){ $$('['+attr+']').forEach(function(x){ x.setAttribute('aria-pressed', x.getAttribute(attr)===val); }); };
    $$('[data-filter-loc]').forEach(function(b){ b.addEventListener('click',function(){ loc=b.dataset.filterLoc; press('data-filter-loc',loc); applyF(); }); });
    $$('[data-filter-group]').forEach(function(b){ b.addEventListener('click',function(){ grp=b.dataset.filterGroup; press('data-filter-group',grp); applyF(); }); });
    $('#reset-filter').addEventListener('click',function(){ loc='all'; grp='all'; press('data-filter-loc','all'); press('data-filter-group','all'); applyF(); });
    if(params.get('lokasi')&&LOCN[params.get('lokasi')]){ loc=params.get('lokasi'); press('data-filter-loc',loc); }
    if(params.get('bidang')){ grp=params.get('bidang'); press('data-filter-group',grp); }
    applyF();
  }

  /* article hub filter + search */
  var ag=$('#art-list');
  if(ag){
    var cat='all', q='', items=$$('.art',ag), acnt=$('#art-count'), aempty=$('#art-empty'), qi=$('#art-q');
    var run=function(){
      var n=0;
      items.forEach(function(it){ var ok=(cat==='all'||it.dataset.cat===cat)&&(!q||it.dataset.text.indexOf(q)>-1); it.hidden=!ok; if(ok)n++; });
      acnt.textContent='Menampilkan '+n+' artikel'; aempty.classList.toggle('show',n===0);
    };
    $$('[data-cat]').forEach(function(b){ if(b.tagName!=='BUTTON') return; b.addEventListener('click',function(){ cat=b.dataset.cat; $$('button[data-cat]').forEach(function(x){ x.setAttribute('aria-pressed',x===b); }); run(); }); });
    if(qi) qi.addEventListener('input',function(){ q=qi.value.trim().toLowerCase(); run(); });
    var ar=$('#art-reset'); if(ar) ar.addEventListener('click',function(){ cat='all'; q=''; if(qi) qi.value=''; $$('button[data-cat]').forEach(function(x){ x.setAttribute('aria-pressed',x.dataset.cat==='all'); }); run(); });
    var c0=new URLSearchParams(location.search).get('kategori'); if(c0){ var b0=$('button[data-cat="'+c0+'"]'); if(b0) b0.click(); }
  }

  /* article TOC highlight */
  var toc=$$('.toc a');
  if(hasIO && toc.length){
    var to=new IntersectionObserver(function(es){ es.forEach(function(e){ if(e.isIntersecting){ toc.forEach(function(a){ a.classList.toggle('on', a.getAttribute('href')==='#'+e.target.id); }); } }); },{rootMargin:'-20% 0px -70% 0px'});
    toc.forEach(function(a){ var s=document.getElementById(a.getAttribute('href').slice(1)); if(s) to.observe(s); });
  }

  /* share: copy link */
  var cp=$('#copy-link');
  if(cp) cp.addEventListener('click',function(){ var u=location.href.split('#')[0]; (navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){ cp.querySelector('span').textContent='Tautan disalin'; setTimeout(function(){ cp.querySelector('span').textContent='Salin tautan'; },2000); }).catch(function(){ window.prompt('Salin tautan ini:',u); }); });

  /* location tabs + lazy map */
  var tabs=$$('[role="tab"]');
  if(tabs.length){
    var loadMap=function(p){ var f=p&&p.querySelector('iframe[data-src]'); if(f){ f.src=f.dataset.src; f.removeAttribute('data-src'); } };
    var sel=function(t,focus){ tabs.forEach(function(x){ var on=x===t; x.setAttribute('aria-selected',on); x.tabIndex=on?0:-1; var p=document.getElementById(x.getAttribute('aria-controls')); p.hidden=!on; if(on) loadMap(p); }); if(focus) t.focus(); };
    tabs.forEach(function(t,i){
      t.addEventListener('click',function(){ sel(t); });
      t.addEventListener('keydown',function(e){ var k=e.key,j=i; if(k==='ArrowRight')j=(i+1)%tabs.length; else if(k==='ArrowLeft')j=(i-1+tabs.length)%tabs.length; else return; e.preventDefault(); sel(tabs[j],true); });
    });
    var ls=$('#lokasi');
    if(hasIO&&ls){ var lo=new IntersectionObserver(function(es){ if(es[0].isIntersecting){ loadMap($('.loc-panel:not([hidden])')); lo.disconnect(); } },{rootMargin:'400px'}); lo.observe(ls); }
    else loadMap($('.loc-panel'));
  }
})();

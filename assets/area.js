/* 분야별 페이지: 이 분야 최신 글 */
(function(){
  var box=document.getElementById('aposts'); if(!box) return; var area=box.getAttribute('data-area');
  function el(t,c,x){var n=document.createElement(t);if(c)n.className=c;if(x)n.textContent=x;return n;}
  function get(u){return fetch(u+'?v='+Date.now(),{cache:'no-store'}).then(function(r){return r.ok?r.json():null;}).catch(function(){return null;});}
  Promise.all([get('area_posts.json'),get('latest.json')]).then(function(r){
    var list=[];
    (r[1]||[]).forEach(function(it){ if(it.board===area||it.area===area) list.push({date:it.date,title:it.title,link:it.page||it.link,summary:it.summary,src:it.type||'사무소 소식',page:it.page}); });
    ((r[0]||{})[area]||[]).forEach(function(it){ if(!list.some(function(x){return x.link&&x.link===it.link;})) list.push(it); });
    /* 홈페이지에 직접 올린 글은 바로 위 「판례 해설」 칸에 이미 있으므로 되풀이하지 않는다 */
    list=list.filter(function(x){return !(x.page&&document.querySelector('a.apost[href="'+x.page+'"]'));});
    list.sort(function(a,b){return a.date<b.date?1:a.date>b.date?-1:0;});
    box.textContent='';
    if(!list.length&&document.querySelector('a.apost[href]')){ box.closest('section').style.display='none'; return; }
    if(!list.length){ box.appendChild(el('p','', '곧 이 분야의 글을 소개해 드리겠습니다.')); return; }
    list.slice(0,9).forEach(function(it){
      var ok=/^https?:\/\//i.test(it.link||'')||it.page; var a=el(ok?'a':'div','apost');
      if(ok){a.href=it.link; if(!it.page){a.target='_blank';a.rel='noopener';}}
      a.appendChild(el('span','tag',it.src||'')); var bt=el('b','',it.title); if(it.date&&Date.now()-Date.parse(it.date)<=4*864e5){var nb=el('span','newb','N');bt.appendChild(nb);} a.appendChild(bt);
      if(it.summary) a.appendChild(el('small','',it.summary));
      a.appendChild(el('small','d',it.date)); box.appendChild(a);
    });
  });
})();

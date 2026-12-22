/* Keep the desk in step with the record without changing the paper, the controls or their focus. */
;(function(root){
  'use strict';
  const practices=[4,1,2,5], letters=['z408','z340','z13','z32'];
  const narrow=matchMedia('(max-width:430px)'),forced=matchMedia('(forced-colors:active)');
  const $=selector=>document.querySelector(selector);
  const empty=()=>({memo:null,edge:null,ribbon:null});
  let current=null,scene,main,lamp,quill,wood,oil,ink,left,right,layoutFrame=0;

  function image(node,name){
    node.style.setProperty('--desk-image','url("art/desk-'+name+'.svg")');
  }
  function piece(kind,name,id){
    const el=document.createElement('span');
    el.className='deskArt';
    el.dataset.art=kind;
    el.setAttribute('aria-hidden','true');
    if(id!=null)el.dataset.item=id;
    if(name)image(el,name);
    return el;
  }
  function position(node,x,y){
    node.style.left=x+'px';
    node.style.top=y+'px';
  }
  function prepare(){
    scene=$('.scene');main=$('main');wood=$('.scene .wood');
    lamp=$('.scene .lamp');quill=$('.scene .quill');
    if(!scene||!main||!wood||!lamp||!quill)return false;
    left=piece('letters');right=piece('notes');oil=piece('oil');ink=piece('ink');
    scene.insertBefore(left,lamp);
    scene.insertBefore(right,lamp);
    lamp.append(oil);
    quill.after(ink);
    if(typeof ResizeObserver==='function'){
      // Realign the reflection in the resize frame, even when the quill's rotation changes.
      const observer=new ResizeObserver(layout);
      for(const item of [scene,main,lamp,quill])observer.observe(item);
    }
    return true;
  }

  function papers(leftIds,seals,notes,ribbons){
    left.replaceChildren();right.replaceChildren();
    leftIds.forEach((id,index)=>{
      const mail=piece('mail','mail-'+letters[id],id);
      position(mail,0,index*7);
      if(seals.includes(id))mail.append(piece('review','review-edge'));
      left.append(mail);
    });
    left.style.width='96px';
    left.style.height=(leftIds.length?22+(leftIds.length-1)*7:0)+'px';
    const top=ribbons.length?5:0;
    notes.forEach((id,index)=>{
      const memo=piece('memo','memo-p'+(practices.indexOf(id)+1),id);
      position(memo,0,top+(notes.length-1-index)*5);
      right.append(memo);
      // Chapter-end may be absent. Its static pencil line is reused for the first-play animation.
      root.DeskChapterEnd?.pencil?.(memo);
    });
    if(!notes.length&&ribbons.length){
      const backing=piece('backing','backing');
      position(backing,0,top);right.append(backing);
    }
    for(const id of ribbons){
      const ribbon=piece('ribbon','ribbon-'+(id+1),id);
      position(ribbon,8+id*16,0);right.append(ribbon);
    }
    right.style.width='72px';
    right.style.height=(top+(notes.length?50+(notes.length-1)*5:30))+'px';
  }

  // Insert between the flap (::before) and the existing seal. No new text or interactive elements.
  function edges(notes,opened,show){
    for(const envelope of document.querySelectorAll('#letters .letter')){
      const id=Number(envelope.dataset.doc);
      const fold=envelope.id==='dossiers'&&opened.length>0;
      const mail=envelope.querySelector('.mail');
      if(!mail)continue;
      const old=mail.querySelector('.deskArt');
      if(!show||(!notes.includes(id)&&!fold))old?.remove();
      else if(!old)mail.prepend(fold?piece('fold','small-fold'):piece('edge','small-memo',id));
    }
  }

  function active(){
    return current&&current.snapshot&&!forced.matches&&
      getComputedStyle(document.documentElement).getPropertyValue('--desk-art-ready').trim()==='1'&&
      !['cover','enter','recap','ending'].includes(current.view.phase)&&
      !document.body.matches('.opening,.finale')&&!$('#deskEnding[open]');
  }

  function layout(){
    if(layoutFrame)cancelAnimationFrame(layoutFrame);
    layoutFrame=0;
    if(!left)return;
    const on=active(),small=narrow.matches;
    edges(current.notes,current.opened,on&&small&&current.view.phase!=='post');
    if(!on||small){
      for(const el of [left,right,oil,ink])el.hidden=true;
      return;
    }
    const w=scene.clientWidth,h=scene.clientHeight,content=main.getBoundingClientRect();
    const light=lamp.getBoundingClientRect(),pen=quill.getBoundingClientRect();
    const start=wood.getBoundingClientRect().top+20;
    const guard=Array.from(document.querySelectorAll('header,#notice,#deskMarker,.outbound a'),
      e=>e.getBoundingClientRect()).filter(r=>r.width&&r.height);
    if(document.activeElement?.matches(':focus-visible'))guard.push(document.activeElement.getBoundingClientRect());
    // Keep twelve pixels beyond the six-pixel focus ring and the outermost painted edge.
    function place(node,x,y,width,room,obstacle){
      const height=parseInt(node.style.height,10);
      const ok=node.childElementCount&&room>=width+24&&y>=start&&y+height<=h-5&&
        (y>=obstacle.bottom+5||y+height<=obstacle.top-5)&&
        guard.every(r=>r.right+18<=x||r.left-18>=x+width||r.bottom+18<=y||r.top-18>=y+height);
      node.hidden=!ok;
      if(ok)position(node,x,y);
    }
    const l=content.left,r=w-content.right;
    const gap=(space,width)=>Math.min(24,space-width-6);
    const bottom=!current.notes.length;
    const notesHeight=parseInt(right.style.height,10);
    const y=bottom?pen.bottom+5:Math.min(start+50,pen.top-notesHeight-16);
    place(left,l-gap(l,96)-96,light.bottom+24,96,l,light);
    place(right,content.right+gap(r,72),y,72,r,pen);

    // The lamp already has a wrapper. The quill is a single image, so mirror its unrotated box
    // and CSS transform on the overlay, without duplicating the shadow or replacing the image.
    oil.hidden=light.width<140||!light.height;
    ink.hidden=quill.offsetWidth<120||!pen.height;
    if(!ink.hidden){
      const q=getComputedStyle(quill);
      Object.assign(ink.style,{width:q.width,height:q.height,left:q.left,top:q.top,
        transform:q.transform,transformOrigin:q.transformOrigin});
    }
  }
  function queueLayout(){
    if(current&&!layoutFrame)layoutFrame=requestAnimationFrame(layout);
  }
  function paint(snapshot,view={}){
    const notes=practices.filter(id=>snapshot?.practices?.includes(id));
    const opened=letters.map((_,i)=>i).filter(i=>snapshot?.opened?.includes(i));
    const seals=snapshot?.stamps||[],ribbons=[0,1,2].filter(id=>snapshot?.posts?.includes(id));
    const parked=view.phase==='case'&&$('#parked');
    const pile=opened.filter(i=>i!==view.held&&!(i===1&&parked));
    const key=JSON.stringify([pile,seals,notes,ribbons]);
    const previous=current;
    current={snapshot,view,notes,opened,key};
    if(!left&&!active())return empty();
    if(!left&&!prepare())return empty();
    if(!previous||previous.key!==key||!previous.ready)papers(pile,seals,notes,ribbons);
    current.ready=true;
    const count=notes.length+opened.length;
    image(ink,'ink-'+(count<3?'high':count<6?'mid':'low'));
    const hour=view.hour||document.body.dataset.hour;
    image(oil,'oil-'+(view.day?'dawn':['22:00','00:00','03:00'].includes(hour)?'midnight':'evening'));
    layout();
    const event=view.event;
    const id=event?.type==='practice'?event.id:view.stage;
    const post=event?.type==='post'?event.id:ribbons.at(-1);
    const find=(kind,id)=>right.hidden?null:right.querySelector('[data-art="'+kind+'"][data-item="'+id+'"]');
    return {memo:find('memo',id),edge:practices.includes(id)?$('#letters [data-doc="'+id+'"] .deskArt'):null,
      ribbon:find('ribbon',post)};
  }

  root.addEventListener('resize',queueLayout,{passive:true});
  root.addEventListener('scroll',queueLayout,{passive:true});
  root.addEventListener('focusin',queueLayout);
  forced.addEventListener('change',()=>{if(current)paint(current.snapshot,current.view)});
  root.DeskArt=Object.freeze({paint});
})(globalThis);

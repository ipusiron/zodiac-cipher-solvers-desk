/* A film on the same desk. It receives four postmarks and an optional player credit.
   All positions, light levels and sounds follow one clock, including after a resize. */
window.DeskEnding=(()=>{
  'use strict';
  const duration=32;
  const cues=[
    [.18,'paper',.42],[.55,'paper',.38],[.92,'paper',.45],[1.29,'paper',.5],[1.86,'endBird',.65],
    ...[3,3.75,4.5,5.25].map(at=>[at,'endFold',.86]),
    [6.21,'endStack'],[7.1,'paper',.65],[9.2,'endSleeve'],[11.13,'endFold'],
    [12.65,'endCord',.7],[13.58,'endCord'],[15.23,'pen',.52],[15.91,'endDrawer'],
    [17.5,'endKeys',.85],[28.35,'endFlame'],[29.81,'endBird']
  ];
  const mix=(a,b,u)=>a+(b-a)*u;
  const progress=(s,a,b)=>Math.min(1,Math.max(0,(s-a)/(b-a)));
  const ease=(s,a,b)=>{const u=progress(s,a,b);return u*u*(3-2*u)};
  const move=(el,value)=>el.setAttribute('transform',value);
  const fade=(el,value)=>el.style.opacity=value;
  const at=(x,y,k=1,r=0)=>'translate('+x+' '+y+') rotate('+r+') scale('+k+')';
  const file=(name,x,y,w,h,layer='')=>'<image href="art/'+name+'.svg'+layer+'" x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'"/>';
  const credit=(role,name)=>'<div class="endCredit"><span>'+role+'</span><strong>'+name+'</strong></div>';

  function sheet(date,t){
    return `<g class="endCopy">
      <rect x="-127" y="-159" width="254" height="165" fill="#130e08" opacity=".3" rx="3" transform="translate(2 5)"/>
      <use href="#endHalf" y="-161"/>
      <text x="-7" y="-111" fill="#783726" font-size="24" class="endMono">${date}</text>
      <path d="M-102 -88H102" stroke="#906b3e"/>
      <path d="M-96 -66H87M-96 -53H67M-96 -40H94M-96 -27H32" stroke="#71604d" stroke-width="4" opacity=".6"/>
      <g class="endTurn">
        <use href="#endHalf"/>
        <path d="M-98 25H65M-98 39H96M-98 53H81M-98 80H91M-98 94H67" stroke="#71604d" stroke-width="4" opacity=".55"/>
        <g class="endReverse" transform="scale(1 -1) translate(0 -161)">
          <use href="#endHalf"/>
          <circle cx="0" cy="80" r="52" fill="none" stroke="#904125" stroke-width="2" opacity=".5"/>
          <circle cx="0" cy="80" r="47" fill="none" stroke="#904125" opacity=".55"/>
          <rect x="-104" y="55" width="208" height="49" rx="3" fill="#f6e4be" stroke="#b18863"/>
          <text x="0" y="87" class="endMono" font-size="23" fill="#843c26">${date}</text>
        </g>
        <rect class="endShade" x="-127" width="254" height="161" fill="#402011"/>
      </g>
      <path d="M-126 0H126" stroke="#ad854b" stroke-width="1.6"/>
      <text x="0" y="-13" class="endMono" font-size="11" fill="#735138">${t('写し','COPY')}</text>
    </g>`;
  }

  function artwork(t,dates,guide){
    return `<svg class="endArt" aria-hidden="true" viewBox="0 0 1100 640" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <linearGradient id="endPaper" x2=".6" y2="1"><stop stop-color="#fff5db"/><stop offset=".65" stop-color="#f2dfb7"/><stop offset="1" stop-color="#d7c092"/></linearGradient>
      <linearGradient id="endKraft" x2=".9" y2=".72"><stop stop-color="#f1cb85"/><stop offset=".5" stop-color="#dca360"/><stop offset="1" stop-color="#c68846"/></linearGradient>
      <radialGradient id="endGold"><stop stop-color="#fffcd4"/><stop offset=".25" stop-color="#e3b25e"/><stop offset=".7" stop-color="#936034"/><stop offset="1" stop-color="#382414"/></radialGradient>
      <radialGradient id="endLight"><stop stop-color="#fff5af"/><stop offset=".19" stop-color="#ffbd3b" stop-opacity=".82"/><stop offset="1" stop-color="#ff9820" stop-opacity="0"/></radialGradient>
      <pattern id="endGrain" width="160" height="160" patternUnits="userSpaceOnUse">${file('grain',0,0,160,160)}</pattern>
      <g id="endHalf">
        <rect x="-127" width="254" height="161" fill="url(#endPaper)" stroke="#a98758" rx="2"/>
        <rect x="-127" width="254" height="161" fill="url(#endGrain)" opacity=".46"/>
        <path d="M-114 9H114V151H-114Z" fill="none" stroke="#907c56" opacity=".72"/>
      </g>
      <g id="endStud">
        <circle cy="3" r="21" fill="#56301c"/>
        <circle r="20" fill="#9e4523" stroke="#622b14" stroke-width="1.5"/>
        <circle r="16" fill="none" stroke="#dc8d51" stroke-width="1.6"/>
        <circle r="7.6" fill="url(#endGold)" stroke="#4e2815"/><circle r="2.7" fill="#4e301e"/>
      </g>
      <g id="endLid">
        <path d="M0 0H405V10L328 98Q321 105 314 105H90Q81 105 76 98L0 10Z" fill="url(#endKraft)" stroke="#8c5529"/>
        <path d="M0 1H405L327 101H76Z" fill="url(#endGrain)" opacity=".32"/>
      </g>
    </defs>
    <g id="endLamp">
      ${file('lamp',0,0,220,350,'#cold')}
      <g id="endLightPool"><circle cx="110" cy="130" r="260" fill="url(#endLight)" opacity=".58"/>
        <ellipse cx="110" cy="129" rx="83" ry="115" fill="url(#endLight)" opacity=".85"/></g>
      <g id="endFlame">
        <path d="M-8 0C-27-23 1-36 -4-66C3-53 28-12 4 0Z" fill="#ffcd4e"/>
        <path d="M-6 0C-15-18 0-24 0-42Q21-6 4 0Z" fill="#fffdf0"/>
        <path d="M-5 0L0-10L5 0" fill="#ed8924"/>
      </g>
    </g>
    <g id="endBundle">
      <g id="endBack">
        <path id="endShadow" fill="#1d0b09" opacity=".42"/>
        <rect width="405" height="257" rx="2" fill="#825030"/>
        <g id="endOpen"><use href="#endLid" transform="scale(1 -1)"/>
        <path d="M0 0H405L327 -101H76Z" fill="#703d1a" opacity=".32"/>
        <use href="#endStud" x="203" y="-73"/></g>
      </g>
      ${dates.map(d=>sheet(d,t)).join('')}
      <g id="endPocket">
        <path d="M0 0H405V257H0Z" fill="url(#endKraft)" stroke="#92532b" stroke-width="1.4"/>
        <path d="M0 3L141 131L0 255M405 3L264 131L405 255" stroke="#9c6139" fill="none"/>
        <path d="M0 257V245L113 141H292L405 245V257Z" fill="#eab874" fill-opacity=".42" stroke="#9b6136"/>
        <rect width="405" height="257" fill="url(#endGrain)" opacity=".32"/>
        <path d="M0 1H405" stroke="#ffe6ac" stroke-width="3"/>
        <g transform="translate(19 177)">
          <rect width="138" height="60" rx="2" fill="#f9e3b4" stroke="#a86b40"/>
          <text x="69" y="25" font-size="17" font-weight="bold" fill="#422f24">${t('資料の写し','FILE COPIES')}</text>
          <path d="M12 32H126" stroke="#9a6541"/>
          <text x="69" y="50" class="endMono" font-size="14" fill="#63381e">1969 – 1970</text>
        </g>
        <g id="endFlap">
          <use href="#endLid" y="4" style="filter:brightness(.65)"/><use href="#endLid"/>
        </g>
        <g fill="none" stroke="#8e2719" stroke-linecap="round" stroke-width="5.5" class="endTwine">
          <path id="endWrap" d="M203 175L193 77C189 48 222 50 216 78L191 170C185 198 223 198 215 169L191 79C184 53 220 49 215 77L198 163Q194 181 210 189"/>
          <path id="endTail"/>
        </g>
        <use href="#endStud" x="203" y="175"/>
        <use id="endButton" href="#endStud" x="203" y="73"/>
      </g>
    </g>
    <g id="endQuill">
      ${file('quill',0,0,180,380,'#ink')}
      <g id="endFeather">${file('quill',0,0,180,380,'#pen')}</g>
      <g id="endPlug"><rect x="50" y="266" width="52" height="21" rx="4" fill="#3d220e" stroke="#2f180b"/>
        <rect x="49" y="273" width="54" height="9" rx="3" fill="url(#endGold)"/>
        <ellipse cx="76" cy="267" rx="26" ry="6" fill="url(#endGold)"/></g>
    </g>
    ${guide?'<g id="endFriend">'+file('guide',-41,-41,82,82)+'</g>':''}
    </svg>`;
  }

  // The hinge lies along y = 0. The folded side changes face halfway through the turn.
  function compose(root){
    const get=id=>root.querySelector('#end'+id);
    const art=root.querySelector('.endArt'), sky=root.querySelector('.endSky');
    const copies=Array.from(root.querySelectorAll('.endCopy'),group=>({
      group,turn:group.querySelector('.endTurn'),back:group.querySelector('.endReverse'),shade:group.querySelector('.endShade')
    }));
    const lamp=get('Lamp'),flame=get('Flame'),light=get('LightPool'),quill=get('Quill'),friend=get('Friend');
    const feather=get('Feather'),plug=get('Plug'),bundle=get('Bundle'),back=get('Back'),pocket=get('Pocket');
    const shadow=get('Shadow'),flap=get('Flap'),open=get('Open'),button=get('Button');
    const rope=get('Wrap'),tail=get('Tail'),length=rope.getTotalLength();
    const credits=Array.from(root.querySelectorAll('.endCredit'));
    const roll=root.querySelector('.endRoll'),line=root.querySelector('.endLine');
    const phone=matchMedia('(max-aspect-ratio: 5/4)');
    let portrait,topSheet=-1,wrapTime=-1;
    function fold(s,small){
      const stack=ease(s,6,6.2);
      const lift=ease(s,6.92,8.44),insert=ease(s,9.14,10.54);
      const tap=[6.03,6.265].reduce((v,a)=>v+Math.sin(Math.PI*progress(s,a,a+.23)),0);
      // Lift the sheet that is turning above the other three, below the pocket.
      const current=Math.floor((s-3)/.75);
      if(current>=0&&current<copies.length&&topSheet!==current){
        bundle.insertBefore(copies[current].group,pocket);
        topSheet=current;
      }
      copies.forEach(({group,turn,back,shade},i)=>{
        const start=3+i*.75;
        const settle=ease(s,.08+i*.37,.8+i*.37);
        const u=ease(s,start,start+.63),v=ease(s,start+.25,start+.93);
        const offset=i-(copies.length-1)/2;
        const startX=small?203+(i%2-.5)*190:203+offset*145;
        const startY=small?53+Math.floor(i/2)*211:105+offset*offset*12;
        const x=mix(startX,203+offset*4*(1-stack),v);
        const travel=small?91:162;
        const y=mix(startY-62*(1-settle),194-5*i*(1-stack),v)
          -tap*14-lift*travel+insert*(travel+21);
        const r=mix(small?(i%2?4:-4):offset*7,offset*3*(1-stack),v);
        move(group,at(x,y,mix(small ? .59 : .66,1.15,v),r));
        fade(group,settle*(1-ease(s,10.52,10.72)));
        const angle=Math.PI*u;
        move(turn,'skewX('+(-6*Math.sin(angle))+') scale(1 '+Math.cos(angle)+')');
        fade(back,u>.5?1:0);
        fade(shade,.54*Math.sin(angle));
      });
    }
    function wrap(s,day){
      // The cord is at rest before the envelope arrives and again until sunrise.
      const time=s<7?0:s>14.8&&s<25.8?15:s>=30?30:s;
      if(wrapTime===time)return;
      wrapTime=time;
      const arrival=ease(s,7.05,8.87);
      for(const part of [back,pocket]){
        move(part,at(0,700*(1-arrival)));
        fade(part,ease(s,7.15,7.94));
      }
      shadow.setAttribute('d','M0 2H405L'+(417-46*day)+' '+(269+23*day)+'H'+(10-50*day)+'Z');
      const lid=-Math.cos(Math.PI*ease(s,10.9,12.07));
      move(open,'scale(1 '+Math.max(0,-lid)+')');
      for(const part of [flap,button])move(part,'scale(1 '+Math.max(0,lid)+')');
      // The loose end follows the winding point under the two cardboard discs.
      const wind=ease(s,12.2,14.36),settle=ease(s,14.29,14.79);
      const d=wind*length,point=rope.getPointAtLength(d);
      rope.setAttribute('stroke-dasharray',d+' '+(length+1));
      const reach=184-80*wind-19*settle, bend=38+26*Math.sin(4*Math.PI*wind);
      tail.setAttribute('d','M'+point.x+' '+point.y+'c'+reach*.45+' '+bend+' '+reach*.7+' -48 '+reach+' '+(-4-10*wind+13*settle));
    }
    return (s,still)=>{
      const small=phone.matches;
      if(portrait!==small){
        portrait=small;
        art.setAttribute('viewBox',small?'0 0 420 720':'0 0 1100 640');
      }
      const day=ease(s,25.8,29.9),burn=1-ease(s,26.1,28.65),park=ease(s,14.95,16.94);
      fade(sky,day);
      root.style.setProperty('--daylight',day);
      move(lamp,small?at(2,54,.49,-3):at(26,121,1,-3));
      fade(light,burn*(.92+.047*Math.sin(3*s)+.03*Math.sin(8*s)));
      move(flame,at(110,156,1,2*Math.sin(5*s))+' scale('+Math.sqrt(burn)+' '+burn*(1+.06*Math.sin(6*s))+')');
      fade(flame,Math.min(1,burn*5));
      const scale=small?mix(.79,.68,park):mix(1.1,.97,park);
      const centerX=small?210:mix(550,460,park);
      const centerY=small?mix(380,350,park):mix(358,365,park);
      move(bundle,at(centerX,centerY,scale,-5*ease(s,6.86,8.8))+' translate(-203 -127)');
      if(s<11)fold(s,small);
      else for(const copy of copies)fade(copy.group,0);
      wrap(s,day);
      const lift=ease(s,15,15.48),put=ease(s,15.37,16.38),cap=ease(s,15.65,16.03);
      move(quill,small?at(327,64,.47,6):at(917,216,.9,6));
      move(feather,'translate('+(362*put)+' '+(-54*lift+90*put)+') rotate('+(62*put)+' 76 287)');
      fade(feather,1-ease(s,15.99,16.36));
      move(plug,at(0,-62*(1-cap)));
      fade(plug,ease(s,15.61,15.86));
      if(friend){
        const swim=ease(s,14.5,22.77);
        const x=small?mix(215,140,swim):mix(855,245,swim);
        const y=small?mix(142,167,swim):mix(152,184,swim);
        move(friend,at(x,y-Math.sin(swim*Math.PI)*(small?32:66)+6*Math.sin(s*2)*(1-day),small ? .73 : 1.05,3*Math.sin(s*2)));
        fade(friend,.99-.18*day);
      }
      fade(roll,still?1:ease(s,17,17.7)*(1-ease(s,25.7,26.4)));
      credits.forEach((card,i)=>{
        const span=9/credits.length, start=17+i*span, last=i===credits.length-1;
        const rise=ease(s,start,start+.83),leave=ease(s,start+span-.62,start+span);
        fade(card,still?1:rise*(last?1:1-leave));
        card.style.transform=still?'none':'translateY('+(48*(1-rise)-(last?0:32*leave))+'px)';
      });
      // Leave the complete line on its own before offering the three exits.
      fade(line,still?1:ease(s,29.6,30.65));
    };
  }

  let resetPlayer=null;
  function show({t,dates,guide,calm,sound,home,others,playerName=''}){
    if(document.getElementById('deskEnding'))return;
    const dialog=document.createElement('dialog');
    dialog.id='deskEnding';
    dialog.setAttribute('aria-label',t('灯りを消すころ','When the lamp goes out'));
    dialog.innerHTML=`
      <div class="endStage" aria-hidden="true">
        <div class="endWindow"><div class="endSky"></div><div class="endBay"></div></div>
        <div class="endDesk"></div>${artwork(t,dates,guide)}
      </div>
      <div class="endCommands">
        <button type="button" id="endSound"></button>
        <button type="button" id="endHold" autofocus></button>
        <button type="button" id="endSkip">${t('スキップ','Skip')}</button>
      </div>
      <div class="endText">
        <div class="endRoll">
          <img src="art/rose.svg" alt="">
          ${credit(t('企画・制作','Created by'),'IPUSIRON')}
          ${guide?credit(t('案内','Guide'),t('ミジンコ','Daphnia')):''}
          <div class="endCredit endPlayer"><span>${t('今夜、この机に向かった人','At the desk tonight')}</span><strong dir="auto"></strong></div>
        </div>
        <h2 class="endLine" tabindex="-1"><span>${t('夜が明けても、','Dawn breaks.')}</span>${t('',' ')}<span>${t('問いは残る。','Questions remain.')}</span></h2>
      </div>
      <div class="endActions" hidden>
        <button type="button" class="primary" id="endHome">${t('表紙へ','Title page')}</button>
        <button type="button" id="endRecord">${t('記録を見る','Your record')}</button>
        <button type="button" id="endOthers">${t('別の手紙へ','Other letters')}</button>
      </div>
      <p class="sr" role="status" aria-atomic="true"></p>`;
    const q=css=>dialog.querySelector(css);
    const player=q('.endPlayer');
    player.lastElementChild.textContent=playerName||t('あなた','You');
    const pause=q('#endHold'),audio=q('#endSound'),words=q('.endLine'),roll=q('.endRoll');
    const pref=matchMedia('(prefers-reduced-motion: reduce)');
    const control=q('.endCommands'),announce=q('[role=status]');
    let request=0,elapsed=0,base=0,cue=0,paused=false,done=false,disposed=false;
    const descriptions=[
      [0,t('夜明けの机に4通の写しが並びます。','Four copies lie on the desk at dawn.')],
      [3,t('手紙を折り、端をそろえます。','The papers fold and settle into a stack.')],
      [7,t('写しを大きな封筒にしまいます。','The copies slide into a large envelope.')],
      [11,t('ひもを八の字にかけます。','A cord closes the envelope in a figure eight.')],
      [15,t('羽根ペンをしまいます。','The quill is put away.')],
      ...Array.from(roll.querySelectorAll('.endCredit')).map((el,i,list)=>[17+i*9/list.length,el]),
      [26,t('ランプの火が消え、朝日が机を照らします。','The flame goes out. Morning light falls across the desk.')]
    ];
    let spoken=0;
    const describe=el=>el.firstElementChild.textContent+'　'+el.lastElementChild.textContent;
    resetPlayer=()=>{
      player.lastElementChild.textContent=t('あなた','You');
      if(!done&&descriptions[spoken-1]?.[1]===player)announce.textContent=describe(player);
    };
    function labels(){
      pause.textContent=paused?t('再生','Resume'):t('一時停止','Pause');
      audio.textContent=t('音','Sound')+' '+(Foley.enabled?'ON':'OFF');
      audio.setAttribute('aria-pressed',String(Foley.enabled));
    }
    labels();
    document.body.append(dialog);
    dialog.showModal();
    const draw=compose(dialog);
    const stop=()=>{cancelAnimationFrame(request);Foley.stop()};
    function finish(still=false){
      if(done)return;
      stop();done=true;elapsed=duration;
      dialog.classList.add('endComplete');
      dialog.classList.toggle('endStill',still);
      draw(duration,still);
      control.hidden=true;
      q('.endActions').hidden=false;
      roll.hidden=!still;
      roll.removeAttribute('aria-hidden');
      words.removeAttribute('aria-hidden');
      announce.textContent=still?descriptions.at(-1)[1]:'';
      words.focus({preventScroll:true});
    }
    function frame(now){
      if(done||paused||disposed)return;
      elapsed=Math.max(0,(now-base)/1000);
      if(elapsed>=duration){finish();return}
      draw(elapsed,false);
      while(cue<cues.length&&elapsed>=cues[cue][0]){
        const [when,event,gain]=cues[cue++];
        if(elapsed-when<.45)Foley.play(event,gain);
      }
      while(spoken<descriptions.length&&elapsed>=descriptions[spoken][0]){
        const item=descriptions[spoken++][1];
        announce.textContent=typeof item==='string'?item:describe(item);
      }
      request=requestAnimationFrame(frame);
    }
    function hold(){
      if(done||disposed)return;
      paused=!paused;labels();
      if(paused)stop();
      else{
        base=performance.now()-elapsed*1000;
        request=requestAnimationFrame(frame);
      }
    }
    const hide=()=>{if(document.hidden&&!paused)hold()};
    const reduce=()=>{if(pref.matches)finish(true)};
    const resize=()=>draw(elapsed,dialog.classList.contains('endStill'));
    function close(next){
      if(disposed)return;
      disposed=true;stop();resetPlayer=null;
      document.removeEventListener('visibilitychange',hide);
      window.removeEventListener('resize',resize);
      window.removeEventListener('pagehide',dismiss);
      window.removeEventListener('popstate',dismiss);
      pref.removeEventListener('change',reduce);
      dialog.close();dialog.remove();
      if(next)next();
    }
    const dismiss=()=>close();
    dialog.oncancel=event=>{
      event.preventDefault();
      if(done)dismiss();else finish();
    };
    dialog.onkeydown=event=>{
      if(event.code==='Space'&&!done&&!event.target.closest('button')){
        event.preventDefault();if(!event.repeat)hold();
      }
    };
    audio.onclick=()=>{sound(!Foley.enabled);labels()};
    pause.onclick=hold;
    q('#endSkip').onclick=()=>finish();
    q('#endHome').onclick=()=>close(home);
    q('#endRecord').onclick=dismiss;
    q('#endOthers').onclick=()=>close(others);
    document.addEventListener('visibilitychange',hide);
    window.addEventListener('resize',resize);
    window.addEventListener('pagehide',dismiss);
    window.addEventListener('popstate',dismiss);
    pref.addEventListener('change',reduce);
    stop();
    if(calm||pref.matches){finish(true);return}
    words.setAttribute('aria-hidden','true');
    roll.setAttribute('aria-hidden','true');
    base=performance.now();
    frame(base);
  }

  return Object.freeze({show,resetName:()=>resetPlayer?.()});
})();

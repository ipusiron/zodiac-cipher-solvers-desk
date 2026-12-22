// The case files are a historical interlude. Their reading order is independent
// of the numbered practice papers and their results.
window.CaseNight=(()=>{
  'use strict';
  const dates=['1969.07.31','1969.11.08','1970.04.20','1970.06.26'];
  const ids=['Z408','Z340','Z13','Z32'];
  const papers=['Vallejo Times-Herald','San Francisco Examiner','San Francisco Chronicle'];
  // Japanese pages show the newspaper names in katakana, with the English name beneath.
  const papersJa=['バレーホ・タイムズ・ヘラルド','サンフランシスコ・エグザミナー','サンフランシスコ・クロニクル'];
  // 'crib' tries the Hardens' guessed words between the three pages and their answer.
  const scenes=['intro','papers','crib','hardens','hold','name','nameNote','letter','map','return'];
  const clocks=['19:30','20:00','20:00','20:00','21:00','22:00','22:00','00:00','00:00','03:00'];
  const dossier=[-1,0,0,0,1,2,2,3,3,1];
  // The desk records progress with these numbers. The guess shares the number of the three pages,
  // so saved progress and the desk's thresholds keep their meaning.
  const steps={intro:0,papers:1,crib:1,hardens:2,hold:3,name:4,nameNote:5,letter:6,map:7,return:8};
  // Z408 as transcribed in data_out/z408.json. The symbols are in the order of the message.
  const z408={
    ct:"9%P/Z/UB%kOR=pX=BWV+eGYF69HP@K!qYeMJY^UIk7qTtNQYD5)S(/9#BPORAU%fRlqEk^LMZJdr\\pFHVWe8Y@+qGD9KI)6qX85zS(RNt!YElO8qGBTQS#BLd/P#B@XqEHMU^RRkcZKqpI)Wq!85LMr9#BPDR+j=6\\N(eEUHkFZcpOVWI5+tL)l^R6HI9DR_TYr\\de/@XJQAP5M8RUt%L)NVEKH=GrI!Jk598LMlNA)Z(PzUpkA9#BVW\\+VTtOP^=SrlfUe67DzG%%IMNk)ScE/9%%ZfAP#BVpeXqWq_F#8c+@9A9B%OT5RUc+_dYq_^SqWVZeGYKE_TYA9%#Lt_H!FBX9zXADd\\7L!=q_ed##6e5PORXQF%GcZ@JTtq_8JI+rBPQW6VEXr9WI6qEHM)=UIk",
    key:{"9":"I","%":"L","P":"I","/":"K","Z":"E","U":"I","B":"L","k":"I","O":"N","R":"G","=":"P","p":"E","X":"O","W":"E","V":"B","+":"E","e":"C","G":"A","Y":"U","F":"S","6":"E","H":"T","@":"S","K":"S","!":"O","q":"M","M":"H","J":"F","^":"N","I":"T","7":"S","T":"O","t":"R","N":"E","Q":"F","D":"N","5":"T",")":"H","S":"A","(":"N","#":"L","A":"W","f":"D","l":"A","E":"E","L":"T","d":"O","r":"R","\\":"R","8":"A","z":"D","c":"V","j":"X","_":"Y"}
  };
  const plain=[...z408.ct].map(c=>z408.key[c]).join('');
  // Word spaces are added for reading. The spelling is what the key gives, errors included.
  const message='I LIKE KILLING PEOPLE BECAUSE IT IS SO MUCH FUN IT IS MORE FUN THAN KILLING WILD GAME IN THE FORREST '+
    'BECAUSE MAN IS THE MOAT DANGEROUE ANAMAL OF ALL TO KILL SOMETHING GIVES ME THE MOAT THRILLING EXPERENCE '+
    'IT IS EVEN BETTER THAN GETTING YOUR ROCKS OFF WITH A GIRL THE BEST PART OF IT IA THAE WHEN I DIE I WILL BE REBORN IN PARADICE '+
    'SND ALL THE I HAVE KILLED WILL BECOME MY SLAVES I WILL NOT GIVE YOU MY NAME BECAUSE YOU WILL TRY TO SLOI DOWN OR STOP '+
    'MY COLLECTING OF SLAVES FOR MY AFTERLIFE';
  const tail=plain.slice(-18);
  if(message.replaceAll(' ','')+tail!==plain)throw new Error('Z408 text does not match its key');
  // E with the key, over all 408 symbols, as the count of 16 for the commonest symbol is.
  const eSigns=Object.keys(z408.key).filter(c=>z408.key[c]==='E');
  const eCount=[...plain].filter(c=>c==='E').length;
  const countOf=c=>z408.ct.split(c).length-1;
  const eMost=Math.max(...eSigns.map(countOf));
  // The commonest symbol: q, 16 times, which stood for M.
  const topSign=[...new Set(z408.ct)].reduce((a,b)=>countOf(b)>countOf(a)?b:a);
  const eWords=['zero','one','two','three','four','five','six','seven','eight','nine','ten'];
  // Ink mirrors lowercase-like IDs, so the backslash (R) would copy the K symbol "/".
  // These three follow the scans instead: a backslash, a bar over Λ, and an I with curled ends.
  const ownSigns={
    '\\':'<path d="M-6 -8L6 8"/>',
    '=':'<path d="M-8 -7H8M-6 8L0 -7 6 8"/>',
    '!':'<path d="M-6 -5Q-6 -8 -2 -8H2Q6 -8 6 -5M0 -8V8M-6 5Q-6 8 -2 8H2Q6 8 6 5"/>'
  };
  const signId=c=>'zs'+c.charCodeAt(0);
  let spriteCache='';
  function sprite(){
    if(!spriteCache)spriteCache='<svg class="zSprite" aria-hidden="true" focusable="false"><defs>'+[...new Set(z408.ct)].map(c=>{
      const drawn=Ink.icon(c);
      const shape=ownSigns[c]?'<g fill="none" stroke="currentColor" stroke-width="2.15" stroke-linejoin="round" stroke-linecap="round">'+ownSigns[c]+'</g>':
        drawn.slice(drawn.indexOf('<g'),drawn.lastIndexOf('</svg>'));
      return '<symbol id="'+signId(c)+'" viewBox="-12 -12 24 24">'+shape+'</symbol>';
    }).join('')+'</defs></svg>';
    return spriteCache;
  }
  const glyph=c=>'<svg class="zs" aria-hidden="true" focusable="false" viewBox="-12 -12 24 24"><use href="#'+signId(c)+'" x="-12" y="-12" width="24" height="24"/></svg>';
  // One symbol drawn whole, for the archive's Z408 key (CaseNight.sign): glyph() needs the sprite in the same page, and
  // a second sprite in the box would repeat its ids (zs…). The same shapes as the page, ownSigns' three included.
  function drawSign(c){
    if(!ownSigns[c])return Ink.icon(c);
    return '<svg class="ideogram" aria-hidden="true" focusable="false" viewBox="-12 -12 24 24"><g fill="none" stroke="currentColor" stroke-width="2.15" stroke-linejoin="round" stroke-linecap="round">'+ownSigns[c]+'</g></svg>';
  }
  const safeSign=c=>c.replace(/[&<>"]/g,m=>'&#'+m.charCodeAt(0)+';');
  // A number and its unit stay on one line (table.css .unbroken).
  const nb=s=>'<span class="unbroken">'+s+'</span>';
  // The same for text set as plain text (a status line, or a whole scene once it is drawn): each number with its
  // Japanese unit is wrapped afterwards. The units are those of table.js's keepUnits, so the two files agree (H29).
  // Longer units come first (行目 before 行, 日後 before 日). Dates and ranges stay whole too (V2-02).
  const unitRun=/\d+年\d+月(?:\d+日)?|\d+月\d+日|(?:\d+[〜～・])?\d+(?:文字目|行目|列目|番目|通目|字目|組目|本目|つ目|か所|か月|種類|週間|万通り|文字|行|列|回|組|個|マス|日後|日間|日前|日|年|月|通|つ|人|番|字|語|本|枚|紙|社|歳)/g;
  function keepUnits(el){
    const walk=document.createTreeWalker(el,NodeFilter.SHOW_TEXT),found=[];
    // Text set straight into a flex or grid box (a button with its arrow, a row of parts) stays as it is: a span cut
    // out of it would become an item of its own and stand apart from its words. A button counts as one even while it
    // is hidden (display none): the crib's "8月8日、…" button is drawn hidden and shown flex after the third word.
    const loose=node=>node.parentElement.tagName==='BUTTON'||/flex|grid/.test(getComputedStyle(node.parentElement).display);
    while(walk.nextNode()){
      const node=walk.currentNode;
      if(!node.parentElement.closest('.unbroken,[lang="en"]')&&node.data.match(unitRun)&&!loose(node))found.push(node);
    }
    for(const node of found)for(const m of [...node.data.matchAll(unitRun)].reverse()){
      const run=node.splitText(m.index);
      run.splitText(m[0].length);
      const span=document.createElement('span');
      span.className='unbroken';
      run.replaceWith(span);span.append(run);
    }
  }
  function restore(v){
    const at=scenes.includes(v?.at)?v.at:'intro';
    const parts=Number.isInteger(v?.parts)&&v.parts>=0&&v.parts<=7?v.parts:0;
    return {at,parts};
  }
  function night(at){return clocks[scenes.indexOf(at)]}
  function name(at,t){
    const ix=dossier[scenes.indexOf(at)];
    return at==='return'?t('最終章へ','Return to Z340'):ids[ix]||t('事件編　はじめに','Case files · Introduction');
  }
  function register(t,progress,finished){
    const solved=t('解読済','Solved'),examined=t('調査済・未解読','Reviewed · unsolved'),unread=t('未調査','Not reviewed');
    return ids.map((id,i)=>{
      const done=i===1?finished:progress>=[2,8,5,7][i];
      const parked=i===1&&!done&&progress>=4;
      const status=done?(i===0?t('本文は解読済','Main text solved'):i===1?solved:examined):parked?t('保留','Set aside'):unread;
      return {id,date:dates[i],status,ink:done?(i<2?'green':'amber'):parked?'red':''};
    });
  }
  function stamp(info){return '<strong class="caseStamp '+info.ink+'">'+info.status+'</strong>'}
  // Use one civil calendar for postmarks, newspaper dates and the receipt.
  const received='1969.08.08';
  const dayNumber=value=>{
    const [y,m,d]=value.split('.').map(Number);
    return Date.UTC(y,m-1,d)/86400000;
  };
  const elapsed=(from,to)=>dayNumber(to)-dayNumber(from);
  const shortDate=value=>value.split('.').slice(1).map(Number).join('/');
  const stampDate=value=>'<time datetime="'+value.replaceAll('.','-')+'">'+value+'</time>';
  function changeLabel(first,second){
    return '<button type="button" class="timeTurn"><span>'+first+'</span><span hidden>'+second+'</span>'+
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16l-4-4M20 17H4l4 4" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/></svg></button>';
  }
  function reflection(guide,words){
    // The words in one span: with the guide, the box is a row (its icon, then the words), and a number kept with its
    // unit must not become an item of the row.
    return '<div class="timeVoice'+(guide?' withFamiliar':'')+'"><span>'+words+'</span></div>';
  }
  function dateStrip(t,guide){
    const press=CaseArchive.reports(t)[0][0];
    const full=elapsed(dates[0],received),wait=elapsed(dates[0],press),after=full-wait;
    // The day the solution arrived, not the day it was found (the strip's own point): received, as in the timeline (V3-11).
    const labels=[t('消印','Mailed'),t('新聞掲載','In print'),t('回答を受領','Received')];
    const marks=[dates[0],press,received].map((date,i)=>
      '<div class="dayPin" style="--pin:'+100*elapsed(dates[0],date)/full+'%"><b>'+shortDate(date)+'</b><small>'+labels[i]+'</small></div>').join('');
    return '<section class="timeSlip newsDays" style="--wait:'+100*wait/full+'%">'+
      '<h3>'+t('「8日後」って、いつから？','Eight days after what?')+'</h3>'+
      '<div class="timeSub">'+t('1969年、新聞社に回答が届くまで','1969: the days until the solution reached the newspaper')+'</div>'+
      // The first place the case files use the word "postmark".
      '<p class="timeNote">'+t('消印は、郵便局が手紙を受け付けた日の印です。','A postmark shows the date the post office accepted the letter.')+'</p>'+
      '<div class="dayLine" aria-hidden="true">'+marks+
        '<div class="dayCount">'+Array.from({length:full},(_,i)=>'<i'+(i<wait?' class="beforePress"':'')+'></i>').join('')+'</div>'+
      '</div>'+
      '<div class="sr">'+t('7月31日に投函。8月2日に掲載。8月8日に新聞社が回答を受領。','Mailed July 31. Published August 2. The newspaper received the solution on August 8.')+'</div>'+
      '<div class="timeReadout" role="status" aria-atomic="true">'+
        '<div>'+t('消印の7月31日から数えると <b>'+full+'日後</b>','Counting from the July 31 postmark: <b>'+full+' days</b>')+'</div>'+
        '<div hidden>'+t('掲載の8月2日から数えると <b>'+after+'日後</b>','Counting from the August 2 article: <b>'+after+' days</b>')+'</div></div>'+
      changeLabel(t('新聞に載った日から数える','Count from publication'),t('消印の日から数える','Count from the postmark'))+
      // Shown from the start: the days count to the solution's arrival, not the time spent solving (that is what is
      // reported). One name for what arrived, in English as in Japanese (回答, rA-R8): the solution.
      '<p class="timeNote">'+t('この日付からわかるのは、回答が届いた日までです。','These dates tell us only when the solution arrived.')+'</p>'+
      '<div class="timeFinding" hidden>'+reflection(guide,guide?
        t('同じ8月8日なのに、2日短くなったね。新聞に載るまでの2日を外したからだよ。','It’s still August 8, but the count is two days shorter. It now skips the two days before the story appeared.'):
        t('回答が届いた日は同じです。差の2日は、投函から掲載までの期間です。','The solution arrived on the same date. The two-day difference is the time from mailing to publication.'))+
        '</div></section>';
  }
  function dawnReflection(t,guide){
    return reflection(guide,guide?
      t('12歳から63歳になるまでの時間を思い浮かべてみて。4通目までは、たった1年足らずだったんだね。','Think of being 12 when the first letter arrived and about 63 at the time of the 2020 report. The four letters came in less than a year.'):
      t('最初の消印から4通目までは1年足らず。2020年の報道までは約51年です。','Less than a year separates the four postmarks. About 51 years separate the first postmark from the 2020 report.'));
  }
  function yearsStrip(t,guide,dawn=false){
    const last=CaseArchive.reports(t)[2][0];
    const first=dates[0],fourth=dates[3];
    const span=elapsed(first,fourth),whole=elapsed(first,last);
    const percent=(100*span/whole).toFixed(1);
    const marks=dates.map((date,i)=>'<div class="yearPin" style="--pin:'+100*elapsed(first,date)/span+'%"><b>'+(i+1)+'</b><small>'+shortDate(date)+'</small></div>').join('');
    const horizon='<div class="longDates"><b>1969</b>'+
      [1980,2000].map(y=>'<b style="left:'+100*elapsed(first,y+'.01.01')/whole+'%">'+y+'</b>').join('')+'<b>2020</b></div>';
    const view='<div class="yearLine" aria-hidden="true"><div class="tenure">'+marks+'</div>'+horizon+
      '<div class="yearsTrack"><i></i></div></div>';
    const period=(end,n,hide)=>'<div class="timeSub"'+(hide?' hidden':'')+'><span>'+stampDate(first)+' – '+stampDate(end)+'</span><b>'+n.toLocaleString(t('ja-JP','en-US'))+t('日間',' days')+'</b></div>';
    const prompt=t('2020年の新聞まで広げたら、4つの印はどこに集まる？','Where will the four marks land if the line stretches to 2020?');
    const answer=t('最初の消印から4通目までの<span>'+span+'日間</span>は、全体の<b>約'+percent+'％</b>です。','All four postmarks fit in the first '+span+' days, just <b>'+percent+'%</b> of the line.');
    const thought=guide?
      t('離れていた印が、重なったね。同じ長さの線に、今度は51年分が入ってるんだ。','Those four marks look like one now. The dates stayed the same. We just changed the scale.'):
      t('同じ日付でも、年表の縮尺を変えると、4つの印が重なって見えます。','The dates stay the same. At this scale the four marks appear to overlap.');
    return '<section class="timeSlip mailYears" data-wide="'+dawn+'" style="--share:'+100*span/whole+'%">'+
      '<h3>'+ (dawn?t('夜明けに、もう一度あの4通を','The four letters, one last time'):t('4通の消印を並べてみると','How far apart were the letters?'))+'</h3>'+
      (dawn?'':period(fourth,span,false))+period(last,whole,!dawn)+
      '<div class="sr">'+dates.join(' / ')+'</div>'+view+
      (dawn?'<div class="timeReadout">'+answer+'</div>'+dawnReflection(t,guide):
        '<div class="timeReadout" role="status" aria-atomic="true"><div>'+prompt+'</div><div hidden>'+answer+'</div></div>'+
        changeLabel(t('2020年の新聞まで広げる','Extend to the 2020 report'),t('4通の消印に戻す','Zoom back to the letters'))+
        '<div class="timeFinding" hidden>'+reflection(guide,thought)+'</div>')+'</section>';
  }
  function turnTime(button,restoring=false){
    const card=button.closest('.timeSlip');
    card.classList.toggle('restoredTime',restoring);
    const wide=restoring||card.dataset.wide!=='true';
    card.dataset.wide=String(wide);
    const result=card.querySelector('.timeReadout');
    for(const pair of [button,result]){
      pair.children[0].hidden=wide;
      pair.children[1].hidden=!wide;
    }
    card.querySelectorAll('.mailYears > .timeSub').forEach((row,i)=>row.hidden=i===0?wide:!wide);
    card.querySelector('.timeFinding').hidden=!wide;
    if(!wide||restoring)return;
    // Keep the result with its illustration, including inside the scrollable timeline.
    const box=card.closest('dialog');
    const top=(box?.querySelector('.dialog-title')?.getBoundingClientRect().bottom??48)+8;
    const bottom=Math.min(innerHeight,box?.getBoundingClientRect().bottom??innerHeight)-10;
    const rect=card.getBoundingClientRect();
    const anchor=rect.height<=bottom-top?rect:result.getBoundingClientRect();
    const delta=Math.min(rect.bottom-bottom,anchor.top-top);
    if(delta>0){
      const still=document.body.classList.contains('calm')||matchMedia('(prefers-reduced-motion: reduce)').matches;
      (box||window).scrollBy({top:Math.ceil(delta),behavior:still?'instant':'smooth'});
    }
  }
  function pressCut(t,n){
    const [date,title,body]=CaseArchive.reports(t)[n];
    return '<aside class="pressSlip" aria-label="'+t('教材用の新聞切り抜き','Reconstructed clipping')+'">'+
      '<div class="mastLine"><b>San Francisco Chronicle</b><time>'+date+'</time></div>'+
      '<h3>'+title+'</h3><p>'+body+'</p>'+
      '<small>'+t('教材用に再構成した要約','Summary reconstructed for this game')+'</small></aside>';
  }
  function chronology(t){
    const news=CaseArchive.reports(t);
    const timeline='https://www.history.com/articles/the-zodiac-killer-a-timeline';
    const postmarks=['July 31, 1969','November 8, 1969','April 20, 1970','June 26, 1970'];
    const mail=i=>[dates[i],t('投函','Mailed'),ids[i],false,
      timeline+'#:~:text='+encodeURIComponent('postmarked '+postmarks[i]),t('HISTORY・消印','HISTORY · postmark')];
    const report=i=>[news[i][0],t('報道','Press'),news[i][1],true,news[i][3],news[i][4]];
    // Who the Hardens were, where they first appear in the timeline: readers who solved the cipher from the paper.
    const receipt=[received,t('受領','Received'),t('クロニクル紙が、暗号を解いた読者のハーデン夫妻から回答を受け取る','The Chronicle receives a solution from the Hardens, readers who solved the cipher'),false,
      'https://arxiv.org/pdf/2403.17350#page=3',t('論文の事件史・3頁','Case history · p. 3')];
    const rows=[mail(0),report(0),receipt,mail(1),report(1),mail(2),mail(3),report(2)];
    return '<section class="pressTrail"><h3>'+t('投函と報道の年表','Letters and news coverage')+'</h3>'+
      '<p>'+t('「投函」は手紙の消印の日付、「報道」はサンフランシスコ・クロニクル紙（新聞）に記事が載った日を示します。','A letter could make the news days after it was sent. Mailing dates come from postmarks. Press dates show when the San Francisco Chronicle, a newspaper, published each story.')+'</p>'+
      '<p class="sourceNotice">'+t('↗ は外部の出典です。新しいタブで開き、事件の写真や記述を含む場合があります。','Links marked ↗ open sources in new tabs. They may include images or details of the case.')+'</p>'+
      '<ol>'+rows.map(([date,tag,event,printed,url,source])=>'<li'+(printed?' class="printed"':'')+'><time datetime="'+date.replaceAll('.','-')+'">'+date+'</time><span>'+tag+'</span><strong>'+event+'</strong>'+
        // Read aloud with commas, not the middle dot, as the desk's other new-tab links (V3-23).
        '<a href="'+url+'" target="_blank" rel="noopener noreferrer" title="'+t('新しいタブで開く','Opens in a new tab')+'" aria-label="'+date+t('、',', ')+source.replace(/ · |・/g,t('、',', '))+t('、',', ')+t('新しいタブで開く','Opens in a new tab')+'">'+source+' ↗</a></li>').join('')+'</ol></section>';
  }
  function mailStatus(log,i,t,seals){
    const sealed=!!(seals&(1<<i));
    const tag=sealed?t('調査済','Reviewed'):log[i].ink==='red'?t('保留','Set aside'):'';
    return tag?'<em class="'+(sealed?'inked':'asideTag')+'">'+tag+'</em>':'';
  }
  function folioTab(log,i,t,seals){
    return '<span class="mail fileMail"><i></i>'+mailStatus(log,i,t,seals)+'</span>';
  }
  function ledger(list,t,seals,guide){
    return '<section class="caseLedger"><h2>'+t('夜明けの机に残った4通','Four letters at dawn')+'</h2>'+
      '<div class="caseChrono">'+t('投函順','In mailing order')+'</div>'+
      '<div class="morningMail">'+list.map((item,i)=>'<article class="caseRow">'+
        '<button class="dayPacket" data-day-letter="'+i+'" aria-label="'+t('資料箱で開く　'+item.id,'Inspect '+item.id+' in the archive')+'">'+
        folioTab(list,i,t,seals)+'<strong>'+item.id+'</strong></button>'+
        '<time>'+item.date+'</time>'+stamp(item)+'</article>').join('')+'</div>'+
      // wireStamp() moves the Z340 stamp here, next to the envelopes, when the desk offers one.
      '<div class="ledgerSeal"></div>'+
      // How the case stands, from the research for the blog hub (FBI 2007, NBC 2021, UPI 2018). No suspect is named.
      '<p class="ledgerNote">'+t('Z408と同じく、51年後に読めたZ340にも、書き手の名前はありませんでした。逮捕・起訴された人はおらず、事件は今も未解決です。',
        'Like Z408, the Z340 message, read 51 years later, did not name the writer. No one has been arrested or charged, and the case remains unsolved.')+'</p>'+
      '<p class="dayCaption">'+t('封筒を押すと、資料箱で原紙の複製を見られます。Z408とZ340の封筒では、［対応表］から［解読結果］と［解き方］に進めます。','Select an envelope to see a copy of the letter in the archive. For the solution and how it was found, open Z408 or Z340 and select its key.')+'</p>'+yearsStrip(t,guide,true)+'</section>';
  }
  function punch(t,id){
    return '<button type="button" class="stampHandle" id="caseSeal"><svg aria-hidden="true" viewBox="0 0 32 32">'+
      '<path d="M4 25h24v-6q0-3-5-3h-4v-2c0-2 3-4 3-7a6 6 0 0 0-12 0c0 3 3 5 3 7v2H9q-5 0-5 3Z" fill="currentColor"/>'+
      '<path d="M4 29h24" stroke="currentColor" stroke-width="2"/></svg>'+
      t(id+'に「調査済」の印を押す','Stamp '+id+' as reviewed')+'</button>';
  }
  // A stamp records the reader’s visit. It does not change a letter’s historical status.
  function wireStamp(root,t,id,commit){
    const button=root.querySelector('#caseSeal');
    if(!button)return;
    // On the record page, stamp Z340 right under the four envelopes, not below the timeline.
    const slot=root.querySelector('.ledgerSeal');
    if(slot&&id===1)slot.append(button);
    button.onclick=()=>{
      button.disabled=true;
      const painted=commit(id);
      const receipt=document.createElement('strong');
      receipt.className='inkReceipt justStamped';
      receipt.textContent=t(ids[id]+'　調査済',ids[id]+' · Reviewed');
      button.replaceWith(receipt);
      const next=root.querySelector('#caseNext')||receipt;
      if(next===receipt)receipt.tabIndex=-1;
      next.hidden=false;
      next.focus({preventScroll:true});
      next.scrollIntoView({block:'nearest'});
      painted?.();
    };
  }
  // A folded, schematic illustration, not a reproduction of the enclosed road map.
  function mapCard(t) {
    const lang = t('ja','en');
    const ink = '#173e40', coast = '#396863', water = '#b9d8d2', land = '#f9e9bf';
    const paper = '#fff3d3', rust = '#942f1d', gold = '#bd8d45';
    const areaName = t('サンフランシスコ湾','San Francisco Bay');
    const country = t('アメリカ合衆国','United States');
    const state = t('カリフォルニア州','California');
    const heading = t('Z32の手紙に同封された地図の略図','Sketch of the area on the map enclosed with Z32');
    const locatorText = t(
      'アメリカの西海岸にあるカリフォルニア州を拡大しました。州の海岸にある丸い点がサンフランシスコ湾です。',
      'California is on the west coast of the United States. The dot on the enlarged outline of California marks San Francisco Bay.'
    );
    const bayText = t(
      '湾の西にクロニクル紙のあるサンフランシスコ、向かいにオークランド、北にバレーホ。西の海は太平洋です。湾の東のディアブロ山には十字の印があり、上から時計回りに0、3、6、9と書かれています。',
      'San Francisco, home of the Chronicle, lies west of the bay, across from Oakland. Vallejo is to the north. The Pacific Ocean is to the west. East of the bay, a crosshair on Mount Diablo is marked 0, 3, 6 and 9, clockwise from the top.'
    );
    const label = (x,y,words,size=18,color=ink,halo=null) =>
      `<text x="${x}" y="${y}" font-size="${size}" fill="${color}"${halo ? ` stroke="${halo}" stroke-width="3.6" paint-order="stroke fill"` : ''}>${words}</text>`;
    const sheet = (name,height,title,description,drawing) =>
      `<svg class="z32Sheet ${name}" xmlns="http://www.w3.org/2000/svg" xml:lang="${lang}" aria-hidden="true" focusable="false" viewBox="0 0 360 ${height}" width="360" height="${height}" font-family="Meiryo, 'Yu Gothic', sans-serif" font-weight="700" text-anchor="middle" stroke-linejoin="round" stroke-linecap="round">
        <title>${title}</title><desc>${description}</desc>
        <rect width="360" height="${height}" fill="#fff"/>${drawing}
      </svg>`;
    // The same California outline appears twice. The leader and coastline still work in monochrome.
    const california = 'M8 0H41V25L78 62L76 68L79 72L75 79L76 85L54 88L52 82L45 76L43 72L36 70L32 66L23 64L22 57L18 53L14 44L16 40L12 37L10 31L7 27L6 22L2 17L5 10Z';
    const locator = sheet('z32Locator',160,country+' · '+state,locatorText,`
      <rect width="360" height="160" fill="${paper}"/>
      <g class="z32Fine" fill="none" stroke="${gold}" stroke-width="1">
        <path d="M8 30H161M199 30H352M180 6V58M180 102V154" stroke-dasharray="2 3"/>
        <path d="M4 12V4H12M348 4H356V12M4 148V156H12M348 156H356V148"/>
      </g>
      ${label(84,22,country,18)}
      ${label(275,22,state,18,rust)}
      <g fill="#e6d5a4" stroke="${coast}" stroke-width="1.3">
        <path d="M17 36L21 39L24 38L24 43L27 36L47 40L68 42L90 42L91 39L94 44L101 45L106 48L98 52L108 50L114 52L108 55L106 61L108 66L111 65L111 56L115 54L118 58L117 63L122 61L125 64L131 61L129 58L136 55L138 51L147 50L150 42L154 41L158 49L153 51L150 55L154 57L149 58L147 62L141 63L144 65L141 71L138 72L140 76L135 82L131 84L126 91L125 96L130 106L130 111L126 109L120 99L115 96L111 98L105 95L97 96L100 99L94 99L88 96L81 99L76 105L77 111L71 109L65 100L60 98L57 101L49 93L41 92L34.7 89.9L11.7 60L13 53L16 47Z"/>
        <path class="z32Fine" d="M12 97H37L65 107V123H12Z" stroke="#a38451" stroke-width=".8" stroke-dasharray="2 3" fill="none"/>
        <path transform="translate(6 0)" d="M14 101L20 99L25 101L25 108L31 111L36 116L32 115L25 111L22 113L21 109L16 114L9 116L14 112L10 110L12 106L9 104L14 105Z"/>
        <path d="M44 111l2 1M48 113l2 1M53 115l2 1M58 117l2 2-2 1-1-2Z"/>
      </g>
      <path class="z32State" d="${california}" transform="translate(9 60) scale(.34)" fill="#bb4929" stroke="#732717" stroke-width="3.5"/>
      <g fill="none" stroke="${rust}" stroke-width="1.6">
        <path d="M16 78H7V136H30"/>
        <path d="M169 80H183" stroke-width="3"/>
      </g>
      <polygon points="183,73 183,87 195,80" fill="${rust}"/>
      ${label(90,143,t('西海岸','West Coast'),18,rust)}
      <path class="z32State" d="${california}" transform="translate(240 34) scale(.94)" fill="#bd4c2a" stroke="#732717" stroke-width="1.7"/>
      <path class="z32Fine" d="M258 40H273V61L306 94" stroke="#fac880" fill="none" stroke-width="1.5"/>
      <path d="M244 70H214V113L222 121" stroke="${ink}" fill="none" stroke-width="1.8"/>
      <circle cx="253" cy="70" r="9" fill="${paper}" stroke="${ink}" stroke-width="1.5"/>
      <circle class="z32Point" cx="253" cy="70" r="5" fill="${ink}"/>
      ${label(270,139,areaName,18)}
      <path d="M270 144V149" stroke="${ink}" stroke-width="2.5"/>
      <polygon points="264,149 276,149 270,158" fill="${ink}"/>`);
    // An original shoreline sketch. The cross belongs to the mountain, not to the frame.
    const town = (x,y) =>
      `<circle class="z32Point" cx="${x}" cy="${y}" r="5" fill="${ink}" stroke="${paper}" stroke-width="1.8"/>`;
    const bay = sheet('z32Bay',216,areaName,bayText,`
      <rect width="360" height="216" fill="${water}"/>
      <g fill="${land}" stroke="${coast}" stroke-width="1.6">
        <path d="M-2 -2H362V218H225L215 205L214 198L202 188L198 173L185 162L179 150L165 140L163 134L154 128L158 121L152 113L154 103L150 98L154 90L151 83L143 80L146 72L139 68L147 64L151 58L162 56L168 52L178 55L188 53L194 57L211 54L217 49L231 53L226 45L215 43L208 38L198 42L190 48L179 50L169 46L162 49L161 42L159 47L151 48L145 44L134 42L123 47L114 47L112 54L116 63L125 67L125 76L130 80L122 83L121 94L115 98L116 104L109 107L114 114L108 117L98 112L93 105L80 101L77 95L67 93L60 81L49 79L43 71L36 72L27 64L20 64L27 58L19 47L16 39L7 34L-2 23Z"/>
        <path d="M103 218L100 201L94 184L101 177L98 165L102 157L97 136L99 125L106 122L115 124L121 129L120 139L126 146L127 154L135 161L142 175L154 181L156 189L169 191L180 202L189 208L194 218Z"/>
        <path d="M135 106l5 -4 3 4-4 3Z M138 125l3 -3 2 5-3 2Z" stroke-width="1"/>
      </g>
      <g class="z32Fine" stroke="#a57b42" fill="none" opacity=".40">
        <path d="M10 17L32 25L41 40L56 50L65 63L88 73L99 91M17 10L40 22L47 36L68 45L72 57L105 76L111 86M52 12L61 20L62 28"/>
        <path d="M237 8Q246 24 270 28T328 22Q342 24 357 36M240 85Q228 73 244 58T281 40M259 92Q250 64 282 53T337 59M265 104Q284 125 324 112T358 91M334 132L342 121L355 119M195 151L211 148L226 163L244 168M219 186L232 192M328 178L349 168"/>
        <path d="M10 72H215M172 144H220M70 40V92M144 60V138M216 7V104M288 166V182" stroke-dasharray="2 5"/>
      </g>
      <g class="z32Fine" stroke="#36746e" stroke-width="1.2" fill="none" opacity=".6">
        <path d="M13 80q6 4 12 0t12 0t12 0M25 86q6 4 12 0t12 0M30 189q5 3 10 0t10 0t10 0M40 195q5 3 10 0M125 114q4 2 8 0t8 0M151 161q4 2 8 0t8 0"/>
      </g>
      <g stroke="${ink}" stroke-width="1.5" fill="none">
        <path d="M137 24H151L164 37M112 131L96 142H82M164 125L179 136H206"/>
        <path d="M164 173L178 183H205" stroke="#175552"/>
      </g>
      ${town(164,37)}${town(112,131)}${town(164,125)}
      ${label(93,30,t('バレーホ','Vallejo'),18,ink,land)}
      ${lang==='ja' ? label(42,117,'太平洋',19,'#174e50',water) :
        label(43,108,'Pacific',18,'#174e50',water)+label(43,128,'Ocean',18,'#174e50',water)}
      ${label(223,125,t('オークランド','Oakland'),18,ink,land)}
      ${label(82,162,t('サンフランシスコ','San Francisco'),18,ink,paper)}
      ${label(82,182,t('クロニクル紙','Chronicle'),17,'#51422b',paper)}
      ${label(259,203,areaName,18,'#164a4e',paper)}
      <g fill="none" stroke="${rust}" stroke-width="2.8">
        <circle cx="301" cy="78" r="21"/>
        <path d="M301 48V108M271 78H331"/>
      </g>
      <g font-family="Georgia, 'Yu Mincho', serif">
        ${label(301,42,'0',22,rust)}${label(343,85,'3',22,rust)}
        ${label(301,130,'6',22,rust)}${label(259,85,'9',22,rust)}
      </g>
      ${label(296,155,t('ディアブロ山','Mt. Diablo'),18,rust,land)}
      <rect x="3" y="3" width="354" height="210" stroke="${coast}" stroke-width="1.2" fill="none"/>`);
    const lines = [
      t('バレーホの新聞社にZ408の一部が、','Vallejo’s paper got part of Z408.'),
      t('クロニクル紙にこの地図が届きました。','The map went to the Chronicle.'),
      t('山の十字は手紙の書き手が描きました。','The writer drew the crosshair.')
    ];
    return `<figure class="bayMap z32Map" lang="${lang}" aria-label="${heading}">
      <span class="sr">${locatorText} ${bayText}</span>
      ${locator}${bay}
      <figcaption>${lines.map(line=>'<span>'+line+'</span>').join(' ')}</figcaption>
    </figure>`;
  }
  // Z13 as Oranchak transcribes it: z is the crosshair, 0 the circled 8, [ the reversed-J-like symbol.
  // Repeats: A at 1 and 12, N at 3 and 11, the circled 8 at 5, 7 and 9, M at 8 and 13.
  const z13='AENz0K0M0[NAM',z13Signs=[...new Set(z13)];
  // A well-known proposal, the mascot of MAD magazine (not a real person). It puts F and M under the two Ns.
  const neuman='ALFREDENEUMAN';
  // Kept while the page is open, like the guess. Nothing here is saved.
  const nameTry={letters:{},neuman:false,open:false};
  const spots=s=>[...z13].flatMap((x,i)=>x===s?[i+1]:[]);
  const andList=list=>list.length<2?String(list[0]):list.slice(0,-1).join(', ')+' and '+list.at(-1);
  // Spoken names for the drawn symbols of Z13 and Z32. Uppercase IDs are drawn as the letter they look like.
  function signName(t,s){
    return ({z:t('丸に十字の記号','crosshair symbol'),'0':t('8が入った丸の記号','circled-8 symbol'),'[':t('逆Jのような記号','reversed-J symbol'),
      '9':t('三角の記号','triangle symbol'),'8':t('黒い三角の記号','filled-triangle symbol'),'|':t('縦線の記号','vertical-bar symbol'),
      '#':t('黒い四角の記号','filled-square symbol'),'%':t('半分が黒い四角の記号','half-filled square symbol'),'6':t('点の入った丸の記号','dotted-circle symbol'),
      k:t('左右が逆のKの記号','reversed-K symbol'),f:t('左右が逆のFの記号','reversed-F symbol'),'?':t('Ωのような記号','Ω-shaped symbol'),
      j:t('下が右に曲がったTの記号','hooked-T symbol')})[s]||
      t(s+'の形の記号',s+'-shaped symbol');
  }
  // Z32 as Oranchak transcribes it (zodiac.js, data_out/zodiacjs_ciphers.txt): 17 symbols on the first line of the
  // letter, 15 on the second. 29 kinds: C (1 and 26), the triangle (2 and 32) and O (6 and 14) appear twice, the rest once.
  const z32='C9J|#Ok[AMf8?ORTGX6FDVj%HCELzPW9';
  const twice=[...new Set(z32)].filter(s=>z32.split(s).length===3);
  const z32Spots=s=>[...z32].flatMap((x,i)=>x===s?[i+1]:[]);
  // Kept while the page is open, like the Z13 letters. Nothing here is saved. last: the press that found the third.
  const hunt={at:-1,found:[],all:false,last:false,focus:0,open:false};
  const huntReset=()=>Object.assign(hunt,{at:-1,found:[],all:false,last:false,focus:0,open:false});
  function huntNews(t){
    const others=new Set(z32).size-twice.length;
    const rest=t('ほかの'+others+'種類は1回ずつです。','The other '+others+' kinds appear once each.');
    if(hunt.all)return t('2回出てくる記号は、'+twice.map(s=>signName(t,s)).join('、')+'の3つです。'+rest,
      'The symbols that appear twice are '+andList(twice.map(s=>'the '+signName(t,s)))+'. '+rest);
    if(hunt.at<0)return '';
    const at=z32Spots(z32[hunt.at]);
    return (at.length>1?t('この記号は'+at.length+'回出てきます（'+at.join('番目と')+'番目）。','This symbol appears '+(at.length===2?'twice':at.length+' times')+': symbols '+andList(at)+'.'):
      t('この記号は1回だけです。','This symbol appears only once.'))+
      (hunt.last?t('2回出てくる記号は、この3つだけでした。'+rest,' Those are the only three symbols that appear twice. '+rest):'');
  }
  function huntTrial(t){
    const cells=[...z32].map((s,k)=>'<button type="button" class="hc" data-k="'+k+'" tabindex="'+(k===hunt.focus?0:-1)+'" aria-pressed="false" aria-label="'+
      t((k+1)+'番目　'+signName(t,s),'Symbol '+(k+1)+', '+signName(t,s))+'">'+Ink.icon(s)+'</button>').join('');
    return '<details class="nameTry signHunt" id="signHunt"'+(hunt.open?' open':'')+'><summary>'+t('同じ記号を探す','Find the symbols that repeat')+'</summary>'+
      // The notes above already say "only three appear twice": the task is to check it, not to find it out.
      '<p>'+t('記号を押すと、同じ記号に印が付き、何回出てくるかがわかります。'+nb('2回')+'出てくる記号を探して、本当に'+nb('3つ')+'だけか確かめよう。',
        'Select a symbol to mark every copy of it and see how many times it appears. Look for the symbols that appear twice, and check whether there really are only three.')+'</p>'+
      // Arrow keys move along the 32 symbols, so the row is one Tab stop.
      '<div class="huntLine" role="toolbar" aria-label="'+t('Z32の32個の記号','The 32 symbols of Z32')+'">'+cells+'</div>'+
      '<p class="nameStatus" id="huntStatus" role="status" aria-atomic="true"></p>'+
      '<p class="huntTally" id="mapHuntTally"></p>'+
      '<div class="nameActs"><button type="button" id="huntAll">'+t('2回出てくる記号をまとめて見る','Show every symbol that appears twice')+'</button></div>'+
      // Who Oranchak is, as in Z13's note: this box can be opened without Z13's.
      '<small class="nameSource">'+t('記号は、2020年にZ340を解いたチームの1人、デビッド・オランチャクが原紙から書き写したもの（転写）をもとに描き直しました。原紙では、'+nb('1行目')+'に'+nb('17個')+'、'+nb('2行目')+'に'+nb('15個')+'並んでいます。',
        'The symbols are redrawn from a transcription (a copy of the symbols in the original letter) by David Oranchak, one of the team that solved Z340 in 2020. The letter has 17 of them on its first line and 15 on its second.')+'</small></details>';
  }
  function syncHunt(el,t){
    const box=el.querySelector('#signHunt');
    if(!box)return;
    const s=hunt.at>=0?z32[hunt.at]:'';
    box.querySelectorAll('.hc').forEach((b,k)=>{
      b.classList.toggle('same',!!s&&z32[k]===s);
      b.classList.toggle('pair',hunt.found.includes(z32[k]));
      b.setAttribute('aria-pressed',k===hunt.at);
      b.tabIndex=k===hunt.focus?0:-1;
    });
    const status=box.querySelector('#huntStatus'),said=huntNews(t);
    if(status.textContent!==said){status.textContent=said;keepUnits(status)}
    // "n / m", as the other counts on the desk (Reviewed 0 / 4), not "n of m" (V3-19).
    const tally=box.querySelector('#mapHuntTally');
    tally.textContent=t('2回出てくる記号　見つけた数 '+hunt.found.length+' / '+twice.length,
      'Symbols that appear twice · Found '+hunt.found.length+' / '+twice.length);
    keepUnits(tally);
  }
  function wireHunt(el,t){
    const box=el.querySelector('#signHunt');
    if(!box)return;
    box.ontoggle=()=>{hunt.open=box.open};
    const cells=[...box.querySelectorAll('.hc')];
    cells.forEach((cell,k)=>{
      cell.onclick=()=>{
        const s=z32[k],fresh=z32Spots(s).length>1&&!hunt.found.includes(s);
        if(fresh)hunt.found.push(s);
        Object.assign(hunt,{at:k,focus:k,all:false,last:fresh&&hunt.found.length===twice.length});
        syncHunt(el,t);
      };
      cell.onkeydown=e=>{
        const to=({ArrowRight:k+1,ArrowDown:k+1,ArrowLeft:k-1,ArrowUp:k-1,Home:0,End:cells.length-1})[e.key];
        if(to===undefined)return;
        e.preventDefault();
        hunt.focus=Math.min(cells.length-1,Math.max(0,to));
        cells.forEach((c,i)=>{c.tabIndex=i===hunt.focus?0:-1});
        cells[hunt.focus].focus();
      };
    });
    // The way out for anyone who cannot find them: mark all three and say which they are.
    box.querySelector('#huntAll').onclick=()=>{
      Object.assign(hunt,{found:[...twice],at:-1,all:true,last:false});
      syncHunt(el,t);
    };
    syncHunt(el,t);
  }
  function nameTrial(t){
    const cells=[...z13].map(s=>'<span class="nc">'+Ink.icon(s)+'<b></b></span>').join('');
    const keys=z13Signs.map(s=>'<label class="nk">'+Ink.icon(s)+
      '<input type="text" data-sign="'+safeSign(s)+'" autocomplete="off" autocapitalize="characters" spellcheck="false" lang="en" aria-label="'+
      t(signName(t,s)+'（'+spots(s).join('・')+'文字目）に入れる英字','Letter for the '+signName(t,s)+' (cell'+(spots(s).length>1?'s ':' ')+andList(spots(s))+')')+'"></label>').join('');
    return '<details class="nameTry" id="nameTry"'+(nameTry.open?' open':'')+'><summary>'+t('13個の記号に、自分で英字を当てはめる','Fit letters to the 13 symbols yourself')+'</summary>'+
      '<p>'+t('名前に読めるように、8種類の記号に英字を1つずつ入れてみよう。同じ記号のマスには同じ英字が入ります。英字に似た記号も、その英字を表すとは限りません。',
        'Try giving each of the 8 kinds of symbol one letter so that the cells read as a name. The same symbol always gets the same letter. A symbol shaped like a letter need not stand for that letter.')+'</p>'+
      '<div class="nameLine" role="img">'+cells+'</div>'+
      // While the proposal is on the 13 cells, the boxes below still hold the reader's own letters.
      '<p class="nameKeep" id="nameKeep" hidden>'+t('下の欄には、あなたが入れた英字が残っています。案を外すと、その英字が上の'+nb('13マス')+'に戻ります。','The boxes below keep your own letters. Remove the proposal to see them in the 13 cells again.')+'</p>'+
      '<div class="nameKeys">'+keys+'</div>'+
      '<p class="nameStatus" id="nameStatus" role="status" aria-atomic="true"></p>'+
      // The button says what it will do next, so it has no pressed state.
      '<div class="nameActs"><button type="button" id="tryNeuman">'+t('よく知られた案を当てはめる','Try a well-known proposal')+'</button>'+
      '<button type="button" id="clearName">'+t('英字を消す','Clear the letters')+'</button></div>'+
      '<small class="nameSource">'+t('記号は、デビッド・オランチャクが原紙から書き写したもの（転写）をもとに描き直しました。オランチャクは、2020年にZ340を解いたチームの1人です。8が入った丸の記号は、人によって呼び方が違います。',
        'The symbols are redrawn from David Oranchak’s transcription, his copy of the symbols in the original letter. Oranchak was one of the team that solved Z340 in 2020. People describe the circled 8 in different ways.')+'</small></details>';
  }
  function syncName(el,t){
    const box=el.querySelector('#nameTry');
    if(!box)return;
    const view=nameTry.neuman?[...neuman]:[...z13].map(s=>nameTry.letters[s]||'');
    // Squares whose symbol would need two letters. Only the proposal can do this: a symbol has one box.
    const clash=[];
    if(nameTry.neuman)z13Signs.forEach(s=>{
      const at=spots(s).map(n=>n-1);
      if(new Set(at.map(i=>view[i])).size>1)clash.push(...at);
    });
    box.querySelectorAll('.nc').forEach((cell,i)=>{
      const b=cell.lastElementChild;
      if(b.textContent!==view[i])b.textContent=view[i];
      cell.classList.toggle('clash',clash.includes(i));
    });
    box.querySelector('.nameLine').setAttribute('aria-label',t('13マスの読み　','The 13 cells read ')+view.map(c=>c||'?').join(' '));
    box.querySelectorAll('.nk input').forEach(input=>{
      const letter=nameTry.letters[input.dataset.sign]||'';
      if(input.value!==letter)input.value=letter;
      input.disabled=nameTry.neuman;
    });
    const proposal=box.querySelector('#tryNeuman');
    const act=nameTry.neuman?t('よく知られた案を外す','Remove the proposal'):t('よく知られた案を当てはめる','Try a well-known proposal');
    if(proposal.textContent!==act)proposal.textContent=act;
    proposal.classList.toggle('on',nameTry.neuman);
    box.querySelector('#nameKeep').hidden=!nameTry.neuman;
    let said='';
    if(nameTry.neuman){
      const [a,b]=clash;
      // MAD as the research describes it (section 6.3, Wikipedia and Smithsonian Magazine): the mascot of an American
      // humor magazine, not a real person (H24).
      said=t('よく知られた案の1つ、ALFRED E NEUMANを当てはめました。アメリカのユーモア雑誌『MAD』のマスコットの名前で、実在の人ではありません。'+(a+1)+'文字目と'+(b+1)+'文字目は同じ記号なのに、'+view[a]+'と'+view[b]+'の2つが入ってしまいます。',
        'Here is one well-known proposal: ALFRED E NEUMAN. It is the name of the mascot of MAD, an American humor magazine, not a real person. Cells '+(a+1)+' and '+(b+1)+' have the same symbol, but the name puts '+view[a]+' in one and '+view[b]+' in the other.');
    }else if(z13Signs.filter(s=>nameTry.letters[s]).length>=3)
      // Said once a few kinds have letters, not only when all eight do: the try then has an answer before the
      // reader gives up (H25). The player's letters are not called an answer: any letters fit the pattern of
      // repeats. The solvers' paper (arXiv 2403.17350, section 8.2.1) says thousands of Z13 solutions can be made.
      said=t('この13文字に合う名前は、いくらでも作れます。2020年にZ340を解いたチームの論文も、Z13の答えは数千通り作れると書いています。続きがないので、どれが正しいかを確かめられません。',
        'You can make up any number of names that fit these 13 symbols. The team that solved Z340 in 2020 says in its paper that thousands of answers to Z13 can be made. With no more text, there is no way to check which one is right.');
    const status=box.querySelector('#nameStatus');
    if(status.textContent!==said){status.textContent=said;keepUnits(status)}
  }
  function wireName(el,t){
    const box=el.querySelector('#nameTry');
    if(!box)return;
    box.ontoggle=()=>{nameTry.open=box.open};
    // Keep the last Latin letter typed. Full-width letters count. Wait for an input method to finish.
    const take=input=>{
      const letters=[...input.value.normalize('NFKC').toUpperCase()].filter(c=>c>='A'&&c<='Z');
      if(letters.length||!input.value)nameTry.letters[input.dataset.sign]=letters.pop()||'';
      nameTry.neuman=false;
      syncName(el,t);
    };
    box.querySelectorAll('.nk input').forEach(input=>{
      input.oninput=e=>{if(!e.isComposing)take(input)};
      input.addEventListener('compositionend',()=>take(input));
      input.onfocus=()=>input.select();
    });
    box.querySelector('#tryNeuman').onclick=()=>{nameTry.neuman=!nameTry.neuman;syncName(el,t)};
    box.querySelector('#clearName').onclick=()=>{
      nameTry.letters={};nameTry.neuman=false;
      syncName(el,t);
      box.querySelector('.nk input').focus();
    };
    syncName(el,t);
  }
  // Z408, the Hardens' guess. Its three moves stay inside this scene, so the desk's history,
  // its page sounds and the saved progress do not change. A reload starts the guess again.
  const word='KILL',firstI=z408.ct[0];
  // Move 3: a word for symbols 2-5 of row 1, after I and KILL. Symbol 2 already reads L and symbol 4 K,
  // so only LIKE agrees. HIKE clashes at symbol 2, LIVE at symbol 4. (LAKE would also agree, so it is not offered.)
  // wordAt is the index of symbol 2 in the message.
  const picks=['HIKE','LIKE','LIVE'],fit='LIKE',wordAt=1;
  // Move 1: which symbol gets I. Bettye's guess was that the message begins with I, so it is the first symbol.
  // The other two are common wrong turns, each answered without blame: the commonest symbol (q, 16 times) stood
  // for M, as the preface says, and the symbol drawn like I stood for T (key: I → T).
  const iPicks=['most','first','shape'];
  // ipick: a choice of move 1 that is not the first symbol, until the first symbol is chosen.
  const fresh=()=>({wrote:false,ipick:'',at:2,placed:0,solved:false,hint:0,news:'',pick:''});
  let crib=fresh();
  // Only for a desk that does not pass its "summary only" setting. Then the summary is the safe default.
  let ownBrief=true;
  // The practices the desk reports solved, in play order: [Practice 1, 2, 3, 4] (ctx.lessons). Set on each render,
  // so the guess's words can refer only to a practice the player has done.
  let practiced=[];
  // full=false leaves out the third word, to test a candidate against the letters already written.
  function known(full=true){
    const map=crib.wrote?{[firstI]:'I'}:{};
    if(crib.placed)[...word].forEach((letter,j)=>{map[z408.ct[crib.placed-1+j]]=letter});
    if(full&&crib.pick===fit)[...fit].forEach((letter,j)=>{map[z408.ct[wordAt+j]]=letter});
    return map;
  }
  // The first of the four symbols that already shows a different letter, or null.
  function pickClash(w){
    const seen=known(false);
    for(let j=0;j<4;j++){
      const s=z408.ct[wordAt+j];
      if(seen[s]&&seen[s]!==w[j])return {j,had:seen[s],letter:w[j]};
      seen[s]=w[j];
    }
    return null;
  }
  const cribMode=()=>!crib.wrote?'write':!crib.solved?'slide':crib.pick===fit?'proof':'word';
  // A symbol always stands for one letter. Report the first symbol that would need two.
  function clash(at){
    const four=z408.ct.slice(at-1,at+3),seen={[firstI]:'I'};
    for(let j=0;j<4;j++){
      const s=four[j],letter=word[j];
      if(seen[s]&&seen[s]!==letter)return {sign:s,before:seen[s],letter,written:s===firstI&&four.indexOf(s)===j};
      seen[s]=letter;
    }
    return null;
  }
  // Start indices where the known letters spell the whole pattern. '?' allows one unknown symbol there.
  function spelled(map,pattern=word){
    const found=[];
    for(let i=0;i+pattern.length<=z408.ct.length;i++)
      if([...pattern].every((letter,j)=>letter==='?'?!map[z408.ct[i+j]]:map[z408.ct[i+j]]===letter))found.push(i);
    return found;
  }
  const settles=at=>{
    if(clash(at))return false;
    const map={[firstI]:'I'};
    [...word].forEach((letter,j)=>{map[z408.ct[at-1+j]]=letter});
    return spelled(map).some(i=>i!==at-1);
  };
  const answer=Array.from({length:14},(_,i)=>i+1).find(settles);
  // The symbols whose letters the three moves set: I on the first symbol, KILL from the answer, LIKE at symbols 2-5. The
  // archive's Z408 key frames these seven (D5; CaseNight.z408.crib). Each agrees with the key.
  const settled=new Map([[firstI,'I'],...[...word].map((letter,j)=>[z408.ct[answer-1+j],letter]),...[...fit].map((letter,j)=>[z408.ct[wordAt+j],letter])]);
  if(settled.size!==7||[...settled].some(([s,letter])=>z408.key[s]!==letter))throw new Error('Z408 guess does not set seven symbols of the key');
  // KILL's second hint (H22): a clue to reason from, not a search from the left. At the answer, KILL's symbols have
  // twins earlier in row 1 (symbols 2 and 9, 4 and 6), so the letters reach the opening as well: I L?K? KILL.
  const twins=[0,1,2,3].flatMap(j=>{
    const i=answer-1+j,k=z408.ct.slice(0,17).indexOf(z408.ct[i]);
    return k>=0&&k<answer-1?[[k+1,i+1]]:[];
  }).sort((a,b)=>a[0]-b[0]);
  if(twins.length!==2)throw new Error('Z408 row 1 does not have the two pairs of the KILL hint');
  const rowOf=i=>Math.floor(i/17)+1;
  const killPlaces=[];
  for(let i=plain.indexOf(word);i>=0;i=plain.indexOf(word,i+1))killPlaces.push(i);
  // One row of symbols with the letter each one stands for. The K column can be framed.
  function signStrip(from,length,tag,read,label,frame=-1){
    const cells=Array.from({length},(_,j)=>{
      const s=z408.ct[from+j];
      return '<span class="zc'+(j===frame?' same':'')+'">'+glyph(s)+'<b>'+read(s,from+j)+'</b></span>';
    }).join('');
    return '<div class="signStrip" role="img" aria-label="'+label+'">'+(tag?'<span class="stripTag">'+tag+'</span>':'')+'<span class="stripSigns">'+cells+'</span></div>';
  }
  // Counted with the key found later (at this point of the story nobody has it): E's seven symbols, 9, 9, 8, 8, 8, 6
  // and 6 times (check.py), beside the commonest symbol, 16 times for M. Bars share one scale.
  function eSplit(t){
    const es=[...eSigns].sort((a,b)=>countOf(b)-countOf(a));
    const bar=s=>'<span class="eCol" style="--n:'+countOf(s)+'"><small>'+countOf(s)+'</small><i></i>'+glyph(s)+'</span>';
    const said=t('Eを表す'+es.length+'種類の記号の回数：'+es.map(countOf).join('回、')+'回。Mを表す記号の回数：'+countOf(topSign)+'回。',
      'How often each of the '+eWords[es.length]+' symbols for E appears: '+es.map(countOf).join(', ')+' times. The symbol for M: '+countOf(topSign)+' times.');
    return '<figure class="eSplit"><div class="eBars" role="img" aria-label="'+said+'">'+
      '<span class="eGroup"><b>E</b><span class="eCols">'+es.map(bar).join('')+'</span></span>'+
      '<span class="eGroup mGroup"><b>M</b><span class="eCols">'+bar(topSign)+'</span></span></div>'+
      '<figcaption>'+t('Eは全部で'+nb(eCount+'か所')+'。あとで見つかった対応表で数えた回数です。','E appears '+eCount+' times in all. These counts use the key found later.')+'</figcaption></figure>';
  }
  function sheet(t){
    let rows='';
    for(let part=0;part<3;part++){
      rows+='<div class="zPart" data-part="'+'ABC'[part]+'">';
      for(let r=part*8;r<part*8+8;r++){
        rows+='<span class="zRow">'+(r+1)+'</span>';
        for(let c=0;c<17;c++){
          const i=r*17+c,s=z408.ct[i];
          rows+='<span class="zc" data-i="'+i+'" data-sign="'+safeSign(s)+'">'+glyph(s)+'<b></b></span>';
        }
      }
      rows+='</div>';
    }
    // The second slip carries the third word over symbols 2-5. It has its own class, so .zSlip stays the KILL slip.
    return '<div class="zSheet"><div class="zSlipRow" aria-hidden="true"><span class="zSlip">'+[...word].map(c=>'<i>'+c+'</i>').join('')+'</span>'+
      '<span class="wordSlip" hidden>'+'<i></i>'.repeat(4)+'</span></div>'+
      '<div class="z408" aria-hidden="true">'+rows+'</div></div>'+
      '<p class="sr">'+t('新聞3紙の紙面。408個の記号が、17個ずつ24行に並んでいます。','The three pages: 408 symbols in 24 rows of 17.')+'</p>';
  }
  const guessed=['I','LIKE','KILLING'].join('\u00a0');
  function cribWords(t,mode){
    // After LIKE. Bettye's longer guess comes from later accounts (Bauer): she guessed the phrase would appear.
    if(mode==='proof')return {
      lead:t('語を当てはめては、確かめる','Place a word, then check it'),
      body:t('語が1つ入るたびに、同じ記号のほかの場所にも英字が入ります。ベティは、'+guessed+'という句が出てくることも予想したと伝えられています。',
        'Each word you place also writes letters under the same symbols elsewhere on the page. Bettye is said to have guessed that the phrase '+guessed+' would appear as well.'),
      say:t('ぶつからない語だけが、次の手がかりとして残るんだね。','Only the words that don’t clash stay on as clues.')};
    if(mode==='word')return {
      lead:t('17行目にもKILL','KILL again in row 17'),
      body:t('Kの記号は、紙面の6か所すべて同じ形です。Lは、1行目だけでも2種類の記号で書かれています。Eと同じく、Lも同音換字で書かれています。',
        'K has the same symbol in all six places on the page. L is written with two different symbols in row 1 alone. Like E, L is written with several symbols. That is homophonic substitution.'),
      say:t('4行目のKI?Lも、KILLと読めそうだね。?は、Lを表す3つ目の記号なんだ。','Row 4 shows KI?L. It looks like KILL too, so the ? must be a third symbol for L.')};
    return {
      lead:t('ハーデン夫妻の予想','The Hardens’ guess'),
      body:t('文字の順番が入れ替わっていなければ、KILLを表す4つの記号は、紙面でも隣り合って並んでいるはずです。ドナルドは、同じ1969年の新聞記事で、KILLに合いそうな4つの記号の並びを探したとも話しています。',
        'If the letters were not rearranged, the four symbols for KILL should stand side by side on the page. In the same article, Donald said he looked for four symbols in a row that could fit KILL.'),
      // Someone who placed a word slip in Practice 2 or 3 hears that this is the same move (not "as in practice",
      // which reads as "in reality").
      say:crib.wrote?(practiced[1]===true||practiced[2]===true?
        t('次はKILLだよ。練習と同じように、1行目で札を動かして当てはめたら、ほかの場所でもKILLと読めるか確かめよう。',
          'Now KILL. As in the practice letters, slide the slip along row 1 and place it, then check whether KILL shows up anywhere else.'):
        t('次はKILLだよ。書き出しの1行目で札を動かして当てはめたら、ほかの場所でもKILLと読めるか、確かめよう。','Now KILL. Slide the slip along row 1, where the message begins, and place it. Then check whether KILL shows up anywhere else on the page.')):
        t('ベティの予想に合わせて、まずIを書く記号を選ぼう。','Start from Bettye’s guess: choose the symbol to write I on.')};
  }
  // The third word has its own status line, under its question and buttons (pickNews). This one keeps the
  // result of the first two moves, I and KILL, above the strips that show it.
  function pickNews(t){
    if(!crib.pick)return '';
    const c=pickClash(crib.pick);
    if(c)return t((c.j+2)+'番目の記号には、もう'+c.had+'が入っています。'+crib.pick+'だと、同じ記号に'+c.had+'と'+c.letter+'の2つが入ってしまいます。',
      'Symbol '+(c.j+2)+' already shows '+c.had+'. With '+crib.pick+', that symbol would have to be both '+c.had+' and '+c.letter+'.');
    // No-break spaces keep the phrase on one line. The row goes on past these three words: "…" after them, on screen only
    // and after a space, as "Row 1 so far" ends (cribTools), with no period after it in English (the practices'
    // openings, table.js ellipsis). Set as HTML (syncCrib).
    const phrase=['I',crib.pick,'KILL'].join('\u00a0')+'\u00a0<i class="more" aria-hidden="true">…</i>';
    return t(crib.pick+'は、すでに入っている英字とぶつかりません。1行目の書き出しは、'+phrase+'と読めます。',
      crib.pick+' agrees with every letter already there. Row 1 now begins '+phrase);
  }
  function cribNews(t){
    // Move 1 chosen elsewhere than the first symbol: why not, and where Bettye's guess points instead.
    if(!crib.wrote)return crib.ipick?(crib.ipick==='most'?
      t('いちばん多い記号は、Mを表していました。ベティが予想したのは、手紙の最初の語です。','The most common symbol stood for M. Bettye’s guess was about the first word of the message.'):
      t('形がIに似ていても、Iを表すとは限りません。ベティが予想したのは、手紙の最初の語です。','A symbol shaped like I need not stand for I. Bettye’s guess was about the first word of the message.')):'';
    // Row 17 is /9%%, not row 1's /UB%. It reads KILL because every one of its symbols now has a letter.
    if(crib.solved)return t('17行目でも、英字の入った記号だけでKILLと読めました。','Row 17 also reads KILL, using only symbols that already have letters.');
    // The failed try also says what a right position would show.
    if(crib.placed)return t('KILLと読めるのは、当てはめた所だけでした。正しい位置なら、ほかの場所でもKILLと読めるはずです。ほかの位置も試してみましょう。',
      'KILL appears only where you placed it. At the right position, KILL would show up somewhere else too. Try another position.');
    if(crib.news==='wrote'){
      const n=z408.ct.split(firstI).length-1;
      // Bettye's guess that the message begins with I comes only now, after the choice: the sentence above the
      // question names the words she guessed, not where I goes (H7). The rule (one symbol, one letter) comes with
      // the first clash on the slip.
      return t('ベティも、手紙の文はIで始まると考えたと伝えられています。同じ記号の'+n+'か所すべてに、Iが入りました。',
        'Bettye, too, is said to have guessed that the message began with I. All '+n+' copies of this symbol now show I.');
    }
    const c=clash(crib.at);
    if(c)return (c.written?t('この記号には、もうIが入っています。','This symbol already shows I. '):
      t('同じ記号に、'+c.before+'と'+c.letter+'の2つが入ってしまいます。','One symbol would have to be both '+c.before+' and '+c.letter+'. '))+
      t('1つの記号は、いつも同じ英字です。','A symbol always stands for the same letter.');
    return t('ぶつかる記号はありません。ここに当てはめて、確かめてみましょう。','Nothing clashes here. Place KILL to check it.');
  }
  function cribTools(t,guide,mode){
    const help='<button type="button" id="cribHelp" aria-controls="cribHint" aria-expanded="false">'+(guide?'<img alt="" src="art/guide.svg">':'')+t('ヒント','Hint')+'</button>';
    // The first symbol keeps the id writeI: it is the choice that writes I.
    // The same tag as the guesses in practice: this pick is the first step of the record's path (予想する).
    if(mode==='write')return '<p class="killWhere" id="iAsk"><span class="guessCall">'+t('予想しよう','Make a guess')+'</span>'+t('どの記号にIを書く？','Which symbol do you write I on?')+
      '<span class="pickTip">'+t('1つ選んでみよう。違ったら選び直せます。','Pick one. If it doesn’t fit, you can try again.')+'</span>'+'</p>'+
      '<div class="killActs"><div class="iPicks" role="group" aria-labelledby="iAsk">'+iPicks.map(p=>'<button type="button" data-ipick="'+p+'"'+
        (p==='first'?' id="writeI"':'')+' aria-pressed="false">'+({most:t('いちばん多い記号（'+countOf(topSign)+'回）','The most common symbol ('+countOf(topSign)+' times)'),
        first:t('書き出しの記号','The first symbol of the message'),shape:t('Iの形をした記号','The symbol shaped like I')})[p]+'</button>').join('')+'</div>'+help+'</div>';
    if(mode==='slide')return '<p class="killWhere" aria-hidden="true"></p>'+
      '<div class="dial killDial"><button type="button" id="killLess" aria-label="'+t('札を左へ1つ動かす','Move the slip left')+'">←</button>'+
      '<input type="range" id="killDial" min="1" max="14" step="1" aria-label="'+t('KILLの札の位置','Position of the KILL slip')+'">'+
      '<button type="button" id="killMore" aria-label="'+t('札を右へ1つ動かす','Move the slip right')+'">→</button></div>'+
      // The pointer shortcut, said under the slider (H22), in the same words and place as in Practices 2 and 3. The
      // page of symbols is hidden from screen readers and has no keyboard stops (the slider does it all), so the line
      // is for the eyes only.
      '<p class="slipTip" aria-hidden="true">'+t('紙面の1行目の記号を押しても、札が動きます。','You can also select a symbol in row 1 of the page to move the slip.')+'</p>'+
      '<div class="killActs"><button type="button" class="primary" id="placeKill" aria-describedby="killStatus">'+t('ここにKILLを当てはめる','Place KILL here')+'</button>'+help+'</div>';
    if(mode==='word'){
      // Row 1 as far as the letters go: symbols 1-9, ? where no letter is known yet.
      const map=known(false),read=[...z408.ct.slice(0,9)].map(s=>map[s]||'?').join(' ');
      return '<p class="killWhere" id="wordAsk">'+t('1行目の2〜5番目に入る語は？','Which word fits symbols 2–5 of row 1?')+'</p>'+
        '<p class="rowRead">'+t('いまの1行目','Row 1 so far')+'<b lang="en">'+read+' …</b></p>'+
        t('<details class="deskWords"><summary>3つの英単語の意味</summary><p lang="ja">HIKE は「ハイキングをする」、LIKE は「好む」、LIVE は「暮らす」です。</p></details>','')+
        '<div class="killActs"><div class="wordPicks" role="group" aria-labelledby="wordAsk">'+
        picks.map(w=>'<button type="button" data-pick="'+w+'" aria-pressed="false" lang="en">'+w+'</button>').join('')+'</div>'+help+'</div>';
    }
    return '';
  }
  // After the guess: the second KILL, and a gap that a third L symbol fills.
  function cribProof(t){
    const map=known(),again=spelled(map).find(i=>i!==crib.placed-1),hunch=spelled(map,'KI?L')[0];
    const read=s=>map[s]||'?';
    return '<div class="cribProof">'+
      signStrip(again,4,t(rowOf(again)+'行目','Row '+rowOf(again)),read,t(rowOf(again)+'行目の4つの記号：K、I、L、L',
        'Row '+rowOf(again)+': K, I, L, L'),0)+
      (hunch>=0?signStrip(hunch,4,t(rowOf(hunch)+'行目','Row '+rowOf(hunch)),read,t(rowOf(hunch)+'行目の4つの記号：K、I、まだわからない記号、L',
        'Row '+rowOf(hunch)+': K, I, an unknown symbol, L'),0)+
        // A narrow screen puts the notes below the 24 rows, where they are easy to pass by on the way to the third word.
        // The gist of the notes, then, under the strips. Wide screens show the notes beside the page; screen readers go to them.
        // With the reason, as the guide says it in the notes (H8): KI?L reads as KILL, so the ? is an L.
        '<p class="proofNote" aria-hidden="true">'+t('Kの記号はいつも同じですが、Lの記号はいくつもあります。'+nb(rowOf(hunch)+'行目')+'の'+nb('KI?L')+'も'+nb('KILL')+'と読めそうなので、?はLを表す'+nb('3つ目')+'の記号です。',
          'K always has the same symbol, but L has several. In row '+rowOf(hunch)+', '+nb('KI?L')+' looks like KILL too, so the ? is a third symbol for L.')+'</p>':'')+'</div>';
  }
  // The hints for the move on screen: one for I, three for KILL, two for the third word.
  function cribHints(t,mode){
    if(mode==='write')return [
      t('ベティは、手紙の文がI（私は）で始まると考えたんだ。文の始まりは、紙面のどこかな？','Bettye thought the message began with I. Where on the page does the message begin?')
    ];
    // The word buttons sit above the hints, so the second hint names no direction.
    if(mode==='word')return [
      t('すでに英字が入っている記号は、ほかの英字にはなれないよ。1行目の2番目と4番目の記号を見てみよう。','A symbol that already shows a letter can’t stand for another one. Look at symbols 2 and 4 of row 1.'),
      t('2番目はL、4番目はK。L?K?の形になる語を選ぼう。','Symbol 2 is L and symbol 4 is K. Pick the word that fits L?K?, where ? can be any letter.')
    ];
    // KILL: first why LL need not be two copies of one symbol (a common place to get stuck), then a clue to reason
    // from (the pairs in row 1, H22), then the answer. Someone who did Practice 3 is reminded of its E.
    const [[a1,b1],[a2,b2]]=twins;
    return [
      practiced[2]===true?
        t('KILLのLは2つ続くけれど、同じ記号とは限らないよ。練習3のEのように、1つの英字に違う記号を使うことがあるんだ。',
          'KILL has two L’s in a row, but they need not share a symbol. As with E in Practice 3, one letter can be written with different symbols.'):
        t('KILLのLは2つ続くけれど、同じ記号とは限らないよ。1つの英字に、違う記号を使うことがあるんだ。','KILL has two L’s in a row, but they need not share a symbol. One letter can be written with different symbols.'),
      t('1行目では、'+a1+'番目と'+b1+'番目、'+a2+'番目と'+b2+'番目が同じ記号だよ。片方にKILLの英字が入ると、もう片方にも同じ英字が入る。書き出しが英語らしく読める位置を探そう。',
        'In row 1, symbols '+a1+' and '+b1+' are the same, and so are symbols '+a2+' and '+b2+'. A letter of KILL on one of them shows up on the other too. Look for a spot where the start of the message reads like English.'),
      t('1行目の'+answer+'番目の記号から当てはめてみよう。','Start KILL at symbol '+answer+' in row 1.')
    ];
  }
  // The most hints opened at each move go to the desk's record (ctx.noteHint), as the chapters' hints do.
  const hintMove={write:'i',slide:'kill',word:'word'};
  function noteHint(ctx,mode){
    if(crib.hint&&hintMove[mode]&&typeof ctx?.noteHint==='function')ctx.noteHint(hintMove[mode],crib.hint);
  }
  // Fill the scene from the state. Only parts that changed are replaced, so a dragged slider stays in place.
  function syncCrib(el,t,guide,wire){
    const mode=cribMode();
    const tools=el.querySelector('#cribTools');
    if(tools.dataset.mode!==mode){
      tools.dataset.mode=mode;
      tools.innerHTML=cribTools(t,guide,mode);
      tools.hidden=mode==='proof';
      const proof=el.querySelector('#cribProof');
      proof.innerHTML=mode==='word'||mode==='proof'?cribProof(t):'';
      // Read from the top: what KILL showed (the status line and the strips), then the next question.
      // Before that, the controls come first and the status line answers them.
      if(mode==='word'||mode==='proof')proof.after(tools);
      else el.querySelector('#killStatus').before(tools);
      wire(mode);
    }
    const trouble=mode==='slide'&&!crib.placed?clash(crib.at):null;
    // A third word that clashes stays on its slip, with the symbol it clashes on marked.
    const miss=mode==='word'&&crib.pick?pickClash(crib.pick):null;
    if(mode==='slide'){
      const dial=el.querySelector('#killDial');
      dial.value=crib.at;
      dial.setAttribute('aria-valuetext',t('1行目の'+crib.at+'番目から','Row 1, from symbol '+crib.at));
      // The number keeps its unit (番目) on one line.
      el.querySelector('.killWhere').innerHTML=t('KILLの札の左端は'+nb('1行目')+'の'+nb('<b>'+crib.at+'</b>番目'),'The KILL slip starts at cell <b>'+crib.at+'</b> in row 1');
      el.querySelector('#killLess').disabled=crib.at===1;
      el.querySelector('#killMore').disabled=crib.at===14;
      el.querySelector('#placeKill').disabled=!!trouble;
    }
    if(mode==='word')el.querySelectorAll('[data-pick]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.pick===crib.pick));
    if(mode==='write')el.querySelectorAll('[data-ipick]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.ipick===crib.ipick));
    const help=el.querySelector('#cribHelp');
    if(help)help.setAttribute('aria-expanded',!!crib.hint);
    // Lines set as plain text keep each number with its unit (keepUnits); only a changed line is set again.
    const news=el.querySelector('#killStatus'),said=cribNews(t);
    if(news.textContent!==said){news.textContent=said;keepUnits(news)}
    news.classList.toggle('warn',!!trouble);
    // Set as HTML, for the "…" after a word that fits (pickNews).
    const picked=el.querySelector('#pickStatus'),told=pickNews(t);
    if(picked.dataset.html!==told){picked.innerHTML=picked.dataset.html=told;keepUnits(picked)}
    picked.classList.toggle('warn',!!miss);
    // A narrow screen puts the notes below the 24 rows of symbols: a way there once the third word fits.
    const toNotes=el.querySelector('#toNotes');
    if(toNotes)toNotes.hidden=mode!=='proof';
    const panel=el.querySelector('#cribHint'),hints=cribHints(t,mode);
    panel.hidden=mode==='proof'||!crib.hint;
    if(!panel.hidden){
      panel.innerHTML='<div class="cribHintHead"><b>'+t('ヒント','Hint')+' '+crib.hint+' / '+hints.length+'</b>'+
        '<button type="button" id="cribMore">'+(crib.hint===hints.length?t('閉じる','Close'):t('次のヒント','Next hint'))+'</button></div><p>'+hints[crib.hint-1]+'</p>';
      keepUnits(panel.querySelector('p'));
      wire('hint');
    }else panel.innerHTML='';
    // The slip sits over row 1 while it can move. After the guess it marks where KILL went.
    const slip=el.querySelector('.zSlip');
    const where=crib.solved?crib.placed:crib.at;
    slip.parentElement.hidden=!crib.wrote;
    slip.style.setProperty('--at',where);
    slip.classList.toggle('set',crib.solved);
    const four=z408.ct.slice(where-1,where+3);
    [...slip.children].forEach((letter,j)=>letter.classList.toggle('clash',!!trouble&&four[j]===trouble.sign));
    // The third word's slip, over symbols 2-5 of row 1.
    const second=el.querySelector('.wordSlip'),shown=mode==='proof'?fit:mode==='word'?crib.pick:'';
    second.hidden=!shown;
    second.classList.toggle('set',mode==='proof');
    [...second.children].forEach((letter,j)=>{
      letter.textContent=shown?shown[j]:'';
      letter.classList.toggle('clash',!!miss&&miss.j===j);
    });
    const map=known(),pencil=crib.placed&&!crib.solved?new Set(four):null;
    const again=crib.solved?spelled(map).find(i=>i!==crib.placed-1):-1;
    const hunch=crib.solved?spelled(map,'KI?L')[0]??-1:-1;
    const kSign=z408.ct[(crib.placed||1)-1];
    el.querySelectorAll('.z408 .zc').forEach(cell=>{
      const i=+cell.dataset.i,s=cell.dataset.sign;
      const letter=hunch>=0&&i===hunch+2?'?':map[s]||'';
      const b=cell.lastElementChild;
      if(b.textContent!==letter)b.textContent=letter;
      cell.classList.toggle('pencil',!!pencil&&pencil.has(s)&&s!==firstI);
      cell.classList.toggle('under',mode==='slide'&&i>=crib.at-1&&i<crib.at+3||!!shown&&mode==='word'&&i>=wordAt&&i<wordAt+4);
      cell.classList.toggle('clash',!!trouble&&i>=crib.at-1&&i<crib.at+3&&s===trouble.sign||!!miss&&i===wordAt+miss.j);
      cell.classList.toggle('same',crib.solved&&s===kSign);
      cell.classList.toggle('found',crib.solved&&(i>=again&&i<again+4||i>=crib.placed-1&&i<crib.placed+3));
      cell.classList.toggle('hunch',hunch>=0&&i>=hunch&&i<hunch+4);
      cell.classList.toggle('pick',mode==='slide'&&i<17);
    });
    const words=cribWords(t,mode);
    const lead=el.querySelector('#caseLead');
    if(lead.textContent!==words.lead){lead.textContent=words.lead;keepUnits(lead)}
    const body=el.querySelector('#cribBody');
    if(body.textContent!==words.body){body.textContent=words.body;keepUnits(body)}
    const say=el.querySelector('#cribSay');
    if(say&&say.textContent!==words.say){say.textContent=words.say;keepUnits(say)}
    // The way on, with the choice about the full letter, appears once the three moves are done.
    el.querySelector('#caseNext').hidden=mode!=='proof';
    const gate=el.querySelector('#cribGate');
    if(gate)gate.hidden=mode!=='proof';
    const reminder=el.querySelector('#openReminder');
    if(reminder)reminder.hidden=mode==='proof';
  }
  // Bring the top rows of the page into view after a move, keeping the controls above them in view.
  // 52px is the room the desk keeps for its bookmark bar.
  function showRows(el){
    const tools=el.querySelector('#cribTools').getBoundingClientRect();
    const end=el.querySelector('.z408 .zc[data-i="67"]').getBoundingClientRect().bottom;
    const delta=Math.min(end-(innerHeight-8),tools.top-52);
    if(delta<=0)return;
    const still=document.body.classList.contains('calm')||matchMedia('(prefers-reduced-motion: reduce)').matches;
    scrollBy({top:Math.ceil(delta),behavior:still?'instant':'smooth'});
  }
  // Letters appear once. With reduced motion, only the result is shown.
  function inkIn(el,signs){
    if(document.body.classList.contains('calm')||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
    let k=0;
    el.querySelectorAll('.z408 .zc').forEach(cell=>{
      if(!signs.has(cell.dataset.sign)||!cell.lastElementChild.textContent)return;
      cell.lastElementChild.animate([{opacity:0,transform:'translateY(-3px)'},{opacity:1,transform:'none'}],{duration:260,delay:Math.min(28*k++,520),easing:'ease-out',fill:'backwards'});
    });
  }
  function wireCrib(el,t,guide,ctx){
    const move=at=>{
      at=Math.min(14,Math.max(1,Math.round(at)));
      if(!Number.isFinite(at)||at===crib.at&&!crib.placed)return;
      crib.at=at;crib.placed=0;crib.news='';
      syncCrib(el,t,guide,wire);
    };
    function wire(part){
      const $=id=>el.querySelector(id);
      if(part==='write')el.querySelectorAll('[data-ipick]').forEach(button=>button.onclick=()=>{
        // Another symbol: say why not, keep the choice open, and keep the focus on the button.
        if(button.dataset.ipick!=='first'){
          crib.ipick=button.dataset.ipick;crib.news='ipick';
          syncCrib(el,t,guide,wire);
          return;
        }
        crib.wrote=true;crib.ipick='';crib.news='wrote';crib.hint=0;
        syncCrib(el,t,guide,wire);
        inkIn(el,new Set([firstI]));
        $('#killDial').focus({preventScroll:true});
        // Let the new Is be seen on the page, not only in the notes. WebKit cuts short a smooth scroll that starts
        // in the same frame as the redraw, so wait two frames.
        requestAnimationFrame(()=>requestAnimationFrame(()=>showRows(el)));
      });
      if(part==='slide'){
        const dial=$('#killDial');
        dial.oninput=()=>move(+dial.value);
        dial.onchange=()=>move(+dial.value);
        $('#killLess').onclick=()=>move(crib.at-1);
        $('#killMore').onclick=()=>move(crib.at+1);
        $('#placeKill').onclick=()=>{
          if(clash(crib.at))return;
          crib.placed=crib.at;
          crib.solved=spelled(known()).some(i=>i!==crib.at-1);
          crib.news=crib.solved?'solved':'placed';
          if(crib.solved)crib.hint=0;
          const four=new Set(z408.ct.slice(crib.at-1,crib.at+3));
          syncCrib(el,t,guide,wire);
          inkIn(el,four);
          // The notes now name what the page shows. Read on from their heading.
          if(crib.solved)$('#caseLead').focus({preventScroll:true});
        };
      }
      if(part==='word')el.querySelectorAll('[data-pick]').forEach(button=>button.onclick=()=>{
        crib.pick=button.dataset.pick;crib.news='pick';
        const done=crib.pick===fit;
        if(done)crib.hint=0;
        syncCrib(el,t,guide,wire);
        // LIKE writes I and E under the same symbols elsewhere. The notes then say what that means. A narrow
        // screen has them below the page of symbols: the focus goes to the button that leads there, in view.
        if(done){
          const before=known(false);
          inkIn(el,new Set([...z408.ct.slice(wordAt,wordAt+4)].filter(s=>!before[s])));
          if(innerWidth<770)$('#toNotes').focus({preventScroll:true});
          else $('#caseLead').focus({preventScroll:true});
        }
      });
      if(part==='write'||part==='slide'||part==='word')$('#cribHelp').onclick=()=>{
        crib.hint=crib.hint?0:1;
        noteHint(ctx,cribMode());
        syncCrib(el,t,guide,wire);
        $(crib.hint?'#cribMore':'#cribHelp').focus({preventScroll:true});
      };
      if(part==='hint')$('#cribMore').onclick=()=>{
        crib.hint=(crib.hint+1)%(cribHints(t,cribMode()).length+1);
        noteHint(ctx,cribMode());
        syncCrib(el,t,guide,wire);
        $(crib.hint?'#cribMore':'#cribHelp').focus({preventScroll:true});
      };
    }
    // Pointer shortcut: a symbol in row 1 moves the slip there. The slider covers the keyboard.
    el.querySelector('.z408').onclick=e=>{
      const cell=e.target.closest('.zc.pick');
      if(cell)move(+cell.dataset.i+1);
    };
    el.querySelector('#toNotes').onclick=()=>{
      const lead=el.querySelector('#caseLead'),still=document.body.classList.contains('calm')||matchMedia('(prefers-reduced-motion: reduce)').matches;
      lead.focus({preventScroll:true});
      lead.scrollIntoView({block:'start',behavior:still?'instant':'smooth'});
    };
    el.querySelector('#cribTools').dataset.mode='';
    syncCrib(el,t,guide,wire);
  }
  // Z408's message, or its summary. Shares the finale's "summary only" setting when the desk passes it.
  // The summary does not use the words for killing or death. It still says what the letter claims, not "as if".
  const gistOf=t=>t('書き手は、自分の起こした事件を楽しんでいると書いています。生まれ変わったあとの世界についての考えを述べ、自分の名前は明かさないと書いています。これは手紙の中での主張です。',
    'The writer says he enjoys the attacks he carried out. He describes what he believes awaits him when he is reborn, and refuses to give his name. These are the writer’s own claims.');
  function letterText(t,brief){
    const gist=gistOf(t);
    if(brief)return '<section class="z408Letter"><h3 id="z408Head" tabindex="-1">'+t('手紙の要旨','Summary of the message')+'</h3><p>'+gist+'</p>'+
      '<button type="button" class="textLink" id="caseBrief">'+t('死や暴力に触れる全文を表示する','Show the full text about death and violence')+'</button></section>';
    return '<section class="z408Letter"><h3 id="z408Head" tabindex="-1">'+t('Z408の全文','The full Z408 message')+'</h3>'+
      '<p class="caseWarning">'+t('死や暴力に触れる文です。語の区切りは補い、つづりの誤りはそのまま残しています。','It mentions death and violence. Spaces between words were added, and misspellings are kept as written.')+'</p>'+
      '<button type="button" class="textLink" id="caseBrief">'+t('要旨だけにする','Show summary only')+'</button>'+
      '<p class="z408Text" lang="en">'+message+' <span class="z408Tail">'+tail+'</span></p>'+
      t('<p class="z408Gist"><b>要旨</b>　'+gist+'</p>','')+'</section>';
  }
  // The Solution tab of the archive's Z408 key (archive.js, through the desk's keyResult): the message or its summary as in
  // this scene, then the last 18 symbols in two sentences, in both settings. No ids (the scene keeps #z408Head and
  // #caseBrief) and class names of its own (the checks read .z408Letter and .z408Text on the scene). The switch says in
  // data-brief which way it goes; the box wires it to the desk's one setting. In the summary, the switch comes last.
  function result(t,brief){
    const last='<p>'+t('最後の'+nb('18個')+'の記号は、この対応表で英字にすると、'+tail+'になります。その意味は、今もわかっていません。',
      'With this key, the last 18 symbols read '+tail+'. What they mean is still unknown.')+'</p>';
    if(brief)return '<section class="bookResult"><h3 class="bookHead" tabindex="-1">'+t('手紙の要旨','Summary of the message')+'</h3><p>'+gistOf(t)+'</p>'+last+
      '<button type="button" class="textLink" data-brief="off">'+t('死や暴力に触れる全文を表示する','Show the full text about death and violence')+'</button></section>';
    return '<section class="bookResult"><h3 class="bookHead" tabindex="-1">'+t('Z408の全文','The full Z408 message')+'</h3>'+
      '<p class="caseWarning">'+t('死や暴力に触れる文です。語の区切りは補い、つづりの誤りはそのまま残しています。','It mentions death and violence. Spaces between words were added, and misspellings are kept as written.')+'</p>'+
      '<button type="button" class="textLink" data-brief="on">'+t('要旨だけにする','Show summary only')+'</button>'+
      '<p class="bookText" lang="en">'+message+' <span class="bookTail">'+tail+'</span></p>'+
      t('<p class="bookGist"><b>要旨</b>　'+gistOf(t)+'</p>','')+last+'</section>';
  }
  const sharedBrief=ctx=>typeof ctx.brief==='boolean'&&typeof ctx.setBrief==='function';
  // The summary choice: on the page before the real letters, and before the full letter at the end of the guess.
  // The desk keeps one setting for Z408 and the finale.
  function wireBriefBox(el,ctx,selector){
    const box=el.querySelector(selector);
    if(!box)return;
    const shared=sharedBrief(ctx);
    box.checked=shared?ctx.brief:ownBrief;
    box.onchange=()=>{
      if(!shared){ownBrief=box.checked;return}
      // The desk draws the scene again with the new setting. WebKit moves the page meanwhile,
      // so put it back where it was and stay on the same box.
      const y=scrollY;
      ctx.setBrief(box.checked);
      if(scrollY!==y)scrollTo({top:y,behavior:'instant'});
      el.querySelector(selector)?.focus({preventScroll:true});
    };
  }
  const wireGate=(el,ctx)=>wireBriefBox(el,ctx,'#cribBrief');
  function wireLetter(el,t,ctx){
    const button=el.querySelector('#caseBrief');
    if(!button)return;
    const shared=sharedBrief(ctx);
    button.onclick=()=>{
      const brief=!(shared?ctx.brief:ownBrief);
      if(shared)ctx.setBrief(brief);
      else{
        ownBrief=brief;
        el.querySelector('.z408Letter').outerHTML=letterText(t,brief);
        wireLetter(el,t,ctx);
      }
      const head=el.querySelector('#z408Head');
      head?.focus({preventScroll:true});
      head?.scrollIntoView({block:'nearest'});
    };
  }
  // The practice letters are fiction. One page marks the change before the first real letter. It also offers the
  // summary setting before any word about killing appears, and says what the setting does not change.
  function threshold(el,ctx){
    const {t,go,arrow}=ctx;
    el.dataset.scene='intro';
    el.dataset.mood='think';
    el.innerHTML='<div class="paper caseObject casePrelude"><div class="caseHeading"><span>'+t('事件編　はじめに','Case files · Introduction')+'</span>'+
      // The same clock label as on the desk: a full-width space in Japanese, a middle dot in English.
      '<span class="nightClock">'+t('机の時計　','Desk clock · ')+night('intro')+'</span></div>'+
      '<p class="clockNote">'+t('物語の中の時刻で、制限時間はありません。','This is the time in the story. There is no time limit.')+'</p>'+
      '<h1 id="caseTitle" tabindex="-1">'+t('ここからは、本当にあった事件です','What follows is a real case')+'</h1>'+
      '<p>'+t('練習の手紙は、この机のために作った創作です。ここから先は、1969年から1970年にかけて実際に新聞社へ届いた手紙を読みます。',
        'The practice letters are fiction, written for this desk. From here on, you will read real letters that reached newspapers in 1969 and 1970.')+'</p>'+
      '<p class="caseWarning">'+t('実際の手紙には、死や暴力の記述があります。この机では、被害にあった人の名前や写真は出しません。',
        'The real letters mention death and violence. Victims’ names and photos are not shown here.')+'</p>'+
      // The same setting as the guess's gate and the finale. Off (the full text) unless the reader turns it on.
      '<div class="startBrief"><label class="briefOption"><input id="startBrief" type="checkbox" aria-describedby="startBriefNote"> '+
        t('死や暴力に触れる全文を省き、要旨だけ読む','Read a summary instead of the full text about death and violence')+'</label>'+
        // The same words as the note in Settings & progress (table.js): KILL also in the strip of the four KILLs, and
        // the finale's English up to letter 91, so the summary takes the place of the parts about death and violence.
        // First, what the full text (the default) shows in the first letter, so the choice can be made knowing it (H13,
        // the owner's decision of 12/20: one sentence; not a summary, so it may say 殺す). The scans' line says は, not も.
        '<small id="startBriefNote">'+t('全文にすると、'+nb('1通目')+'では、人を殺すのが楽しいと書いた英文をそのまま読みます。'+
          'この設定にすると、'+nb('1通目')+'と最終章では、死や暴力に触れる文の代わりに要旨を出します。ただし、'+nb('1通目')+'では、KILL（殺す）という単語のほか、短い英語の表現も画面に出ます。'+
          nb('3通目')+'と'+nb('4通目')+'の原紙の写真は、この設定でもそのまま表示します。',
          'With the full text, you read the first letter as written, including where the writer says that killing people is fun. '+
          'With this setting, the first case letter and the finale show a summary in place of the parts about death and violence. In the first letter, you will still see the word KILL and some short English phrases. Even with this setting, the scans of the third and fourth letters appear unchanged.')+'</small></div>'+
      '<button class="primary" id="caseEnter">'+t('事件の手紙を読む','Read the case files')+arrow+'</button></div>';
    keepUnits(el);
    wireBriefBox(el,ctx,'#startBrief');
    el.querySelector('#caseEnter').onclick=()=>{
      go({at:'intro',parts:1});
      // The desk keeps the old position for a change within one scene. Start this new page at its title.
      scrollTo(0,0);
      el.querySelector('#caseTitle')?.focus({preventScroll:true});
    };
  }
  function render(el,state,ctx){
    const {t,progress,finished,go,inspect,guide,arrow,seals}=ctx;
    const {at,parts}=state,pos=scenes.indexOf(at),ix=dossier[pos];
    const entrance=at==='intro'&&parts===0;
    el.toggleAttribute('data-preface',entrance);
    if(entrance){threshold(el,ctx);return}
    // Someone who opens the envelopes again also starts the guess again.
    if(at==='papers'&&parts===0)crib=fresh();
    const log=register(t,progress,finished);
    // The practices solved, in play order: [Practice 1, 2, 3, 4] (the desk's PRACTICES, stages 4, 1, 2 and 5).
    const lessons=Array.isArray(ctx.lessons)&&typeof ctx.practice==='function'?ctx.lessons:[];
    practiced=lessons;
    // Before the finale, suggest the practice it uses that is still open: Practice 1, then Practice 4 (the reading
    // order). Practices 2 and 3 stay in their envelopes; Z408 has already shown what they teach. Going on stays possible.
    const pending=at==='return'&&!finished?[0,3].find(i=>lessons[i]===false)??-1:-1;
    const index=at==='intro'?t('事件編　はじめに','Case files · Introduction'):ix<0?t('幕間','Interlude'):at==='return'?t('最終章　2通目に戻る','Finale · Letter 2'):
      t((ix+1)+'通目／全4通','Letter '+(ix+1)+' of 4');
    const names=[t('新聞3紙に分けられた手紙','Split among three newspapers'),t('51年間の沈黙','51 years of silence'),t('私の名前は……','My name is…'),t('地図に残された謎','A map enclosed')];
    // The practice where the player met homophonic substitution: Practice 3 (one letter, several symbols), else
    // Practice 4 (the telegram). 0: neither, so Z408 is where the method is met first, and named, not referred to.
    const same=lessons[2]===true?3:lessons[3]===true?4:0;
    const heading=ix<0?t('サンフランシスコの怪事件','The Bay Area case'):ids[ix]+t('　',' · ')+names[ix];
    // Each scan's button has an id (letter and part: one of each on a page), so that the window it opens gives the focus
    // back to it after the page under the window was drawn again (the summary switch in the archive, V4-1).
    const scan=(src,label,i,part=0)=>'<button type="button" class="caseScan" id="caseScan'+i+'-'+part+'" data-scan="'+i+'" data-piece="'+part+'">'+
      '<img src="'+src+'" alt="'+label+'"><span>'+t('原紙の複製を拡大','Enlarge scan')+'</span></button>';
    const photo=()=>scan(['','z340.jpg','archive/z13.gif','archive/z32.jpg'][ix],t('手紙の原紙 ','Original letter ')+ids[ix],ix);
    // The summary setting changes the decoded texts, not the scans. Z13's and Z32's scans show the letters' words,
    // so with the setting on, a plain line comes first.
    const scanNote=(sharedBrief(ctx)?ctx.brief:ownBrief)?'<p class="caseCaption scanAhead">'+
      t('要旨だけ読む設定でも、原紙の写真はそのまま表示します。','Scans of the original letters are shown even with the summary setting.')+'</p>':'';
    let preface='',object='',lead='',body='',speech='',action='',seal='',below='',after='',coda='',gate='';
    switch(at){
      case 'intro':
        preface='<div class="casePreface"><p>'+t('1968〜69年、米国カリフォルニア州北部で連続殺傷事件が起きました。','In 1968 and 1969, a series of attacks took place in Northern California.')+'</p><p>'+
          t('ゾディアックと名乗る人物が新聞社に送った手紙には、次の4通の暗号文がありました。','A writer calling himself Zodiac sent letters to newspapers. These four ciphers were in those letters.')+'</p></div>';
        // The first use of 投函 in the case files says what it is.
        object='<div class="caseChrono">'+t('4通の暗号文と手紙の投函日（ポストに入れた日）','Four ciphers in mailing order')+'</div>'+
          '<p class="caseCaption">'+t('Zのあとの数字は、記号の数です。Z408なら、記号が408個並んでいます。','The number after Z is the number of symbols. Z408 has 408 of them.')+'</p>'+
          '<button type="button" id="readNotes" class="textLink">'+t('1通目を開くには、下の調査ノートへ ↓','Go to the notes below to open the first letter ↓')+'</button>'+
          '<p class="mailHint">'+t('1通目は右の調査ノートから開きます。','Open the first letter from the notes on the right.')+'</p>'+
          '<ol class="mailOrder">'+ids.map((id,i)=>'<li><span class="mailSlot">'+t((i+1)+'通目','No. '+(i+1))+'</span><div><time>'+dates[i]+'</time><strong>'+id+'</strong></div><span>'+names[i]+mailStatus(log,i,t,seals)+'</span></li>').join('')+'</ol>';
        lead=t('2通目を最後に読む理由','Why the second letter comes last');
        body=t('3通目、4通目が届いたころ、2通目のZ340はまだ謎のままでした。','When the third and fourth letters arrived, the second one, Z340, was still a mystery.')+
          '<span class="yearsApart"><span><b>'+t('投函','Mailed')+'</b><time datetime="1969-11">'+t('1969年11月','Nov. 1969')+'</time></span>'+
          '<strong>'+t('51年','51 years')+'</strong>'+
          '<span><b>'+t('内容が明らかに','Message revealed')+'</b><time datetime="2020-12">'+t('2020年12月','Dec. 2020')+'</time></span></span>'+
          t('まず1通目を開きましょう。2通目は中を見たら机の端に置き、3通目と4通目を読んだあとで戻ります。','Start with the first letter. Look inside the second, then set it aside until you have read the third and fourth.');
        speech=t('51年って、<strong>12歳</strong>の子が<strong>63歳</strong>になるまでの長さだよ。','Imagine being <strong>12</strong> when it was mailed. Fifty-one years later, you’d be <strong>63</strong>.');
        action=t('1通目のZ408を開く','Open Z408, the first letter');
        break;
      case 'papers':
      case 'hardens':{
        const full=at==='hardens'||parts===7;
        const count=[1,2,4].filter(bit=>parts&bit).length;
        object='<div class="caseChrono">'+(at==='papers'&&progress>=2?t('今回開けた封筒　','Opened this visit · '):t('新聞社に届いた手紙の複製　','Reproductions of the letters · '))+(full?3:count)+' / 3</div><div class="threeClips">'+
          papers.map((paper,i)=>{
            const opened=full||!!(parts&(1<<i));
            return '<div class="clipping">'+(opened?scan('archive/z408'+'abc'[i]+'.jpg',t(papersJa[i],paper),0,i):
              '<button class="sealPiece" data-paper="'+i+'" aria-label="'+t('開封する　','Open ')+'ABC'[i]+t('　'+papersJa[i],', '+paper)+'">'+
              '<span class="mail"><i></i></span>'+t('開封する','Open')+'</button>')+
              '<span><b>'+('ABC'[i])+'</b> '+t(papersJa[i].replaceAll('・','・<wbr>')+'<small lang="en">'+paper+'</small>',paper)+'</span></div>';
          }).join('')+'</div>';
        if(at==='papers'){
          lead=full?t('3社の手紙がそろった！','All three pages are here!'):t('3社に届いた封筒を開けよう','Open each newspaper’s envelope');
          // Sources differ on how long it took (within a week, some 20 hours of work), so this is what is reported.
          // The dates on the next page show only when the solution arrived.
          body=full?t('高校の先生のドナルド・ハーデンと妻のベティは、新聞に載ったこの暗号に取り組みました。2人は1週間ほどで解いたと伝えられています。',
            'Donald Harden, a high school teacher, and his wife Bettye took on the cipher printed in the newspapers. They are said to have solved it in about a week.'):
            t('同じ日に投函された3通です。3社の封筒を1つずつ押して、中の紙を並べてみましょう。','Three envelopes were mailed on the same day. Select each envelope to lay the pages out together.');
          if(!full&&progress>=2)body=t('3社の封筒をもう一度開けられます。結果を見直すなら、資料箱でZ408を開き、「対応表」を選びましょう。','You can reopen the three envelopes. To revisit the solution, open Z408 in the archive and select its key.');
          speech=full?t('1枚に136個ずつ。3枚を合わせて408個。これでZ408がそろったね。','136 symbols per sheet. All three together make 408. That’s Z408!'):t('1社だけでは、全体を見ることができなかったんだ。','No single newspaper had the whole message.');
          if(full)action=t('ハーデン夫妻の予想を試す','Try the Hardens’ guess');
          else below=[t('未開封の封筒を押してください。','Select a sealed envelope.'),t('左の未開封の封筒を押してください。','Select a sealed envelope on the left.')];
        }else{
          // No reward effects here: the decoded words are about killing.
          lead=t('8月8日、新聞社に届いた答え','A solution reaches the Chronicle on August 8');
          // Links the guess to "the Hardens' key" below: the three moves were only the start of the key.
          // "Eight days later" sets up the question of the strip below: eight days after what?
          // The last two sentences say what the strip is for (H26): the days until the reply arrived, kept to set beside
          // Z340's 51 years on the way back to it. One name for what arrived, 回答, as on the strip (rA-R8).
          body=t('夫妻はこのあとも語を当てはめては確かめ、対応表を広げていきました。2人の回答は、8日後の1969年8月8日にクロニクル紙に届きました。'+
              '届くまでの日数を、下の帯で数えておきましょう。あとでZ340と比べます。',
            'The Hardens went on placing words and checking them, and their key grew. Eight days later, on August 8, 1969, the Chronicle received their solution. '+
              'Use the strip below to count the days until the solution arrived. Later, you’ll compare that with how long Z340 took.');
          // After the strip, its answer (H26): the reply came six days after the cipher was printed (the strip's count from
          // the paper), which agrees with "about a week" (papers). Which day they solved it is not given: the sources
          // differ, and the strip's note already says the dates show only when the reply arrived.
          const printed=elapsed(CaseArchive.reports(t)[0][0],received);
          after='<p class="stripAnswer">'+t('回答が届いたのは、クロニクル紙に暗号が載ってから'+nb(printed+'日後')+'でした。「1週間ほどで解いた」という話と、日付は食い違いません。',
            'The solution arrived '+eWords[printed]+' days after the Chronicle printed the cipher. The dates do not contradict the story that they solved it in about a week.')+'</p>'+
            sprite()+'<p>'+t('夫妻の対応表で読むと、KILLは紙面の4か所に出てきます。Kの記号はいつも同じで、Lの記号は場所によって違います。',
            'With the Hardens’ key, KILL appears in four places. K always has the same symbol, but the symbols for L change from place to place.')+'</p>'+
            '<div class="killFour"><h3>'+t('KILLが出てくる4か所','The four KILLs')+'</h3>'+killPlaces.map(i=>signStrip(i,4,t(rowOf(i)+'行目','Row '+rowOf(i)),s=>z408.key[s],
              t(rowOf(i)+'行目の4つの記号：K、I、L、L','Row '+rowOf(i)+': K, I, L, L'),0)).join('')+'</div>';
          speech=t('本文は読めても、書き手の名前は書かれていなかったよ。最後の18個の記号は、英字に直しても意味の通る英語にならないんだ。','They could read the message, but it didn’t give the writer’s name. The last 18 symbols still don’t make sense as English.');
          coda='<div class="tailSigns"><h3>'+t('最後の18個の記号','The last 18 symbols')+'</h3>'+
            signStrip(z408.ct.length-18,18,'',s=>z408.key[s],t('最後の18個の記号を英字にすると、','The last 18 symbols as letters: ')+[...tail].join(' '))+'</div>'+
            letterText(t,sharedBrief(ctx)?ctx.brief:ownBrief);
          seal=stamp(log[0])+'<small>'+t('最後の18個の記号の意味は不明','The last 18 symbols remain unexplained.')+'</small>';action=t('2通目のZ340を開く','Open Z340, the second letter');
        }
        break;
      }
      case 'crib':
        // Frequency first, then the words the Hardens tried. The page itself is the object of this scene.
        // Why counting failed, from the key: E is 54 of the 408 letters, but its 7 symbols appear 9, 9, 8, 8, 8, 6 and 6 times.
        // Donald's first guess is from the Chronicle of August 9, 1969.
        preface='<div class="casePreface"><p>'+t('英語でいちばん多く使われる文字はEです。ところが、Z408でいちばん多く出てくる記号（'+countOf(topSign)+'回）が表していたのは、Eではなく、Mでした。ドナルドも最初は、この記号をEだと思ったと、1969年8月9日付のクロニクル紙で話しています。',
          'E is the most common letter in English. But the most common symbol in Z408, which appears '+countOf(topSign)+' times, stood for M, not E. Donald told the San Francisco Chronicle (August 9, 1969) that he, too, first took it for E.')+'</p>'+
          // The counts are in the figure; the paragraph keeps one sentence about them (round 3, M8).
          eSplit(t)+'<p>'+
          t('Eは'+nb(eSigns.length+'種類')+'の記号に分けて書かれていたので、どの記号も'+nb(eMost+'回')+'までしか出てきません。'+
            (same?'これは、'+nb('練習'+same)+'と同じ同音換字です。':nb('1つ')+'の英字にいくつもの記号を使うこの方法を、同音換字と呼びます。')+'記号を数えるだけでは、どの記号がどの英字かを決められません。',
          'E was split among '+eWords[eSigns.length]+' symbols, so none of them appears more than '+eWords[eMost]+' times. '+
            (same?'This is homophonic substitution, as in Practice '+same+'. ':'Using several symbols for one letter like this is called homophonic substitution. ')+'Counting the symbols cannot tell you which symbol stands for which letter.')+'</p><p>'+
          // The words Bettye guessed, not where I goes: that she thought the message began with I is said after the
          // choice of symbol below (H7; A&E names the two cribs, HISTORY the opening I).
          t('そこでハーデン夫妻は、文に出てきそうな語を当てはめていきました。ベティは、I（私は）とKILL（殺す）という語が出てくると考えたと伝えられています。',
          'So the Hardens tried words that were likely to appear. Bettye is said to have guessed that the message contained the words I and KILL.')+'</p></div>';
        object='<div class="caseChrono">'+t('新聞3紙の紙面（描き直し図）','The three pages, redrawn')+'</div>'+
          '<p class="caseCaption">'+t('原紙の記号を、読みやすく描き直した図です。左の小さな数字は、行の番号です。','The original symbols, redrawn for easier reading. The small numbers on the left are row numbers.')+'</p>'+
          '<div class="cribDesk">'+sprite()+'<div id="cribTools"></div><p id="killStatus" class="cribStatus" role="status" aria-atomic="true"></p>'+
          '<div id="cribProof"></div><p id="pickStatus" class="cribStatus" role="status" aria-atomic="true"></p>'+
          '<button type="button" class="textLink" id="toNotes" hidden>'+t('調査ノートへ ↓','To the field notes ↓')+'</button>'+
          '<div id="cribHint" class="cribHint" hidden></div>'+sheet(t)+'</div>';
        lead='';body='';speech='';
        // The full letter comes next. The same warning and choice as in the finale, before the way on.
        gate='<div class="cribGate" id="cribGate" hidden><p class="caseWarning">'+t('この先の手紙の全文には、<span class="unbroken">死や暴力</span>に触れる文があります。','The full letter ahead mentions death and violence.')+'</p>'+
          '<label class="briefOption"><input id="cribBrief" type="checkbox" aria-describedby="cribBriefNote"> '+t('死や暴力に触れる全文を省き、要旨だけ読む','Read a summary instead of the full text about death and violence')+'</label>'+
          '<small id="cribBriefNote">'+t('この設定は、最終章にも使われます。Z13とZ32の原紙の写真は、そのまま表示します。','This setting also applies to the finale. The scans of Z13 and Z32 are still shown.')+'</small></div>';
        action=t('8月8日、夫妻の答えが届く','August 8: the Hardens’ solution arrives');
        below=[t('紙面の操作ボタンへ','Go to the controls above'),t('左の紙面の操作ボタンへ','Go to the controls on the left')];
        break;
      case 'hold':
        object=photo();
        lead=t('この封筒はいったん机の端へ','Set this one aside for now');
        body=t('Z408から約3か月後、今度は1枚の紙に340個の記号が並んでいました。解読の知らせが届いたのは、ずっと先のことです。','About three months after Z408, a single sheet arrived with 340 symbols. It would be a long time before anyone could read it.');
        speech=t('この手紙が読まれるまでに51年もかかったんだ。いったん机の端に置いて、その後に届いた2通を見てみよう。','This letter waited 51 years for a solution. Let’s set it aside while we look at the next two.');
        action=t('Z340を脇に置いて、Z13を開く','Set Z340 aside and open Z13');
        break;
      case 'name':
      case 'nameNote':
        object=(at==='name'?scanNote:'')+photo()+'<p class="caseCaption">'+t('冒頭には「こちらはゾディアック。ところで、この前送った暗号は解けたか？　私の名前は――」と書かれています。そのすぐ下の1行がZ13です。',
          'The letter opens: “This is the Zodiac speaking. By the way have you cracked the last cipher I sent you? My name is —” In the scan, Z13 is the line just below “My name is.”')+'</p>';
        if(at==='name'){
          lead=t('名前が書かれている？','Did the writer give a name?');
          body=t('「私の名前は」に続くのは13個の記号です。書き手はここに名前があるとほのめかしました。','Thirteen symbols follow “My name is.” The writer suggests that they contain a name.');
          speech=t('そう書いてあれば、本名だと決めてもいいのかな？　自分で英字を当てはめてみてから、調査記録を開いてもいいよ。','Does the writer’s claim prove it’s a real name? You can try fitting letters yourself before you check the record.');
          // Optional: fit letters to the 13 symbols, then see why a fit settles nothing.
          coda=nameTrial(t);
          action=t('Z13の調査記録を開く','Check the Z13 record');
        }else{
          lead=t('本名だとは確認できない','A name has not been verified');
          // Like the Z408 entrance and the Z32 map: refer to the practice only for someone who has done it.
          body=t('いくつもの名前が候補に挙がりましたが、広く認められた解読結果はありません。'+
              (lessons[0]===true?'練習では、続きも英語になるかで答えを確かめました。':'答えが正しいかは、続きも英語になるかで確かめます（練習1で体験できます）。')+
              'Z13は記号が13個しかなく、確かめに使える続きがありません。書き誤りがあったと考えれば、当てはまる名前はもっと増えます。',
            'Many names have been proposed, but none is generally accepted. '+
              (lessons[0]===true?'In the practice letters, you checked an answer by seeing whether what followed was English too. ':
                'An answer is checked by seeing whether what follows is English too (you can try this in Practice 1). ')+
              'Z13 has only 13 symbols, so there is nothing more to check it against. Allow for a writing mistake or two, and even more names fit.');
          speech=t('「調査済」は、この手紙を確認したという印だよ。未解読のままでも押せるんだ。','The stamp means you have reviewed this letter. You can stamp it even if it is still unsolved.');
          seal=stamp({...log[2],status:t('未解読','Unsolved')});action=t('4通目のZ32を開く','Open Z32, the fourth letter');
        }
        break;
      case 'letter':
      case 'map':
        if(at==='letter'){
          object=scanNote+photo()+'<p class="caseCaption">'+t('いちばん下の2行がZ32です。','Z32 is at the bottom of the page.')+'</p>';
          lead=t('封筒にもう1枚、紙が入っている','Another sheet in the envelope');
          // Before the map opens, what the next page is for (H25): not a hunt on the map, a look at the symbols.
          body=t('手紙の最後に、32個の記号が並んでいます。書き手は、同封の地図とこの暗号から、爆弾を仕掛けた場所がわかると書いていました。'+
              'この机では、地図で場所を探すのではなく、暗号の記号を調べます。',
            'The letter ends with 32 symbols. The writer said that the enclosed map and these symbols would show where a bomb had been planted. '+
              'At this desk, you won’t search the map for a place. You’ll look at the cipher’s symbols instead.');
          speech=t('手紙のほかに何が届いたのか、地図を広げて確認しよう。','Let’s unfold the map to see what else arrived.');
          action=t('同封の地図を広げる（略図）','Unfold the map sketch');
        }else{
          object='<div class="mapPair">'+photo()+mapCard(t)+'</div>';
          lead=t('地図だけでは場所は確定しない','A map, but no verified location');
          // 29 kinds for 26 letters: homophones, or symbols that stand for no letter. Stated as a condition, since Z32 is unsolved.
          // The method is referred to the practice where it was met (3, else 4); counting, to Practice 2, where counting
          // found E. Neither is named to someone who has not done it.
          body=t('手紙には、サンフランシスコ湾周辺の道路地図が添えられていました。英語の文字は26種類なのに、32個の記号は29種類あります。どの記号も英字を表すなら、同じ英字に別の記号を使っていることになります（'+(same?nb('練習'+same)+'の':'')+'同音換字）。</p><p>'+
              '2回出てくる記号は3つだけで、'+(lessons[1]===true?nb('練習2')+'のように':'')+'数えても手がかりにならず、続きも英語になるかを確かめられません。地図があっても、広く認められた解読結果はありません。',
            'The letter came with a road map of the Bay Area. English has 26 letters, but these 32 symbols come in 29 kinds. If every symbol stands for a letter, some letters must have more than one symbol (homophonic substitution'+(same?', as in Practice '+same:'')+').</p><p>'+
              'Only three of the symbols appear twice, so counting'+(lessons[1]===true?' as in Practice 2':'')+' gives no clues, and there is no way to check that what follows is English. Even with the map, there is no generally accepted solution.');
          // The box below is where the claim above can be checked: the guide points there first, then the way on.
          // The stamp is named as on its button (「調査済」), apart from the marks the box puts on symbols (rA-R7).
          speech=t('「2回出てくる記号は3つだけ」かどうかは、下の「同じ記号を探す」で自分でも確かめられるよ。調べ終えたら「調査済」の印を押して、Z340に戻ろう。',
            'You can check “only three symbols appear twice” yourself with “Find the symbols that repeat” below. When you’re done, stamp this letter as reviewed and go back to Z340.');
          // Optional: press a symbol to see its copies, and check "only three appear twice" for yourself.
          coda=huntTrial(t);
          seal=stamp({...log[3],status:t('未解読','Unsolved')});action=t('Z340を机の中央に戻す','Bring Z340 back to the center');
        }
        break;
      case 'return':
        object='<button type="button" class="returnPacket" id="reopen" data-scan="1"><span class="mail"><i></i></span><b>Z340</b><span>'+t('資料箱で原紙の複製を見る','Inspect the scan in the archive')+'</span></button>';
        lead=t('1969年11月から、2020年12月へ','November 1969 to December 2020');
        // Eight days from the postmark to the reply's arrival, not the time spent solving (as on the strip, G6), and the
        // strip is where they were counted (H26). One name for what arrived, 回答, as at Z408 (rA-R8). In English, Z408
        // is named in the clause about the mailing, so "it" cannot be read as the solution (rB-R6).
        body=t('さっき数えたとおり、ハーデン夫妻の回答は、Z408の投函から'+nb('8日後')+'に届きました。机の端に置いていたZ340が読まれるまでには、'+nb('51年')+'かかりました。2020年12月、デビッド・オランチャク、サム・ブレイク、ヤール・ファン・エイクの'+nb('3人')+'のチームが、この手紙を読みました。',
          'As you counted earlier, the Hardens’ solution reached the Chronicle eight days after Z408 was mailed. Z340, the envelope we set aside, took fifty-one years to be read. In December 2020, a team of three—David Oranchak, Sam Blake and Jarl Van Eycke—finally read it.');
        speech=t('夜明けまで、あと少し。あのときの発見を一緒にたどろう。','Dawn is close. Let’s retrace their discovery together.');
        action=t('最終章へ　Z340をもう一度開く','Continue to the Z340 finale');
        break;
    }
    if(at==='hardens')object=pressCut(t,0)+object;
    if(at==='hold')object+=pressCut(t,1);
    if(at==='return')object+=pressCut(t,2)+yearsStrip(t,guide);
    const sign=!!seal&&!(seals&(1<<ix));
    const signed=seal&&!sign;
    const guess=at==='crib';
    // Z408's key, once the message is read (D1): the desk adds it to the archive and opens it there (ctx.openKey). Under
    // the result (.stamped) and above the stamp, so the message and its result stay together (R25). A plain button: the
    // stamp and the way on keep the lead. Its name says where the key goes, before and after it is added (D6).
    const keyButton=at==='hardens'&&typeof ctx.openKey==='function'?'<button type="button" id="caseKey" aria-haspopup="dialog">'+(ctx.boxIcon||'')+
      '<span>'+CaseArchive.keyLabel(t,0,ctx.keyFiled===true)+'</span></button>':'';
    el.dataset.scene=at;
    // The guess keeps a thinking face, even when it works. The words are about killing.
    el.dataset.mood=({intro:'think',papers:parts===7?'joy':'think',crib:'think',hardens:'surprise',hold:'surprise',
      name:'think',nameNote:'think',letter:'surprise',map:'think',return:'joy'})[at];
    el.innerHTML='<div class="paper caseObject"><div class="caseHeading"><span>'+index+'</span><span class="nightClock">'+t('机の時計　','Desk clock · ')+night(at)+'</span></div>'+
      '<h1 id="caseTitle" tabindex="-1">'+heading+'</h1>'+preface+
      (at==='intro'?object:'<div class="paperLine">'+(ix<0?'':'<span class="sentDate">'+t('投函日　','Mailed ')+dates[ix]+'</span>')+
      '<button type="button" id="readNotes" class="textLink">'+t('調査ノートを見る ↓','Field notes ↓')+'</button></div>'+object)+'</div>'+
      '<article class="paper caseNotes"><div class="pin"></div><div class="caseHeading">'+t('調査ノート','Field notes')+'</div>'+
      '<h2 id="caseLead" tabindex="-1">'+lead+'</h2><p>'+(guess?'<span id="cribBody"></span>':body)+'</p>'+
      (at==='hardens'?dateStrip(t,guide):'')+after+
      (at==='intro'&&!guide?'':'<div class="memoGuide'+(guide?' withGuide':'')+'"><div class="speech">'+(guide?'<b>'+t('ミジンコ','Daphnia')+'</b>':'')+(guess?'<span id="cribSay"></span>':speech)+'</div>'+(guide?window.Familiar.icon():'')+'</div>')+
      coda+
      (seal?'<div class="stamped">'+seal+'</div>':'')+keyButton+
      (sign?punch(t,ids[ix]):signed?'<strong class="inkReceipt">'+t(ids[ix]+'　調査済',ids[ix]+' · Reviewed')+'</strong>':'')+
      // The finale uses the reading order, which Practices 1 and 4 teach (4.1 and 4.6 of the four-step design).
      (pending>=0?'<p class="caseAdvice" id="caseAdvice">'+t('最終章では、練習1と練習4で学ぶ、読む順番の見つけ方を使います。先にすませると、迷わずに進めます。',
        'The finale uses what you learn in Practices 1 and 4 about finding the reading order. It’s easier to follow if you do them first.')+'</p>'+
        '<div class="caseChoice"><button type="button" class="primary" id="casePractice" aria-describedby="caseAdvice">'+t('練習'+(pending+1)+'へ','Go to Practice '+(pending+1))+arrow+'</button>'+
        '<button type="button" id="caseNext" aria-describedby="caseAdvice">'+t('このまま最終章へ','Go straight to the finale')+'</button></div>':
        gate+(action?'<button class="primary" id="caseNext"'+(sign||guess?' hidden':'')+'>'+action+arrow+'</button>':'')+
        // One column puts the paper above these notes, two columns to their left (story.css shows one of the two).
        (below?'<button type="button" id="openReminder"><span class="upward">'+below[0]+' <span aria-hidden="true">↑</span></span>'+
          '<span class="leftward"><span aria-hidden="true">←</span> '+below[1]+'</span></button>':''))+
      (at!=='intro'?'<button class="textLink" id="caseIndex">'+t('4通の投函順を見る','See mailing order')+'</button>':'')+'</article>';
    // Every number keeps its Japanese unit on one line, in the notes as in the status lines (V4-5).
    keepUnits(el);
    el.querySelectorAll('[data-paper]').forEach(btn=>btn.onclick=()=>go({at,parts:parts|(1<<btn.dataset.paper)}));
    el.querySelectorAll('[data-scan]').forEach(btn=>btn.onclick=()=>inspect(+btn.dataset.scan,+btn.dataset.piece||0,btn));
    const next=el.querySelector('#caseNext'),list=el.querySelector('#caseIndex');
    if(next){
      const proceed=()=>go({at:scenes[pos+1],parts:0});
      next.onclick=at==='return'?ctx.forward(proceed):proceed;
    }
    const practice=el.querySelector('#casePractice');
    if(practice)practice.onclick=()=>ctx.practice(pending);
    const notes=el.querySelector('#readNotes');
    if(notes)notes.onclick=()=>{
      const target=el.querySelector('#caseLead');
      target.focus({preventScroll:true});
      target.scrollIntoView({block:'start'});
    };
    wireStamp(el,t,ix,ctx.stamp);
    const key=el.querySelector('#caseKey');
    if(key)key.onclick=()=>ctx.openKey(key);
    if(guess){wireCrib(el,t,guide,ctx);wireGate(el,ctx)}
    if(at==='hardens')wireLetter(el,t,ctx);
    if(at==='name')wireName(el,t);
    if(at==='map')wireHunt(el,t);
    const reminder=el.querySelector('#openReminder');
    if(reminder)reminder.onclick=()=>{
      const target=el.querySelector('[data-paper],[data-ipick],#killDial,[data-pick]');
      target?.focus({preventScroll:true});
      target?.scrollIntoView({block:'center'});
    };
    if(list)list.onclick=ctx.list;
  }
  function reset(){
    nameTry.letters={};nameTry.neuman=false;nameTry.open=false;
    huntReset();
    crib=fresh();ownBrief=true;
  }
  return {render,restore,reset,night,name,register,ledger,punch,wireStamp,chronology,dateStrip,yearsStrip,dawnReflection,turnTime,result,
    sign:drawSign,step:at=>steps[at]??0,z408:{ct:z408.ct,key:{...z408.key},crib:[...settled.keys()]}};
})();

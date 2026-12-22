'use strict';
// Three fictional letters, separate from the historical papers and their records.
window.PostDesk=(()=>{
  const letters=[
    {title:['浜辺から','From the shore'],gap:13,
      body:'The tide was low this morning. I found a small shell in the sand and put it in my pocket. It made me think of you.',
      ja:'今朝は潮が引いていました。砂の中に小さな貝殻を見つけて、ポケットに入れました。ふと、あなたのことを思い出しました。',
      words:['TIDE は「潮」、SAND は「砂」。','Look for a word about the sea and something on the beach.'],
      stamp:'M5 29Q10 25 15 29T25 29T35 29M6 33Q11 29 16 33T26 33T36 33M7 22H34L29 27H12ZM19 22V5L5 19H19M22 10V19H31Z'},
    // The last sentence answers the question. It keeps 75 letters, the tallest bar at gap 8 and both fragments.
    // Its gap is smaller than a row, so the solved page says a gap need not be a row plus one or two (rowNote).
    {title:['電信室の朝','At the telegraph'],gap:8,rowNote:true,
      body:'I tapped a word on the telegraph key. Do you see the dots and dashes on the tape? They mean HELLO.',
      ja:'電鍵をたたいて、1つの単語を送りました。紙テープに点と線が見えますか。この点と線は、HELLO（こんにちは）という意味です。',
      words:['I ｜ TAPPED は「私はたたいた」、THE ｜ DOTS は「点」。','Look for an action and the marks it makes.'],
      stamp:'M4 30H36V33H4ZM15 29V20L21 19V29M6 22L34 16M30 16V13M25 12H35V9H25ZM7 22V28M21 6H27M5 6H8M12 6H15'},
    // Both of the two tallest bars start with words. Only one also gives STAR MAP.
    {title:['星空の約束','Under the stars'],gap:15,
      body:'Tonight we meet at my school to open a new star map. We need a small torch for the trip.',
      ja:'今夜は私の学校に集まって、新しい星図を広げます。行き帰りには小さな懐中電灯が必要です。',
      words:['THE MOON は「月」。TONIGHT は「今夜」。途中に STAR MAP（星図）があるのは？','THE MOON and TONIGHT both fit the title. Which one gives STAR MAP in the middle?'],
      stamp:'M6 30L14 16L21 22L31 8M6 26V34M2 30H10M14 13V19M11 16H17M21 19V25M18 22H24M31 3V13M26 8H36M32 26V32M29 29H35'}
  ].map((letter,id)=>{
    const plain=letter.body.toUpperCase().replace(/[^A-Z]/g,'');
    const n=plain.length;
    const cells=Array(n);
    [...plain].forEach((c,i)=>{cells[(i*letter.gap)%n]=c});
    const sheet=cells.join('');
    if(sheet.length!==n)throw new Error('Practice path does not cover the paper');
    const counts=Array.from({length:30},(_,i)=>Ink.count(sheet,i+1).total);
    const peaks=counts.map((_,i)=>i+1).sort((a,b)=>counts[b-1]-counts[a-1]);
    return {...letter,id,plain,sheet,n,counts,peaks};
  });
  // Cells in a row of the paper, as post.css lays out .postGrid at every width.
  const across=12;
  const fresh=id=>({id,gaps:[],gap:1,hint:0,solved:false,rejected:0,middle:false});
  const copy=s=>({...s,gaps:[...s.gaps],sheets:{...s.sheets}});
  // The strip of the lead, drawn: cells 1 to 12 make the first row, the strip goes on from the end of a row to the
  // start of the next, and after the last cell (n) it comes back to cell 1. Cell numbers only, no letters.
  function stripFigure(n,t){
    const box=(x,y,label)=>'<rect x="'+x+'" y="'+y+'" width="22" height="18" rx="2"/><text x="'+(x+11)+'" y="'+(y+13)+'">'+label+'</text>';
    const dots=(x,y)=>'<text class="gap" x="'+x+'" y="'+(y+13)+'">…</text>';
    const row=(y,a)=>box(6,y,a)+box(31,y,a+1)+box(56,y,a+2)+dots(90,y)+box(110,y,a+across-1);
    return '<figure class="postStrip" role="img" aria-label="'+t('帯の図。1〜'+across+'番が1行目で、帯は'+across+'番から次の行の'+(across+1)+'番へ続きます。最後の'+n+'番の次は1番に戻ります。',
      'A diagram of the strip. Cells 1 to '+across+' make the first row, and the strip goes on from cell '+across+' to cell '+(across+1)+' at the start of the next row. After the last cell, '+n+', it goes back to cell 1.')+'">'+
      '<svg viewBox="0 0 250 100" aria-hidden="true">'+row(4,1)+row(40,across+1)+
      '<text class="gap" x="17" y="89">⋮</text>'+box(150,74,n)+box(214,74,1)+
      // From the end of row 1 back to the start of row 2, then the way back from the last cell to cell 1.
      '<path class="run" d="M132 13H140Q146 13 146 19V25Q146 31 140 31H8Q2 31 2 37V45Q2 49 5 49"/><path class="run" d="M1 44L5 49L1 54"/>'+
      '<path class="run" d="M132 49H140Q146 49 146 55V62"/><path class="run" d="M142 58L146 63L150 58"/><path class="run back" d="M172 83H210"/><path class="run" d="M205 78L211 83L205 88"/>'+
      '</svg></figure>';
  }
  function invite(done,t){
    return '<button type="button" class="postLink" data-post><span>'+
      t(done.length===3?'別の手紙を読み返す':'別の手紙を解いてみる',done.length===3?'Revisit the other letters':'Solve a different letter')+
      '</span><small>'+t('解読済 ','Solved ')+done.length+' / 3 →</small></button>';
  }
  function hintLabel(t,guide){return (guide?'<img alt="" src="art/guide.svg">':'')+t('ヒント','Hint')}
  function render(host,s,ctx){
    const {t,play,announce,done,guide,calm}=ctx;
    const $=selector=>host.querySelector(selector);
    const a=letters[s.id],{sheet,n,counts,peaks}=a;
    // Only what the player has seen is named (H11, 4.5): the practices with gaps solved (ctx.edges: Practices 1 and 4,
    // where the bottom edge leads back to the top), and the sums met there, +1 in Practice 1 (14 = 13 + 1), +2 in
    // Practice 4 (17 = 15 + 2) or in the finale (19 = 17 + 2). With none of them, the letters stay general.
    const edges=ctx.edges||{};
    const practices=edges.p1&&edges.p4?['練習1・4','Practices 1 and 4']:edges.p1?['練習1','Practice 1']:edges.p4?['練習4','Practice 4']:['練習の手紙','the practice letters'];
    const plusOne=edges.p1,plusTwo=edges.p4||edges.finale;
    const sums=plusOne&&!plusTwo?['＋1','plus one']:plusTwo&&!plusOne?['＋2','plus two']:['＋1や＋2','plus one or two'];
    const title=l=>t(...l.title);
    // The middle: the letter halfway through the reading at gap g (letter n/2 + 1). A gap that shares a factor with n
    // comes back to cell 1 before every cell is read; where that puts the halfway letter on cell 1 again (86 letters, an
    // even gap), the middle would be the opening once more. There it starts at the first cell from the paper's middle
    // that the opening never reaches (cell 44), read at the same gap (V2-11). lap: the letters read before cell 1 comes
    // back, 0 when the middle is the halfway letter.
    const half=Math.floor(n/2);
    const gcd=(x,y)=>y?gcd(y,x%y):x;
    function middleOf(g){
      const at=half*g%n;
      if(at)return {at,lap:0};
      let c=half;
      while(c%gcd(g,n)===0)c++;
      return {at:c,lap:n/gcd(g,n)};
    }
    const sequence=(g,middle=false,len=7)=>Array.from({length:len},(_,i)=>((middle?middleOf(g).at:0)+i*g)%n);
    const read=(g,middle=false,len=7)=>sequence(g,middle,len).map(i=>sheet[i]).join('');
    // Seven letters of an opening or of the middle, or the seven after an opening, are only part of a reading: "…" after
    // them on screen, as on the desk (table.js ellipsis; the owner, 12/19 and 12/21). Speech leaves it out (aria-hidden;
    // the hint is read aloud through said).
    const ellipsis='<i class="more" aria-hidden="true">…</i>';
    const said=el=>{const copy=el.cloneNode(true);copy.querySelectorAll('[aria-hidden="true"]').forEach(e=>e.remove());return copy.textContent};
    // A number keeps its unit on one line (Japanese), in the lines of words: the lead, the path's line, the task, the
    // feedback, the hints and the pairs counted, the solved letter's notes (as on the desk, table.js keepUnits). Not the
    // cards, whose spans are boxes.
    const keep=el=>{if(el&&ctx.keepUnits)ctx.keepUnits(el)};
    const stamp=l=>'<svg class="postStamp" aria-hidden="true" viewBox="0 0 40 40"><path d="'+l.stamp+'"/></svg>';
    const gapLabel=g=>t('間隔'+g,'Gap '+g);
    const trialLabel=g=>gapLabel(g)+t('・'+counts[g-1]+'回',' · '+counts[g-1]+(counts[g-1]===1?' repeat':' repeats'));
    // Read aloud as on the desk's slider ("Gap 14, 26 repeats"): a comma, not the middle dot of the screen.
    const spokenLabel=g=>gapLabel(g)+t('、'+counts[g-1]+'回',', '+counts[g-1]+(counts[g-1]===1?' repeat':' repeats'));
    function turn(id,again=false){
      ctx.leaveMessage();
      // Keep unfinished choices on the desk while visiting the other letters.
      const {sheets={},...current}=s;
      sheets[s.id]=current;
      const next=again?fresh(id):sheets[id]||{...fresh(id),solved:done.includes(id)};
      Object.assign(s,next,{sheets});
      play('seal');render(host,s,ctx);scrollTo(0,0);$('#postTitle').focus({preventScroll:true});
    }
    host.innerHTML='<header class="postHead"><button type="button" id="leavePost">'+t('← 元の画面へ','← Back')+'</button>'+
      // "Extra": Practices 1 and 4 are practice letters too, and the lead below compares the edges with theirs.
      '<span>'+t('練習用に作った手紙　','Extra practice letters · ')+done.length+' / 3</span></header>'+
      '<nav class="pocket" aria-label="'+t('手紙を選ぶ','Choose a letter')+'">'+letters.map(l=>
        '<button data-note="'+l.id+'"'+(s.id===l.id?' aria-current="page"':'')+'>'+stamp(l)+'<span>'+
        '<small>'+t('手紙','Letter')+' '+(l.id+1)+t('　',' · ')+(done.includes(l.id)?t('✓ 済','✓ Solved'):t('未解読','Unsolved'))+'</small>'+title(l)+'</span></button>').join('')+'</nav>'+
      '<div class="postDesk"><article class="paper postSheet"><div class="postTop"><h1 tabindex="-1" id="postTitle">'+title(a)+'</h1>'+
      (s.solved?'<strong class="postSeal">'+t('解読済','Solved')+'</strong>':'<button id="postHelp" aria-controls="postHint" aria-expanded="false">'+hintLabel(t,guide)+'</button>')+
      // How the edges join differs from the practices with gaps. Say so, rather than tie the gap to the row width. Only a
      // practice the player has solved is named (ctx.edges, H11): this letter also opens from the finale and the record.
      '</div><p class="postLead">'+t('この手紙の'+n+'文字は、1本の帯として並べ替えてあります。帯は行の終わりから次の行の頭へ続き、最後の文字の次は1番に戻ります。'+practices[0]+'の「下の端の次は上の端」とは、端のつなぎ方が違います。',
        'Here the '+n+' letters were rearranged as one strip. The strip runs from the end of each row to the start of the next, and after the last letter it goes back to cell 1. Its ends join differently from '+practices[1]+', where the bottom edge leads back to the top.')+'</p>'+
      stripFigure(n,t)+
      '<div id="postHint" hidden></div><div class="postGrid" role="img" aria-label="'+t('暗号文 ','Ciphertext ')+sheet+'">'+
      [...sheet].map(c=>'<span>'+c+'</span>').join('')+'</div><div id="paperTrack"></div><button id="seekBars" class="textLink">'+(s.solved?t('読めた手紙へ ↓','Read the letter ↓'):t('グラフで試す ↓','Try the graph ↓'))+'</button></article>'+
      '<article class="paper postMemo"><div class="pin"></div><div id="postWork"></div></article></div>';
    keep($('.postLead'));
    $('#leavePost').onclick=ctx.exit;
    $('#seekBars').onclick=()=>{
      const heading=$('#postWork h2');heading.tabIndex=-1;heading.focus({preventScroll:true});
      $('.postMemo').scrollIntoView({block:'start'});
    };
    host.querySelectorAll('[data-note]').forEach(b=>b.onclick=()=>{if(+b.dataset.note!==s.id)turn(+b.dataset.note)});
    const ink=[...host.querySelectorAll('.postGrid span')];
    function track(){
      const g=s.solved?a.gap:s.gap,slow=ctx.pace?.()||1;
      const list=sequence(g,s.middle);
      const active=s.solved||s.gaps.length;
      const lap=s.middle?middleOf(g).lap:0;
      const start=!s.middle?t('1番が出発点です。','Start at cell 1.'):lap?
        t('この間隔では、'+lap+'文字読むと1番に戻るので、文の途中は紙の'+(list[0]+1)+'番から読みます。',
          'At this gap, the path comes back to cell 1 after '+lap+' letters, so the middle starts at cell '+(list[0]+1)+'.'):
        t('全'+n+'文字の中ほど、'+(half+1)+'文字目が紙の'+(list[0]+1)+'番です。',
          'Start halfway through. Letter '+(half+1)+' of '+n+' is in cell '+(list[0]+1)+'.');
      ink.forEach((el,i)=>{
        const k=list.indexOf(i);
        el.className=active&&k===0?'from':active&&k>0?'lit':'';
        el.style.setProperty('--i',k);
        if(active&&k>=0&&!calm())el.animate([{opacity:.35,transform:'scale(.82)'},{opacity:1,transform:'scale(1)'}],{duration:210*Math.max(1,slow),delay:58*k*slow,fill:'backwards'});
      });
      $('#paperTrack').innerHTML=active?
        '<div class="postSwitch"><button data-part="0" aria-pressed="'+!s.middle+'">'+t('書き出し','Opening')+'</button><button data-part="1" aria-pressed="'+s.middle+'">'+t('文の途中','Middle')+'</button></div>'+
        '<div class="pathSteps">'+list.map((i,k)=>'<button aria-label="'+t((k+1)+'文字目、'+(i+1)+'番の','Letter '+(k+1)+', cell '+(i+1)+', ')+sheet[i]+'" data-cell="'+k+'"><small>'+(i+1)+'</small>'+sheet[i]+'</button>').join('')+'</div>'+
        '<small id="trailRule" role="status">'+(s.middle?start+t('文字を押してみよう。',' Select a letter to trace it.'):t('間隔'+g+'。上の数字はマスの番号です。文字を押して、移動を確かめよう。','Gap '+g+'. The numbers above are cell numbers. Select a letter to trace its jump.'))+'</small>':
        '<p class="fine">'+t('棒を選ぶと、ここに7文字の道筋が現れます。','Choose a bar to trace seven letters here.')+'</p>';
      keep($('#trailRule'));keep($('#paperTrack .fine'));
      host.querySelectorAll('[data-cell]').forEach(b=>b.onclick=()=>{
        const k=+b.dataset.cell,to=list[k]+1,from=list[k-1]+1;
        const sum=from+g;
        const equation=k===0?start:
          sum>n?t(from+'＋'+g+'＝'+sum+'。'+n+'番を過ぎるので、'+sum+'−'+n+'＝'+to+'番です。',
            from+' + '+g+' = '+sum+'. Past the end, subtract '+n+' to reach cell '+to+'.'):
          t(from+'番から'+g+'マス進むと、'+from+'＋'+g+'＝'+to+'番です。',from+' + '+g+' = '+to+'.');
        $('#trailRule').textContent=equation;keep($('#trailRule'));
        host.querySelectorAll('[data-cell]').forEach(item=>item.setAttribute('aria-pressed',item===b));
        ink.forEach((el,i)=>el.classList.toggle('tracked',i===to-1));play('mark');
      });
      host.querySelectorAll('[data-part]').forEach(b=>b.onclick=()=>{
        s.middle=b.dataset.part==='1';track();play('mark');
        $('[data-part="'+Number(s.middle)+'"]').focus({preventScroll:true});
      });
    }
    const tall=peaks.filter(g=>g!==1);
    function hint(){
      const panel=$('#postHint'),btn=$('#postHelp');
      panel.hidden=!s.hint;btn.setAttribute('aria-expanded',!!s.hint);
      if($('#highBars'))$('#highBars').hidden=!s.gaps.length&&!s.hint;
      if(!s.hint){panel.innerHTML='';return}
      // Gap 1 reads the rearranged paper as it lies (its repeats are chance), so the tall bars leave it out. Where it is
      // one of the two tallest, hint 2 says so before naming the two to compare.
      const pair=tall.slice(0,2).sort((x,y)=>x-y),skipOne=peaks.slice(0,2).includes(1);
      const lines=[t('背の高い棒を2本探そう。いちばん高い棒も、候補の1つです。','Look for two tall bars. The tallest one is one of the candidates.'),
        (skipOne?t('間隔1は、並べ替えた紙をそのまま読む間隔なので外して、間隔'+pair.join('と')+'の2本を比べよう。','Gap 1 just reads the rearranged paper as it lies, so leave it out and compare gaps '+pair.join(' and ')+'. '):
          t('間隔'+pair.join('と')+'の2本を比べよう。','Compare gaps '+pair.join(' and ')+'. '))+t(...a.words),
        t('間隔'+a.gap+'で読むと、書き出しが '+read(a.gap)+ellipsis+'、途中が '+read(a.gap,true)+ellipsis+' です。','At gap '+a.gap+' the opening is '+read(a.gap)+ellipsis+' and the middle is '+read(a.gap,true)+ellipsis)];
      panel.innerHTML='<div class="flex"><b>'+t('ヒント','Hint')+' '+s.hint+' / 3</b>'+
        '<button id="morePostHint">'+(s.hint===3?t('閉じる','Close'):t('次のヒント','Next hint'))+'</button></div><p>'+lines[s.hint-1]+'</p>';
      keep(panel.querySelector('p'));
      $('#morePostHint').onclick=()=>give((s.hint+1)%4);
    }
    // What the hint says aloud: its number, then its words, without the button.
    function give(level){
      s.hint=level;hint();play('hint');
      if(level)announce($('#postHint b').textContent+t('　',': ')+said($('#postHint p')));
      $(level?'#morePostHint':'#postHelp').focus({preventScroll:true});
    }
    const work=$('#postWork');
    if(s.solved){
      track();
      // Under the stars: all ten repeats at gap 8 pair letters five apart in the message, so none are neighbors.
      const top=peaks[0],high=counts[top-1],mine=counts[a.gap-1],fewer=high-mine;
      work.innerHTML='<h2>'+t('手紙が読めました','You read the letter')+'</h2><p class="postFact">'+
        (top!==a.gap?t('いちばん高い棒は間隔'+top+'（'+high+'回）で、書き出しは THE\u00a0MOON（月）と読めます。ただ、文の途中に STAR\u00a0MAP（星図）が出てきたのは、'+fewer+'回少ない間隔'+a.gap+'（'+mine+'回）のほうでした。'+
          '間隔'+top+'の'+high+'回は、どれも偶然そろった組で、もとの文では隣どうしではありませんでした。棒の高さの差が小さいときは、どちらも読んで決めます。',
        'The tallest bar is gap '+top+' ('+high+' repeats), and its opening reads THE\u00a0MOON. But STAR\u00a0MAP appeared in the middle only at gap '+a.gap+', with '+(fewer===1?'one fewer repeat':fewer+' fewer repeats')+' ('+mine+'). '+
          'All '+high+' repeats at gap '+top+' were chance pairs. Those letters were not neighbors in the message. When two bars are this close, read both to decide.'):
        t('間隔'+a.gap+'で読むと、書き出しも途中も英語になり、そのまま最後まで読めました。手紙の全文は下のとおりです。',
        'At gap '+a.gap+', both the opening and the middle read as English, and so does the rest. Here is the whole letter.'))+'</p>'+
        (a.rowNote?'<p class="postFact">'+t('この手紙の1行は'+across+'マスで、間隔は'+a.gap+'でした。間隔は、1行のマス数'+sums[0]+'になるとは限りません。',
          'Each row of this letter has '+across+' cells, and the gap was '+a.gap+'. A gap is not always the number of cells in a row '+sums[1]+'.')+'</p>':'')+
        '<p lang="en" class="written">'+a.body+'</p><details class="translation"'+t(' open','')+'><summary>'+t('日本語訳','Japanese translation')+'</summary><p lang="ja">'+a.ja+'</p></details>'+
        '<div class="postFinish"><button id="nextPost" class="primary"></button><button id="samePost">'+t('この手紙をもう一度','Try again')+'</button></div>';
      work.querySelectorAll('.postFact, .translation p').forEach(keep);
      const next=letters.find(l=>!done.includes(l.id));
      $('#nextPost').textContent=next?t('次の手紙へ　','Next · ')+title(next)+' →':t('元の画面に戻る','Return');
      $('#nextPost').onclick=ctx.forward(next?()=>turn(next.id):ctx.exit);
      $('#samePost').onclick=()=>turn(a.id,true);
      return;
    }
    // The two places named, as the cards below name them (K20).
    work.innerHTML='<h2>'+t('同じ間隔で、書き出しと文の途中を読もう','Read the opening and the middle at the same gap')+'</h2>'+
      '<p id="postTask" role="status"></p><div class="postChart"><div class="legend">'+t('同じ組のくり返し','Repeated pairs')+
      '<span id="postCount"></span></div><div class="bars">'+counts.map((c,i)=>
        '<button class="bar" tabindex="-1" data-step="'+(i+1)+'" aria-label="'+spokenLabel(i+1)+'" style="--h:'+Math.max(1,c/counts[peaks[0]-1]*94)+'%"><i></i><small>'+
        (i===0||(i+1)%5===0?i+1:'')+'</small></button>').join('')+'</div></div>'+
      '<div class="dial"><button id="postLess" aria-label="'+t('間隔を1減らす','Decrease gap')+'">−</button>'+
      '<input type="range" min="1" max="30" id="postDial" aria-label="'+t('読み取る間隔','Reading gap')+'">'+
      '<button id="postMore" aria-label="'+t('間隔を1増やす','Increase gap')+'">+</button></div>'+
      '<div class="highBars" id="highBars" hidden><span>'+t('高い棒','Tall bars')+'</span>'+tall.slice(0,3).sort((x,y)=>x-y).map(g=>
        '<button data-high="'+g+'">'+gapLabel(g)+'</button>').join('')+'</div>'+
      '<div id="postChoices"></div><div id="postFeedback" role="status"></div>'+
      '<details id="postPairs" hidden><summary>'+t('棒の高さを確かめる','How the bar was counted')+'</summary><div></div></details>'+
      '<button class="textLink" id="askPost">'+t('ヒントを見る ↑','Hint ↑')+'</button><button class="textLink" id="goTrack">'+t('紙の上で確かめる ↑','Trace on paper ↑')+'</button>';
    function test(g){
      if(read(g,false,n)===a.plain){
        s.solved=true;s.gap=g;s.hint=0;
        const painted=ctx.win(s.id);play('pair');render(host,s,ctx);
        const h=$('#postWork h2');h.tabIndex=-1;h.focus({preventScroll:true});
        h.scrollIntoView({block:'nearest'});
        painted?.();
        if(!calm())$('.written').animate([{opacity:.2,filter:'blur(2px)'},{opacity:1,filter:'none'}],{duration:640});
      }else{
        s.rejected=g;s.gap=g;
        update();play('tick');
        $('[data-try="'+g+'"]').focus({preventScroll:true});
        $('#postFeedback').scrollIntoView({block:'nearest'});
      }
    }
    function dialLabel(g,show=true){
      const dial=$('#postDial');
      dial.setAttribute('aria-valuetext',spokenLabel(g));
      $('#postLess').disabled=g===1;$('#postMore').disabled=g===30;
      $('#postCount').textContent=show?trialLabel(g):t('間隔 1〜30','Gaps 1–30');
    }
    function update(){
      const tried=s.gaps.length;
      $('#postDial').value=s.gap;dialLabel(s.gap,tried);
      host.querySelectorAll('[data-step],[data-high]').forEach(b=>b.setAttribute('aria-pressed',!!tried&&+(b.dataset.step||b.dataset.high)===s.gap));
      // The shortcut buttons for the three tallest bars come after the first bar, or with a hint.
      $('#highBars').hidden=!tried&&!s.hint;
      $('#postTask').textContent=!tried?t('高い棒を2本選ぼう。棒を押すか、つまみで選べます。','Choose two tall bars. Select a bar or use the slider.'):
        tried===1?t('もう1本、別の棒を選んで読み比べよう。高い棒は、下のボタンでも選べます。','Pick a different bar to compare. You can also pick a tall bar with the buttons below.'):
        t('書き出しも途中も英語になる方で、続きを読もう。','Read on at the gap where both the opening and the middle are English.');
      keep($('#postTask'));
      $('#postChoices').innerHTML=s.gaps.slice().sort((x,y)=>x-y).map(g=>{
        const inner='<small>'+trialLabel(g)+'</small><span>'+t('書き出し','Opening')+'</span><code>'+read(g)+ellipsis+'</code><span>'+t('文の途中','Middle')+'</span><code>'+read(g,true)+ellipsis+'</code>';
        return tried===1?'<div>'+inner+'</div>':'<button data-try="'+g+'">'+inner+'<b>'+t('続きを読む','Read on')+' →</b></button>';
      }).join('')+(tried===1?'<div class="emptyTrial">'+t('2本目の棒を選ぼう','Choose a second bar')+'</div>':'');
      if(s.rejected){
        const start=read(s.rejected),more=read(s.rejected,false,14).slice(7);
        // Letters only, so the note can take the "…" as HTML (no period after it in English, as on the desk).
        $('#postFeedback').innerHTML=start==='THEMOON'?t('THE MOON は「月」。文の途中の '+read(s.rejected,true)+ellipsis+' も読めるかな？　もう一方の途中と比べよう。','THE MOON fits. Can you read '+read(s.rejected,true)+ellipsis+' in the middle? Compare it with the middle at the other gap.'):t('間隔'+s.rejected+'では '+start+' の次は '+more+ellipsis+'。英語が続くまで、別の棒も試してみよう。','Gap '+s.rejected+' gives '+start+' followed by '+more+ellipsis+' Try another bar and look for English that keeps going.');
        keep($('#postFeedback'));
      }else $('#postFeedback').textContent='';
      $('#goTrack').hidden=!tried;
      $('#postPairs').hidden=!tried;
      if(tried){
        const {total,groups}=Ink.count(sheet,s.gap);
        const group=groups[0],pair=group?sheet[group[0]]+sheet[group[0]+s.gap]:'';
        const example=group?'<p><b>'+pair+'</b>'+t('　',' · ')+group.map(i=>(i+1)+' → '+(i+s.gap+1)).join(' / ')+'</p>'+
          '<p>'+t(pair+'は'+group.length+'組。初回を除いて'+(group.length-1)+'回、ほかの組も合わせて'+total+'回です。',
            pair+' appears '+(group.length===2?'twice':group.length+' times')+'. Leave out the first, and that leaves '+(group.length-1)+(group.length-1===1?' repeat':' repeats')+'. All pairs together give '+total+(total===1?' repeat.':' repeats.'))+'</p>':
          '<p>'+t('同じ組は現れません。','No pair occurs twice.')+'</p>';
        // Counting is the same on every letter. Only the way a reading goes on past the edge differs.
        $('#postPairs div').innerHTML='<strong>'+trialLabel(s.gap)+'</strong>'+example+
          '<p>'+t('棒の高さは、どの手紙でも同じ数え方です。左上から横に数えて'+s.gap+'マス先の文字と組にし、紙からはみ出す組は数えません。この手紙を読むときは、最後の文字の次は1番に戻ります。',
          'The bars are counted the same way on every sheet: each letter pairs with the one '+s.gap+(s.gap===1?' cell':' cells')+' ahead, counting across from the top left, and pairs that would fall off the paper are not counted. When reading this sheet, go back to cell 1 after the last letter.')+'</p>';
        $('#postPairs div').querySelectorAll('p').forEach(keep);
      }
      host.querySelectorAll('[data-try]').forEach(b=>b.onclick=()=>test(+b.dataset.try));
      track();
    }
    function choose(g){
      if(!Number.isInteger(g)||g<1||g>30)return;
      s.gap=g;s.rejected=0;
      s.gaps=[...s.gaps.filter(x=>x!==g),g].slice(-2);
      update();play('tick');
      const sep=t('　','. ');
      announce(trialLabel(g)+sep+read(g)+sep+read(g,true)+sep+$('#postTask').textContent);
      if(innerWidth<770&&$('#postChoices').getBoundingClientRect().bottom>innerHeight)
        $('.postMemo').scrollIntoView({block:'start'});
    }
    host.querySelectorAll('[data-step],[data-high]').forEach(b=>b.onclick=()=>choose(+(b.dataset.step||b.dataset.high)));
    // − and + step from the gap on the dial, which the arrow keys may have moved ahead of the last choice (rB-R2), as on
    // the desk.
    $('#postLess').onclick=()=>choose(+dial.value-1);
    $('#postMore').onclick=()=>choose(+dial.value+1);
    // Arrow keys only move the label, as a drag does. The gap is chosen with Enter, on leaving the dial, after a short
    // rest on one gap, or when a drag ends (change), so the gaps passed on the way are not chosen.
    const dial=$('#postDial');
    // pointed: a drag on the dial, which a change ends at once. A change with neither keys nor a pointer before it
    // comes from assistive technology (a screen reader's swipe, assisted): it waits for the same rest as the arrow
    // keys, and each such change starts the rest again (V4-6), so the gaps passed on the way are not chosen.
    let keyed=false,rest=0,pointed=false,assisted=false;
    const settle=()=>{clearTimeout(rest);rest=0;if(!keyed||!dial.isConnected)return;keyed=assisted=false;choose(+dial.value)};
    dial.oninput=()=>dialLabel(+dial.value);
    dial.onpointerdown=()=>{pointed=true};
    dial.onchange=e=>{
      if(keyed&&!assisted)return;
      if(pointed){pointed=false;choose(+e.target.value);return}
      dialLabel(+dial.value);
      keyed=assisted=true;clearTimeout(rest);rest=setTimeout(settle,600);
    };
    dial.onkeydown=e=>{
      pointed=assisted=false;
      if(/^(Arrow|Home|End|Page)/.test(e.key)){keyed=true;clearTimeout(rest);rest=0}
      else if(e.key==='Enter'){keyed=true;settle()}
    };
    dial.onkeyup=e=>{if(keyed&&/^(Arrow|Home|End|Page)/.test(e.key)){clearTimeout(rest);rest=setTimeout(settle,600)}};
    dial.onblur=()=>{pointed=false;settle()};
    // A press elsewhere right after the arrow keys belongs to what was pressed: a card's "Read on", a bar or a button
    // keeps its own action. Leaving the dial first would choose the gap only passed on it and redraw the cards under
    // the pointer, so the press would be lost (M10). The dial goes back to the gap chosen last, except for − and +,
    // which step from the gap shown on it.
    host.onpointerdown=e=>{
      if(!keyed||e.target===dial)return;
      // A disabled button can still send pointerdown but never a click. Keep the pending endpoint.
      if(e.target.closest('#postLess:disabled,#postMore:disabled')){settle();return}
      keyed=assisted=false;clearTimeout(rest);rest=0;
      if(e.target.closest('#postLess,#postMore'))return;
      dial.value=s.gap;dialLabel(s.gap,s.gaps.length);
    };
    $('#askPost').onclick=()=>{give(s.hint||1);$('#postHint').scrollIntoView({block:'center'})};
    $('#goTrack').onclick=()=>{$('.postSwitch button').focus({preventScroll:true});$('.postSheet').scrollIntoView({block:'start'})};
    $('#postHelp').onclick=()=>give(s.hint?0:1);
    hint();update();
  }
  return {fresh,copy,invite,render,hintLabel};
})();

// Practices 2 and 3 (stages 1 and 2), read where they stand: the sender kept the order of the letters and turned each
// letter into a symbol, one symbol per letter in Practice 2 and several per letter in Practice 3. The desk counts the
// symbols, writes a letter under every copy of its symbol and fills in the rest (the spec: tedious work is the desk's).
// The player guesses, slides a word slip along row 1 and places it (the slider, ← →, or a symbol of row 1; Enter on the
// slider does not place it, as on Z408's KILL slip), and in Practice 3 tries E in TH?.
// table.js keeps the history, the record and the paper (ctx.board). render() draws the notebook (#lesson) anew each
// time and writes the letters found under the paper's symbols again (board.letters, board.mark): table.js draws a new
// paper for a new language and on Back and Forward. Within a step only what changes is set, so a dragged slider stays
// in hand and a status line is not read out twice. No letter is in the DOM before it is found.
window.KeyDesk=(()=>{
  const cribs={1:'THE',2:'LIGHTHOUSE'};
  const cache={};
  const esc=s=>String(s).replace(/[&<>"]/g,m=>'&#'+m.charCodeAt(0)+';');
  const numberWords=['zero','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve'];
  const ordinals=['first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth'];
  const andList=list=>list.length<2?String(list[0]):list.slice(0,-1).join(', ')+' and '+list.at(-1);
  // The same tag as the guesses of Practice 1 (table.js guessCall): the first step of the record's path. Its answer
  // carries it too, for the eyes only (answer): heard on the answer, it would sound like a new question (V1-8).
  const tag=(t,answer=false)=>'<span class="guessCall"'+(answer?' aria-hidden="true"':'')+'>'+t('予想しよう','Make a guess')+'</span>';
  // The letters a slip placed at `at` writes, on top of E's symbol in Practice 2 (written in the first step).
  function slipMap(f,at){
    const map=f.sub?{[f.E]:'E'}:{};
    [...f.word].forEach((letter,j)=>{const s=f.row[at-1+j];if(!map[s])map[s]=letter});
    return map;
  }
  // Where the letters known spell a word: start indexes, across the rows as the message runs.
  function spelled(f,map,w){
    const found=[];
    for(let i=0;i+w.length<=f.cells.length;i++)if([...w].every((letter,j)=>map[f.cells[i+j]]===letter))found.push(i);
    return found;
  }
  // Why the slip cannot go at `at`, or null. Practice 2 already shows E under its one symbol, and one symbol stands for
  // one letter, so the slip's E must sit on E's symbol and E's symbol cannot sit under T or H. Where both hold (7, 9,
  // 10) the first is told and only its symbol is marked. Practice 3: the first symbol under the slip that would need a
  // second letter, with its two places in row 1 (story.js clash, as on Z408).
  function check(f,at){
    const win=f.row.slice(at-1,at-1+f.len),word=f.word;
    if(f.sub){
      const third=[...word].findIndex((letter,j)=>letter==='E'&&win[j]!==f.E);
      if(third>=0)return {why:'third',slip:[third],cells:[at-1+third]};
      const under=win.map((s,j)=>s===f.E&&word[j]!=='E'?j:-1).filter(j=>j>=0);
      if(under.length)return {why:'under',slip:under,cells:under.map(j=>at-1+j)};
      for(let j=0;j<f.len;j++)for(let k=j+1;k<f.len;k++)
        if((win[j]===win[k])!==(word[j]===word[k]))return {why:'twice',slip:[j,k],cells:[at-1+j,at-1+k]};
      return null;
    }
    const seen={};
    for(let j=0;j<f.len;j++){
      const s=win[j],letter=word[j];
      if(seen[s]&&seen[s].letter!==letter)return {why:'pair',slip:[seen[s].j,j],cells:[at-1+seen[s].j,at-1+j],before:seen[s].letter,letter};
      if(!seen[s])seen[s]={letter,j};
    }
    return null;
  }
  // What a paper holds, from its sheet, key and text (codex_checks/check.py ramp() asserts the same numbers).
  function facts(n){
    if(cache[n])return cache[n];
    const P=PAPERS[n],cells=[...P.sheet],word=cribs[n],count=new Map();
    cells.forEach(s=>count.set(s,(count.get(s)||0)+1));
    const f={n,cells,key:P.key,cols:P.cols,rows:P.rows,text:P.text,word,len:word.length,max:P.cols-word.length+1,
      row:cells.slice(0,P.cols),sub:P.kind==='sub',count,steps:P.kind==='sub'?2:3};
    // Most common first. A tie keeps the order in which the symbols first appear.
    f.ranked=[...count.keys()].sort((a,b)=>count.get(b)-count.get(a)||cells.indexOf(a)-cells.indexOf(b));
    f.E=f.sub?Object.keys(P.key).find(s=>P.key[s]==='E'):'';
    f.free=Array.from({length:f.max},(_,i)=>i+1).filter(at=>!check(f,at));
    // The right place reads the word elsewhere too. Practice 2 has a second free place (the decoy, over ARE), where THE
    // reads only where it was placed. Practice 3 has one free place.
    f.right=f.free.find(at=>!f.sub||spelled(f,slipMap(f,at),word).some(i=>i!==at-1));
    f.decoy=f.free.find(at=>at!==f.right)||0;
    // Practice 3's TH?: row 1's third symbol, a different shape from the slip's E.
    f.th=f.sub?'':f.row[2];
    f.slipE=f.sub?'':f.row[f.right-1+word.lastIndexOf('E')];
    // The words the desk places after the player's moves, in the order of the letter. Each adds the symbols it has
    // that have no letter yet.
    const known=new Set(Object.keys(slipMap(f,f.right)));
    if(f.th)known.add(f.th);
    f.fill=[];
    let at=0;
    for(const w of P.text.toUpperCase().match(/[A-Z]+/g)){
      const syms=[...new Set(cells.slice(at,at+w.length))].filter(s=>!known.has(s));
      syms.forEach(s=>known.add(s));
      if(syms.length)f.fill.push({word:w,syms});
      at+=w.length;
    }
    f.fillOf=new Map(f.fill.flatMap((x,k)=>x.syms.map(s=>[s,k])));
    return cache[n]=f;
  }
  // scene: 'count' (the first step), 'slip' (the word slip), 'th' (Practice 3: TH?), 'fill' (the desk fills in the
  // rest), 'done'. guess: the first step's guess (E, T, A in Practice 2; yes, no in Practice 3). at: where the slip
  // sits; placed: where it was placed (0 = not yet). tries: the places tried. skipped6: Practice 2's THE placed right
  // without trying the decoy first. thGuess, thTried: Practice 3's guess on TH? and whether E was tried. hint: the hint
  // step open in this scene (0 = closed). Nothing here is saved: a reload starts at the first step or the read letter.
  function fresh(stage,solved=false){
    const f=facts(stage);
    return {stage,scene:solved?'done':'count',guess:'',at:1,placed:solved?f.right:0,tries:[],skipped6:false,thGuess:'',thTried:!!solved&&!f.sub,hint:0};
  }
  const copy=s=>s&&{...s,tries:[...s.tries]};
  // What the paper shows: the letters found (symbol → letter), and the symbols with a pencil letter (THE placed on
  // Practice 2's decoy, until the slip moves).
  function shown(s){
    const f=facts(s.stage),map={},pencil=new Set();
    if(s.scene==='fill'||s.scene==='done')return {map:{...f.key},pencil};
    if(f.sub&&s.guess)map[f.E]='E';
    if(s.placed){
      const sure=s.placed===f.right;
      for(const [sym,letter] of Object.entries(slipMap(f,s.placed)))if(!map[sym]){map[sym]=letter;if(!sure)pencil.add(sym)}
    }
    if(s.thTried)map[f.th]='E';
    return {map,pencil};
  }
  // The words that read once the slip is in its right place: every THE in Practice 2; in Practice 3 the THE and the
  // LIGHT outside the slip. [start, length] each.
  function runs(f,map){
    const from=f.right-1,to=from+f.len;
    const outside=w=>spelled(f,map,w).filter(i=>i+w.length<=from||i>=to).map(i=>[i,w.length]);
    return f.sub?spelled(f,map,'THE').map(i=>[i,3]):[...outside('THE'),...outside('LIGHT')];
  }
  // The paper's marks, by cell: under the slip, a clash, pencil letters, words that read, the ? of TH?, and the row-1
  // symbols that move the slip.
  function marks(s){
    const f=facts(s.stage),{map,pencil}=shown(s),m={under:[],clash:[],pencil:[],hit:[],ask:[],pick:[]};
    f.cells.forEach((sym,i)=>{if(pencil.has(sym))m.pencil.push(i)});
    if(s.scene==='slip'){
      const settled=s.placed===f.right,at=s.placed||s.at;
      for(let j=0;j<f.len;j++)m.under.push(at-1+j);
      if(!s.placed)m.clash=check(f,s.at)?.cells||[];
      if(settled)m.hit=runs(f,map).flatMap(([i,n])=>Array.from({length:n},(_,k)=>i+k));
      else m.pick=f.row.map((_,i)=>i);
    }
    if(s.scene==='th'){
      if(s.thTried)m.hit=Array.from({length:f.right-1+f.len},(_,i)=>i);
      else m.ask=[2];
    }
    return m;
  }
  // Write the letters found under the paper's symbols and mark its cells. Returns the cells given a new letter.
  function paint(s,ctx){
    const b=ctx.board;
    if(!b?.letters)return [];
    const {map}=shown(s),m=marks(s),fresh=b.letters(map);
    for(const [cls,cells] of Object.entries(m))b.mark(cls,cells);
    // TH? keeps its ? in row 1 until E is tried there.
    for(const i of m.ask)b.cell(i).querySelector('.found').textContent='?';
    return fresh;
  }
  // Keep the animation class and delay only for the current stroke. Restoring motion must not hide old text.
  function dry(line){
    line.classList.remove('inked');
    line.style.removeProperty('animation-delay');
    line.removeEventListener('animationend',inkEnd);
    line.removeEventListener('animationcancel',inkEnd);
  }
  function dryInk(){document.querySelectorAll('#gridBox .found.inked,.keyWords li.inked').forEach(dry)}
  function inkEnd(e){if(e.animationName==='keyInk'||e.animationName==='keyWord')dry(e.currentTarget)}
  function stroke(line,delay){
    line.addEventListener('animationend',inkEnd);
    line.addEventListener('animationcancel',inkEnd);
    line.style.animationDelay=delay+'ms';
    line.classList.add('inked');
  }
  // New letters ink in one after another. Reduced motion shows them at once (the CSS animation is off then).
  function inkIn(ctx,cells,delay=(i,k)=>Math.min(k*22,520)){
    cells.forEach((i,k)=>{
      const line=ctx.board.cell(i)?.querySelector('.found');
      if(!line)return;
      dry(line);
      if(ctx.calm())return;
      line.getBoundingClientRect();
      stroke(line,delay(i,k));
    });
  }
  // The hints of each step, in the notebook beside the step's heading (as Z408's): as many steps as the list is long.
  function hints(s,t){
    const f=facts(s.stage);
    if(f.sub&&s.scene==='count')return [t('英語の文で、いちばん多く使われる英字はどれかな？','Which letter is used most in English sentences?'),
      t('THE（その）にも、HERE（ここ）にも入っている英字だよ。','It’s in both THE and HERE.'),t('Eを選ぼう。','Choose E.')];
    if(f.sub&&s.scene==='slip')return [t('THEの3文字目はEです。札の3文字目が、Eの記号に重なる位置を探そう。','The third letter of THE is E. Look for a spot where the slip’s third letter sits on the symbol for E.'),
      t('ぶつからない位置は、1行目に'+f.free.length+'か所あります。両方に当てはめて、ほかの場所でもTHEと読めるか比べよう。','Row 1 has '+numberWords[f.free.length]+' spots where nothing clashes. Try both, and see which one makes THE show up elsewhere.'),
      t('1行目の'+f.right+'番目の記号から当てはめよう。','Place THE starting at symbol '+f.right+' of row 1.')];
    if(s.scene==='count')return [t('予想なので、どちらを選んでも先へ進めます。答えは、このあと語を当てはめるとわかります。','It’s a guess, so either choice lets you go on. You’ll find out after you place a word.')];
    if(s.scene==='slip'){
      // The most common symbol's places in row 1 (2, 7 and 9): a clue to reason from, not "try each in turn" (H22).
      const top=f.ranked[0],at=f.row.map((x,i)=>x===top?i+1:0).filter(Boolean);
      return [t('札の下に同じ記号が2つあるときは、札の英字も同じでないと、ぶつかるよ。','If one symbol sits under two places on the slip, those two letters must match.'),
        t('1行目の'+at.join('・')+'番目は、同じ記号だよ。LIGHTHOUSEの2つのHが、そのうちの2つに重なる位置を探そう。','Symbols '+andList(at)+' in row 1 are the same. Find the spot where the two H’s of LIGHTHOUSE sit on two of them.'),
        t('1行目の'+f.right+'番目の記号から当てはめよう。','Place LIGHTHOUSE starting at symbol '+f.right+' of row 1.')];
    }
    if(s.scene==='th')return [t('予想なので、どちらを選んでもかまいません。選んだら、Eを入れて確かめよう。','It’s a guess, so either choice is fine. Then try E and check.')];
    return [];
  }
  // The name of a step, for the history buttons (table.js names the chapter before it and the sender's note).
  function stepName(s,t){
    if(!s)return '';
    const f=facts(s.stage);
    return ({count:t('記号を数える','Counting symbols'),slip:t(f.word+'の札','The '+f.word+' slip'),th:t('TH?の予想','Guessing TH?'),
      fill:t('残りを机が埋める','The desk fills in the rest'),done:t('読めた手紙','Solved letter')})[s.scene]||'';
  }
  // The letter on a cell of the paper, as the magnifier says it: null while it has none.
  function letterAt(s,i){
    if(!s)return null;
    const {map,pencil}=shown(s),sym=facts(s.stage).cells[i];
    return map[sym]?{letter:map[sym],pencil:pencil.has(sym)}:null;
  }
  // The key window: before the letter is read, only the symbols whose letters have been found (a pencil letter is not
  // one). Read aloud (R4-1): Practice 2's symbols by the names of their shapes (they have no transcription), Practice
  // 3's by the characters used to copy them out, with one sentence that says so.
  function keyList(s,t){
    if(!s)return '';
    const f=facts(s.stage),solved=s.scene==='fill'||s.scene==='done',{map,pencil}=shown(s);
    // By letter, A to Z (Object.keys would put the digit IDs of Practice 3 first).
    const list=Object.keys(f.key).filter(sym=>solved||(map[sym]&&!pencil.has(sym))).sort((a,b)=>f.key[a].localeCompare(f.key[b]));
    const lead=solved?t('この手紙の対応表です。','This letter’s key.'):list.length?
      t('英字がわかった記号だけを並べています。','Only the symbols whose letters you have found are listed.'):
      t('まだ、英字がわかった記号はありません。','No symbol has a letter yet.');
    const how=f.sub?t('記号は、形の名前で読みます。','Symbols are read by the names of their shapes.'):
      t('記号は、書き写しに使う英字や数字で読みます（画面の形と違うこともあります）。','Symbols are read by the letters and numbers used to copy them out (these may differ from the shapes on screen).');
    const say=sym=>f.sub?t(...Ink.name(sym)):sym;
    return '<p>'+lead+'</p>'+(list.length?'<p class="sr">'+how+'</p><div class="keys">'+list.map(sym=>
      '<span>'+Ink.icon(sym)+'<span class="sr">'+esc(say(sym))+'</span> → '+f.key[sym]+'</span>').join('')+'</div>':'');
  }
  // The record's card (the path of the night, table.js pathCards): the clue and what it showed. No word of violence.
  function card(stage,t){
    const f=facts(stage),kinds=Object.keys(f.key).length;
    return f.sub?{clue:t('いちばん多い記号と、THEの札','The most common symbol and the THE slip'),
      found:t('いちばん多い記号はEだった。THEは、ほかの場所でも読める位置が正しかった（換字）','The most common symbol stood for E. The right place for THE was the one where THE read elsewhere too (substitution).')}:
      {clue:t('文に出てきそうな語（LIGHTHOUSE）','A word likely to appear (LIGHTHOUSE)'),
      found:t('いちばん多い記号は、EではなくHだった。形の違う記号が、同じEを表していた（同音換字）。記号は'+kinds+'種類で、英字の26種類より多かった',
        'The most common symbol stood for H, not E. Different symbols stood for the same E (homophonic substitution). There were '+kinds+' kinds of symbols, more than the 26 letters of English.')};
  }
  // The row of the paper's first symbols, larger, under the slip. The slider and the status line say what it shows.
  function strip(f,s){
    return '<div class="keyStrip" aria-hidden="true" style="--cols:'+f.cols+';--len:'+f.len+';--at:'+(s.placed||s.at)+'">'+
      '<div class="keySlipRow"><span class="keySlip">'+[...f.word].map(c=>'<i>'+c+'</i>').join('')+'</span></div>'+
      '<div class="keyRow">'+f.row.map((sym,i)=>'<span class="kc" data-i="'+i+'">'+Ink.icon(sym)+'<b></b></span>').join('')+'</div></div>';
  }
  function syncStrip(host,f,s){
    const box=host.querySelector('.keyStrip');
    if(!box)return;
    const {map,pencil}=shown(s),settled=s.placed===f.right,c=s.placed?null:check(f,s.at),at=s.placed||s.at;
    box.style.setProperty('--at',at);
    const slip=box.querySelector('.keySlip');
    slip.classList.toggle('set',!!s.placed);
    [...slip.children].forEach((el,j)=>el.classList.toggle('clash',!!c&&c.slip.includes(j)));
    box.querySelectorAll('.kc').forEach((el,i)=>{
      const sym=f.row[i],letter=map[sym]||'',b=el.lastElementChild;
      if(b.textContent!==letter)b.textContent=letter;
      el.classList.toggle('pencil',pencil.has(sym));
      el.classList.toggle('under',i>=at-1&&i<at-1+f.len);
      el.classList.toggle('clash',!!c&&c.cells.includes(i));
      el.classList.toggle('pick',!settled);
    });
  }
  // The bars of the first step: every symbol in Practice 2, the 20 most common in Practice 3 (its 50 kinds, more than
  // the 26 letters, would tell the answer of the third step). Spoken as the most common, the second, the next equal
  // run and the rest.
  function countFigure(f,s,t){
    const c=f.ranked.map(x=>f.count.get(x)),bars=f.sub?f.ranked:f.ranked.slice(0,20);
    let k=2;
    while(k<c.length&&c[k]===c[2])k++;
    const third=k-2>1?[ '3番目から'+k+'番目は'+c[2]+'回',' the third to '+ordinals[k-1]+' '+c[2]+' times each']:['3番目は'+c[2]+'回',' the third '+c[2]+' times'];
    const said=t('記号ごとの回数。いちばん多い記号は'+c[0]+'回、2番目は'+c[1]+'回、'+third[0]+'。ほかは'+c[k]+'回以下です。',
      'How often each symbol appears: the most common '+c[0]+' times, the second '+c[1]+' times,'+third[1]+', and the rest '+c[k]+' times or fewer.');
    return '<figure class="keyCount"><div class="keyBars" role="img" aria-label="'+esc(said)+'" style="--max:'+c[0]+'">'+
      bars.map((x,i)=>'<span class="kb'+(i===0?' top':'')+'" style="--n:'+f.count.get(x)+'"><small>'+f.count.get(x)+'</small><i></i>'+Ink.icon(x)+
        '<b>'+(i===0&&f.sub&&s.guess?'E':'')+'</b></span>').join('')+(bars.length<f.ranked.length?'<span class="kbMore">…</span>':'')+'</div>'+
      '<figcaption>'+(f.sub?t('机が、記号ごとの回数を数えました。','The desk counted each symbol.'):
        t('机が、記号ごとの回数を数えました。多い順に並べています。','The desk counted each symbol, most common first.'))+'</figcaption></figure>';
  }
  // E's symbols beside the most common one, on one scale (story.js eSplit, as at the Z408 entrance).
  function eSplit(f,t){
    const es=Object.keys(f.key).filter(x=>f.key[x]==='E').sort((a,b)=>f.count.get(b)-f.count.get(a)||f.cells.indexOf(a)-f.cells.indexOf(b));
    const top=f.ranked[0],times=es.map(x=>f.count.get(x)),total=times.reduce((a,b)=>a+b,0);
    const bar=x=>'<span class="eCol" style="--n:'+f.count.get(x)+'"><small>'+f.count.get(x)+'</small><i></i>'+Ink.icon(x)+'</span>';
    const said=t('Eを表す'+es.length+'種類の記号の回数：'+times.join('回、')+'回。'+f.key[top]+'を表す記号の回数：'+f.count.get(top)+'回。',
      'How often each of the '+numberWords[es.length]+' symbols for E appears: '+andList(times)+' times. The symbol for '+f.key[top]+': '+f.count.get(top)+' times.');
    return '<figure class="eSplit keySplit"><div class="eBars" role="img" aria-label="'+esc(said)+'">'+
      '<span class="eGroup"><b>E</b><span class="eCols">'+es.map(bar).join('')+'</span></span>'+
      '<span class="eGroup mGroup"><b>'+f.key[top]+'</b><span class="eCols">'+bar(top)+'</span></span></div>'+
      '<figcaption>'+t('Eの'+total+'か所は、'+es.length+'種類の記号に分かれていました。','The '+total+' E’s were split among '+numberWords[es.length]+' symbols.')+'</figcaption></figure>';
  }
  // The words that read after the slip is placed (Practice 3), as on Z408's proof strips.
  function proofStrips(f,map,t){
    return '<div class="keyProof">'+runs(f,map).map(([i,n])=>{
      const r1=Math.floor(i/f.cols)+1,r2=Math.floor((i+n-1)/f.cols)+1,signs=f.cells.slice(i,i+n),letters=signs.map(x=>map[x]);
      const label=r1===r2?t(r1+'行目の'+n+'つの記号：'+letters.join('、'),'Row '+r1+': '+letters.join(', ')):
        t(r1+'行目から'+r2+'行目の'+n+'つの記号：'+letters.join('、'),'Rows '+r1+' and '+r2+': '+letters.join(', '));
      return '<div class="signStrip" role="img" aria-label="'+esc(label)+'"><span class="stripTag">'+(r1===r2?t(r1+'行目','Row '+r1):t(r1+'〜'+r2+'行目','Rows '+r1+'–'+r2))+'</span>'+
        '<span class="stripSigns">'+signs.map(x=>'<span class="zc">'+Ink.icon(x)+'<b>'+map[x]+'</b></span>').join('')+'</span></div>';
    }).join('')+'</div>';
  }
  let live=null,pending={},fillTimer=0,fillDialog=null;
  const room=()=>innerHeight>=420?52:8;
  // Bring an element, or the stretch from one to another, into view below the bookmark bar.
  function reveal(top,bottom=top){
    const a=top.getBoundingClientRect().top,b=bottom.getBoundingClientRect().bottom;
    if(a<room())scrollBy(0,a-room());
    else if(b>innerHeight-8)scrollBy(0,Math.min(b-innerHeight+12,a-room()));
  }
  function render(host,s,ctx){
    const go=pending;pending={};
    // Redrawing the same fill (language or guide) keeps its original deadline and single notice.
    if(go.fill||live?.s!==s||s.scene!=='fill')stop();
    const {t}=ctx,guide=!!ctx.guide,f=facts(s.stage),lessons=ctx.lessons||[],after2=lessons[1]===true,after4=lessons[3]===true;
    const $=sel=>host.querySelector(sel),arrow=ctx.arrow||'';
    const keep=el=>{if(el&&ctx.keepUnits)ctx.keepUnits(el)};
    // A line as HTML, with its numbers kept with their units (Japanese).
    const unitsHTML=text=>{const p=document.createElement('p');p.textContent=text;keep(p);return p.innerHTML};
    // A live line set only when it changes, with its units in one step, so it is read out once. Its first text is
    // written with the page, so opening a step does not read it out.
    const setLive=(el,text)=>{if(el&&el.textContent!==text)el.innerHTML=unitsHTML(text)};
    // What the slip's status line says where the slip is now.
    function slipSaid(){
      const c=s.placed?null:check(f,s.at);
      if(c?.why==='third')return t('3文字目の記号は、Eの記号ではありません。この手紙では、Eはいつも同じ記号です。','The third symbol isn’t the one for E. In this letter, E always has the same symbol.');
      if(c?.why==='under')return t('Eの記号が、札のTかHの下に来ています。1つの記号は、1つの英字しか表しません。','The symbol for E is under the T or the H. One symbol stands for only one letter.');
      if(c?.why==='twice')return t('同じ記号に、2つの英字が入ってしまいます。1つの記号は、1つの英字しか表しません。','One symbol would have to stand for two letters. One symbol stands for only one letter.');
      if(c){
        const [a,b]=c.cells.map(i=>i+1);
        return t('1行目の'+a+'番目と'+b+'番目の同じ記号に、'+c.before+'と'+c.letter+'の2つが入ってしまいます。1つの記号は、いつも同じ英字です。',
          'Symbols '+a+' and '+b+' of row 1 are the same, so that symbol would get both '+c.before+' and '+c.letter+'. A symbol always stands for the same letter.');
      }
      if(s.placed)return t('THEと読めるのは、当てはめた所だけでした。正しい位置なら、ほかの場所でもTHEと読めるはずです。ほかの位置も試してみましょう。',
        'THE appears only where you placed it. At the right position, THE would show up somewhere else too. Try another position.');
      return t('ぶつかる記号はありません。ここに当てはめて、確かめてみましょう。','Nothing clashes here. Place '+f.word+' to check it.');
    }
    const speech=text=>'<div class="memoGuide keyGuide'+(guide?' withGuide':'')+'"><div class="speech">'+(guide?'<b>'+t('ミジンコ','Daphnia')+'</b>':'')+text+'</div></div>';
    const goButton=(label,hidden=false)=>'<button type="button" class="primary keyGo" id="keyGo"'+(hidden?' hidden':'')+'>'+label+arrow+'</button>';
    const move=['count','slip','th'].includes(s.scene)?s.scene:'';
    const step={count:1,slip:2,th:3}[s.scene]||0;
    const settled=s.scene==='slip'&&s.placed===f.right;
    const title={count:t('いちばん多い記号は？','Which symbol is most common?'),slip:t(f.word+'の札を当てはめよう','Place the '+f.word+' slip'),
      th:t('TH?の?は？','What is the ? in TH?'),fill:t('残りを机が埋める','The desk fills in the rest'),done:t('手紙が読めました','You read the letter')}[s.scene];
    let html=(step?'<div class="fine">'+t('手順　','LESSON ')+step+' / '+f.steps+'</div>':'')+
      '<div class="keyTitle"><h2 id="teachTitle" tabindex="-1">'+title+'</h2>'+(move?'<button type="button" id="keyHelp" aria-controls="keyHint" aria-expanded="false">'+
      (guide?'<img alt="" src="art/guide.svg">':'')+t('ヒント','Hint')+'</button>':'')+'</div>'+(move?'<div id="keyHint" class="cribHint" hidden></div>':'');
    const max=f.count.get(f.ranked[0]);
    // The first step's reply: Practice 2 writes E under the most common symbol whatever was chosen (the answer comes
    // when THE reads in five places), Practice 3 waits for a word.
    const reply=()=>f.sub?t('英語でいちばん多く使われる英字は、Eです。この記号の'+max+'か所にEを書いて、確かめていきます。','E is the most common letter in English. Let’s write E on all '+max+' copies of this symbol and check.'):
      t('答えは、語を当てはめるとわかります。','You’ll find out when you place a word.');
    if(s.scene==='count'){
      const ask=f.sub?t('いちばん多い記号（'+max+'回）は、どの英字だと思う？','Which letter do you think the most common symbol ('+max+' times) stands for?'):
        after4?t('練習4の電信では、1つの英字に形の違う記号をいくつも使っていました。いちばん多い記号（'+max+'回）は、Eだと思う？','In the telegram in Practice 4, one letter had several different symbols. Do you think the most common symbol here ('+max+' times) stands for E?'):
        after2?t('練習2では、いちばん多い記号がEでした。この手紙でも、いちばん多い記号（'+max+'回）はEだと思う？','In Practice 2, the most common symbol stood for E. Do you think the most common symbol here ('+max+' times) stands for E too?'):
        t('英語でいちばん多く使われる英字はEです。いちばん多い記号（'+max+'回）は、Eだと思う？','E is the most common letter in English. Do you think the most common symbol ('+max+' times) stands for E?');
      const options=f.sub?['E','T','A'].map(v=>[v,v]):[['yes',t('Eだと思う','I think it’s E')],['no',t('Eではないと思う','I don’t think so')]];
      html+=countFigure(f,s,t)+'<div class="guess" role="group" aria-labelledby="keyAsk" data-return><p id="keyAsk">'+tag(t)+(f.sub?'':t('（任意）',' (optional) '))+ask+'</p>'+
        '<div class="turnOptions keyPicks">'+options.map(([v,label])=>'<button type="button" data-guess="'+v+'"'+(f.sub?' lang="en"':'')+' aria-pressed="'+(s.guess===v)+'">'+label+'</button>').join('')+'</div>'+
        '<p id="keyReply" role="status">'+(s.guess?unitsHTML(reply()):'')+'</p></div>'+
        // Practice 2 goes on from E written under its symbol: the way on appears with the first choice.
        goButton(f.sub?t('次へ　THEの札','Next: the THE slip'):t('次へ　LIGHTHOUSEの札','Next: the LIGHTHOUSE slip'),f.sub&&!s.guess);
    }else if(s.scene==='slip'){
      html+='<p class="keyBody">'+(f.sub?t('英語でいちばんよく使われる語は、THE（その）です。札を動かして、ぶつからない位置に当てはめよう。','THE is the most common word in English. Slide the slip and place it where nothing clashes.'):
        t('灯台からの手紙なら、書き出しの1行目にLIGHTHOUSE（灯台）が出てきそうです。札を動かして、ぶつからない位置に当てはめよう。','A letter from a lighthouse probably has LIGHTHOUSE in its first row. Slide the slip and place it where nothing clashes.'))+'</p>'+
        speech(f.sub?t('当てはめたら、ほかの場所でもTHEと読めるか確かめよう。','After you place it, check whether THE shows up anywhere else.'):t('1つの記号には、いつも同じ英字が入るよ。','A symbol always stands for the same letter.'))+
        '<div class="keyWork"'+(settled?'':' data-return')+'>'+strip(f,s)+(settled?'':
        '<p class="killWhere keyWhere" aria-hidden="true"></p>'+
        '<div class="dial keyDial"><button type="button" id="keyLess" aria-label="'+t('札を左へ1つ動かす','Move the slip left')+'">←</button>'+
        '<input type="range" id="keyDial" min="1" max="'+f.max+'" step="1" value="'+s.at+'" aria-label="'+t(f.word+'の札の位置','Position of the '+f.word+' slip')+'">'+
        '<button type="button" id="keyMore" aria-label="'+t('札を右へ1つ動かす','Move the slip right')+'">→</button></div>'+
        '<p class="keyShort">'+t('紙面の1行目の記号を押しても、札が動きます。','You can also select a symbol in row 1 of the paper to move the slip.')+'</p>'+
        '<button type="button" class="primary keyPlace" id="keyPlace" aria-describedby="keyStatus">'+t('ここに'+f.word+'を当てはめる','Place '+f.word+' here')+'</button>'+
        // Three lines' height whatever it says, so nothing below it moves while the slip does (H3, WebKit).
        '<p id="keyStatus" class="keyStatus" role="status" aria-atomic="true">'+unitsHTML(slipSaid())+'</p>')+'</div>';
      if(settled){
        const {map}=shown(s),top=f.ranked[0];
        let news,answer;
        if(f.sub){
          const n=spelled(f,map,'THE').length-1;
          news=t('ほかの'+n+'か所でも、英字の入った記号だけでTHEと読めました。','THE also reads in '+numberWords[n]+' other places, using only symbols that already have letters.');
          const lead=s.guess==='E'?t('予想どおり、','Just as you guessed, '):s.guess?t('予想とは違って、','Unlike your guess, '):'';
          answer=lead+t('いちばん多い記号はEでした。',(lead?'t':'T')+'he most common symbol stood for E.');
        }else{
          // The words that read outside the slip, as the paper frames them: THE, and LIGHT across two rows (V2-09). Not
          // "でも" after LIGHTHOUSE: THE is not the word placed.
          const lead=s.guess==='no'?t('予想どおり、','Just as you guessed, '):s.guess==='yes'?t('予想とは違って、','Unlike your guess, '):'';
          const at=n=>{const [i]=runs(f,map).find(([,len])=>len===n);return [Math.floor(i/f.cols)+1,Math.floor((i+n-1)/f.cols)+1]};
          const [the]=at(3),[light,lit]=at(5),rows=light===lit?t(light+'行目',' row '+light):t(light+'〜'+lit+'行目',' rows '+light+'–'+lit);
          news=t(the+'行目のTHEと、'+rows+'のLIGHTも、英字の入った記号だけで読めました。','THE in row '+the+' and LIGHT in'+rows+' also read, using only symbols that already have letters.');
          answer=lead+t('いちばん多い記号（'+max+'回）は、Eではなく'+f.key[top]+'でした。',(lead?'t':'T')+'he most common symbol ('+max+' times) stood for '+f.key[top]+', not E.');
        }
        html+='<div id="keyResult" class="keyResult" tabindex="-1" data-return><p class="keyStatus">'+news+'</p><p class="keyAnswer">'+tag(t,true)+answer+'</p>'+
          // "So where is E?": the plural would answer the next guess (several symbols for E).
          (f.sub?'':proofStrips(f,map,t)+speech(t('じゃあ、Eの記号はどこだろう。','So where is E?')))+'</div>'+
          goButton(f.sub?t('残りを机に埋めてもらう','Let the desk fill in the rest'):t('次へ　1行目のTH?','Next: TH? in row 1'));
      }
    }else if(s.scene==='th'){
      const eAt=f.right+f.word.lastIndexOf('E');
      const chip=(sym,letter,label)=>'<span class="keyChip"><span class="zc">'+Ink.icon(sym)+'<b>'+letter+'</b></span><small>'+label+'</small></span>';
      const ask=after4?t('練習4の電信にも、この記号がありました。?は、Eだと思う？','This symbol was in the telegram in Practice 4 too. Do you think the ? is E?'):t('?は、Eだと思う？','Do you think the ? is E?');
      html+='<p class="keyBody">'+t('1行目は、TH?LIGHTHOUSEと読めます。?の記号は、LIGHTHOUSEのEの記号とは形が違います。','Row 1 now reads TH?LIGHTHOUSE. The ? is a different symbol from the one for E in LIGHTHOUSE.')+'</p>'+
        '<div class="keyTwo" role="img" aria-label="'+esc(t('1行目の3番目の記号：'+(s.thTried?'E':'まだわからない')+'。1行目の'+eAt+'番目の記号：E。','Symbol 3 of row 1: '+(s.thTried?'E':'not known yet')+'. Symbol '+eAt+' of row 1: E.'))+'">'+
        chip(f.th,s.thTried?'E':'?',t('1行目の3番目','Symbol 3 of row 1'))+chip(f.slipE,'E',t('1行目の'+eAt+'番目','Symbol '+eAt+' of row 1'))+'</div>'+
        '<div class="guess" role="group" aria-labelledby="keyAsk"'+(s.thTried?'':' data-return')+'><p id="keyAsk">'+tag(t)+(f.sub?'':t('（任意）',' (optional) '))+ask+'</p>'+
        '<div class="turnOptions keyPicks">'+[['yes',t('Eだと思う','I think it’s E')],['no',t('E以外だと思う','I think it’s another letter')]].map(([v,label])=>
          '<button type="button" data-th="'+v+'" aria-pressed="'+(s.thGuess===v)+'"'+(s.thTried?' disabled':'')+'>'+label+'</button>').join('')+'</div>'+
        (s.thTried?'':'<button type="button" class="keyTry" id="keyTry" aria-label="'+t('1行目の3番目にEを入れて確かめる','Try E in symbol 3 of row 1')+'">'+t('Eを入れて確かめる','Try E')+'</button>'+
          '<p id="keyReply" role="status">'+(s.thGuess?unitsHTML(t('Eを入れて、1行目が読めるか確かめよう。','Put E in and see whether row 1 reads.')):'')+'</p>')+'</div>';
      if(s.thTried){
        const lead=s.thGuess==='yes'?t('予想どおり、','Just as you guessed, '):s.thGuess==='no'?t('予想とは違って、','Unlike your guess, '):'';
        const line=lead+t('1行目は、THE LIGHTHOUSEと読めました。',(lead?'r':'R')+'ow 1 reads THE LIGHTHOUSE. ')+
          (after4?t('練習4と同じく、形の違う記号もEを表していました。','As in Practice 4, the different symbol stood for E too.'):t('形の違う記号も、Eを表していました。','The different symbol stood for E too.'));
        html+='<div id="keyResult" class="keyResult" tabindex="-1" data-return><p class="keyAnswer">'+tag(t,true)+line+'</p>'+
          '<figure class="keyNamed"><figcaption>'+t('同音換字：1つの英字に、いくつもの記号を使う','Homophonic substitution: several symbols for one letter')+'</figcaption>'+(ctx.example?ctx.example():'')+'</figure></div>'+
          goButton(t('残りを机に埋めてもらう','Let the desk fill in the rest'));
      }
    }else if(s.scene==='fill'){
      const most=Math.max(...Object.keys(f.key).filter(x=>f.key[x]==='E').map(x=>f.count.get(x)));
      html+='<p class="keyBody">'+t('残りの記号も、同じように語を当てはめて確かめながら、机が埋めました。','The desk filled in the other symbols the same way, placing words and checking them.')+'</p>'+
        '<ol class="keyWords" aria-label="'+t('机が当てはめた語','Words the desk placed')+'">'+f.fill.map(x=>'<li lang="en">'+x.word+'</li>').join('')+'</ol>'+
        // Practice 2: placed right at once, the decoy is told here (the result of the slip already has two sentences).
        (f.sub?(s.skipped6?speech(t(f.decoy+'番目もぶつからない位置だけど、そこではTHEが1か所しか読めないんだ。','Symbol '+f.decoy+' doesn’t clash either, but THE reads only once there.')):''):
          eSplit(f,t)+speech(t('どの記号も'+most+'回までだから、数えるだけではEが見つからなかったんだね。','None of them shows up more than '+numberWords[most]+' times, so counting alone couldn’t find E.')))+
        goButton(t('手紙を最後まで読む','Read the whole letter'));
    }else{
      const next=ctx.next?ctx.next():{label:'',note:''},top=f.key[f.ranked[0]];
      html+='<p class="keyInsight">'+(f.sub?t('いちばん多い記号はE、何度も出てくる3つの記号はTHEでした。','The most common symbol stood for E, and the three symbols that kept coming back spelled THE.'):
        t('いちばん多い記号はEではなく、'+top+'でした。','The most common symbol stood for '+top+', not E.'))+'</p>'+
        '<p class="keyText" lang="en">'+esc(f.text)+'</p><p class="keySpace">'+t('語のあいだの空白は補いました。','Spaces between words were added.')+'</p>'+
        (ctx.translation?ctx.translation():'')+
        '<p class="keyNote">'+(f.sub?t('灯台守から、船の友への返事でした。文字を記号に置き換える方法を「換字」と呼びます。','It was the lighthouse keeper’s reply to a friend at sea. Replacing letters with symbols, without changing their order, is called substitution.'):
          (after2?t('前の手紙では、記号を数えるとEが見つかったので、灯台守は今度はEをいくつもの記号に分けていました。','In the last letter, counting the symbols gave E away, so this time the keeper split E among several symbols. '):
            t('灯台守は、Eをいくつもの記号に分けていました。','The keeper split E among several symbols. '))+
          t('形の違う記号でも、読めば同じ英字（同じ音）になるので「同音換字」と呼びます。','They look different but read as the same letter (the same sound), so this is called homophonic substitution.'))+'</p>'+
        (next.note?'<p class="afterNote">'+next.note+'</p>':'')+goButton(next.label)+
        '<button type="button" class="textLink" id="keyAgain">'+t('最初からもう一度','Start over')+'</button>';
    }
    host.innerHTML=html;
    // The read letter is a page of answers: the desk lays it out in one column where its notebook is narrow (H14).
    ctx.layout?.();
    // Numbers stay with their units (Japanese), in every line that is not a live one.
    host.querySelectorAll('p:not([role]),figcaption,small').forEach(keep);
    // The hint panel, by the step's heading. Opening it is kept in the record by move (ctx.noteHint).
    function syncHint(){
      const help=$('#keyHelp'),panel=$('#keyHint');
      if(!help||!panel)return;
      const list=hints(s,t);
      if(s.hint>list.length)s.hint=0;
      help.setAttribute('aria-expanded',String(!!s.hint));
      panel.hidden=!s.hint;
      if(!s.hint){panel.innerHTML='';return}
      panel.innerHTML='<div class="cribHintHead"><b>'+t('ヒント','Hint')+' '+s.hint+' / '+list.length+'</b><button type="button" id="keyMoreHint">'+
        (s.hint===list.length?t('閉じる','Close'):t('次のヒント','Next hint'))+'</button></div><p>'+list[s.hint-1]+'</p>';
      keep(panel.querySelector('p'));
      $('#keyMoreHint').onclick=()=>give((s.hint+1)%(list.length+1));
    }
    function give(level){
      s.hint=level;
      if(level&&ctx.noteHint)ctx.noteHint(move,level);
      syncHint();ctx.play('hint');
      if(level)ctx.announce($('#keyHint b').textContent+t('　',': ')+$('#keyHint p').textContent);
      $(level?'#keyMoreHint':'#keyHelp').focus({preventScroll:true});
      if(level)reveal($('#keyHint'));
    }
    if($('#keyHelp'))$('#keyHelp').onclick=()=>give(s.hint?0:1);
    // The slip moves with the slider, ← and →, and a symbol of row 1 (on the strip or on the paper, table.js tapCell).
    function moveSlip(at){
      at=Math.min(f.max,Math.max(1,Math.round(at)));
      if(!Number.isFinite(at)||at===s.at&&!s.placed)return;
      s.at=at;s.placed=0;
      syncSlip();
    }
    function syncSlip(){
      syncStrip(host,f,s);
      const fresh=paint(s,ctx);
      ctx.lens?.();
      const dial=$('#keyDial');
      if(!dial)return fresh;
      dial.value=s.at;dial.setAttribute('aria-valuetext',t('1行目の'+s.at+'番目から','From symbol '+s.at+' of row 1'));
      $('.keyWhere').innerHTML=t(f.word+'の札：1行目の<b>'+s.at+'</b>番目から',f.word+' slip: row 1, from symbol <b>'+s.at+'</b>');
      $('#keyLess').disabled=s.at===1;$('#keyMore').disabled=s.at===f.max;
      const c=s.placed?null:check(f,s.at),news=$('#keyStatus');
      $('#keyPlace').disabled=!!c;
      setLive(news,slipSaid());
      news.classList.toggle('warn',!!c);
      return fresh;
    }
    function showPaper(){
      const sheet=ctx.board?.cell(0)?.ownerSVGElement;
      if(sheet&&innerWidth<770)scrollBy(0,sheet.getBoundingClientRect().top-room());
    }
    function place(){
      if(check(f,s.at))return;
      if(s.at===f.right){
        ctx.remember();
        s.skipped6=!!f.decoy&&!s.tries.includes(f.decoy);
        s.tries=[...s.tries,s.at];s.placed=s.at;s.hint=0;
        pending={ink:true,focus:'#keyResult',paper:true};
        render(host,s,ctx);ctx.play('pair');
        return;
      }
      // The decoy: T and H in pencil, gone when the slip moves.
      s.tries=[...s.tries,s.at];s.placed=s.at;
      inkIn(ctx,syncSlip());ctx.play('tick');
      showPaper();
    }
    function toFill(){
      ctx.remember();s.scene='fill';s.hint=0;
      const painted=ctx.solve?.();
      pending={ink:'fill',focus:'heading',fill:true};
      render(host,s,ctx);
      painted?.();
    }
    function turn(scene){
      ctx.leaveMessage();
      ctx.remember();s.scene=scene;s.hint=0;
      pending={focus:'heading'};
      render(host,s,ctx);ctx.play(scene==='done'?'paper':'mark',.6);
    }
    host.querySelectorAll('[data-guess]').forEach(b=>b.onclick=()=>{
      const v=b.dataset.guess;
      if(f.sub&&!s.guess){
        // The first choice is a step to come back to.
        ctx.remember();s.guess=v;s.hint=0;
        pending={ink:true,focus:'#keyGo',say:reply(),paper:true};
        render(host,s,ctx);ctx.play('pen');
        return;
      }
      s.guess=v;
      host.querySelectorAll('[data-guess]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
      setLive($('#keyReply'),reply());ctx.play('mark',.6);
      // Practice 3: the guess made, the next step is the button below (the reply says when the answer comes).
      if(!f.sub){const next=$('#keyGo');next.focus({preventScroll:true});reveal($('#keyReply'),next)}
    });
    host.querySelectorAll('[data-th]').forEach(b=>b.onclick=()=>{
      s.thGuess=b.dataset.th;
      host.querySelectorAll('[data-th]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
      setLive($('#keyReply'),t('Eを入れて、1行目が読めるか確かめよう。','Put E in and see whether row 1 reads.'));ctx.play('mark',.6);
      const tryE=$('#keyTry');tryE.focus({preventScroll:true});reveal(tryE,$('#keyReply'));
    });
    if($('#keyTry'))$('#keyTry').onclick=()=>{
      ctx.remember();s.thTried=true;s.hint=0;
      pending={ink:true,focus:'#keyResult',paper:true};
      render(host,s,ctx);ctx.play('pair');
    };
    if(s.scene==='slip'&&!settled){
      const dial=$('#keyDial');
      dial.oninput=()=>moveSlip(+dial.value);
      dial.onchange=()=>moveSlip(+dial.value);
      $('#keyLess').onclick=()=>{moveSlip(s.at-1);if($('#keyLess').disabled)dial.focus({preventScroll:true})};
      $('#keyMore').onclick=()=>{moveSlip(s.at+1);if($('#keyMore').disabled)dial.focus({preventScroll:true})};
      $('#keyPlace').onclick=place;
      $('.keyRow').onclick=e=>{const cell=e.target.closest('.kc');if(cell)moveSlip(Math.min(+cell.dataset.i+1,f.max))};
    }
    const next=$('#keyGo');
    if(next)next.onclick=s.scene==='count'?()=>turn('slip'):s.scene==='slip'?(f.sub?toFill:()=>turn('th')):s.scene==='th'?toFill:
      ctx.forward(s.scene==='fill'?()=>turn('done'):()=>ctx.go());
    if($('#keyAgain'))$('#keyAgain').onclick=()=>ctx.again();
    live={s,move:moveSlip};
    syncHint();
    let fresh;
    if(s.scene==='slip'&&!settled)fresh=syncSlip();
    else{fresh=paint(s,ctx);syncStrip(host,f,s)}
    // The desk's words go in one by one, each with the letters it adds; the line read out comes once, at the end.
    if(go.ink==='fill'){
      if(!ctx.calm())host.querySelectorAll('.keyWords li').forEach((word,k)=>stroke(word,k*340));
      inkIn(ctx,fresh,i=>(f.fillOf.get(f.cells[i])??0)*340);
    }
    else if(go.ink)inkIn(ctx,fresh);
    if(Object.keys(go).length)ctx.lens?.();
    // The line after the desk's words, said once they are in: only while this desk is still the page (stop() below lets it
    // go when the page changes, V4-2), so it is never heard over another page.
    if(go.fill){
      const notify=()=>{
        fillTimer=0;fillDialog=null;
        if(live?.s!==s||s.scene!=='fill')return;
        const box=document.querySelector('dialog[open]');
        if(box){
          box.addEventListener('close',notify,{once:true});
          fillDialog=()=>box.removeEventListener('close',notify);
        }else ctx.announce(t('残りの記号に英字が入りました。','The rest of the symbols now have letters.'));
      };
      fillTimer=setTimeout(notify,ctx.calm()?600:f.fill.length*340+420);
    }
    if(go.focus==='heading'){
      const h=$('#teachTitle');h.focus({preventScroll:true});
      const top=h.getBoundingClientRect().top;
      if(innerWidth<770||top<room()||top>innerHeight*.55)scrollBy(0,top-room());
    }else if(go.focus){
      const el=$(go.focus);
      if(el){
        el.focus({preventScroll:true});
        // Keep the feedback and its next action together. Include the sheet if it fits.
        const first=go.focus==='#keyGo'&&$('#keyReply')||el;
        const sheet=go.paper&&innerWidth<770&&ctx.board?.cell(0)?.ownerSVGElement;
        const end=next||el;
        if(sheet&&end.getBoundingClientRect().bottom-sheet.getBoundingClientRect().top<=innerHeight-room()-12)showPaper();
        else reveal(first,end);
      }
    }
    if(go.say)ctx.announce(go.say);
  }
  // Leaving the key desk (table.js stop, on the way to any other page): the line still to come after the desk's words is
  // not said there (V4-2). Back on the desk, the solved letter is drawn as it is, without it.
  function stop(){clearTimeout(fillTimer);fillTimer=0;fillDialog?.();fillDialog=null}
  // A symbol of row 1 pressed on the paper moves the slip there (table.js tapCell). Elsewhere the magnifier opens.
  function tap(s,i){
    if(!live||live.s!==s||s.scene!=='slip')return false;
    const f=facts(s.stage);
    if(s.placed===f.right||i>=f.cols)return false;
    live.move(Math.min(i+1,f.max));
    return true;
  }
  return {fresh,copy,render,stop,dryInk,hints,keyList,stepName,tap,card,letterAt};
})();

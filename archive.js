// Archival plates and press references. All displayed scans are local.
window.CaseArchive=(()=>{
  const files=["Zodiac_Killer_cipher,_Vallejo_Times-Herald,_July_31st_1969.jpg","Zodiac_Killer_cipher,_San_Francisco_Examiner,_July_31st_1969.jpg","Zodiac_Chronicle_Cipher_July_1969.jpg","Zodiac-name.gif","Zodiac-Colour-SFC.jpg"];
  const source='https://commons.wikimedia.org/wiki/File:';
  // 6 and 7: the keys of the two solved letters, on a shelf of their own once added (D2). The desk keeps which are in
  // (filedKeys); the box shows what it holds.
  const names=['Z408','Z340','Z13','Z32','sketch','press','key408','key340'];
  const link=(url,title)=>'<a target="_blank" rel="noopener noreferrer" href="'+url+'">'+title+' ↗</a>';
  function reports(t){
    return [
      ['1969.08.02',t('Z408が紙面に載る','Z408 in print'),t('投函から2日後、クロニクル紙に暗号文の一部が載りました。新聞3紙に分かれて届いたうちの1枚です。','Two days after mailing, part of Z408 appeared in the Chronicle. It was one of three pages sent to different newspapers.'),'https://www.sfchronicle.com/projects/zodiac-timeline/',t('同紙の年表と紙面','Newspaper timeline')],
      // Which page it was on is not in the research notes: no "front page" (V2-12). Nor which day the Chronicle printed
      // it (the solvers' paper gives the 12th in its text, the 13th under a figure; its sources include the Napa Register
      // and the Examiner of the 12th): the papers of the 12th and 13th, as in the blog, dated by the first of them.
      ['1969.11.12',t('手紙を報道','A letter makes the news'),t('Z340の投函から4日後の11月12日から13日にかけて、新聞各紙が、クロニクル紙に届いた手紙について報じました。','Four days after Z340 was mailed, newspapers began reporting on the letter the Chronicle had received. Stories ran on November 12 and 13.'),'https://www.sfchronicle.com/news/article/Chronicle-Covers-A-creepy-cryptic-card-from-the-10463652.php',t('回顧記事','Retrospective')],
      ['2020.12.11',t('51年後、Z340の解読を報道','Z340 solved after 51 years'),t('原紙を受け取った新聞社が、3人のチームによる解読を報じました。','The newspaper that received Z340 reported the team’s solution.'),'https://www.sfchronicle.com/crime/article/zodiac-340-cypher-cracked-by-code-expert-51-years-15794943.php',t('解読報道','News report')]
    ];
  }
  // Remember the shelf while this tab is open. Browsing never updates game progress; adding a key is a press of its own,
  // recorded by the desk (connect).
  const shelfKey='hlo.solverstable.shelf';
  let shelf=1, lastPart=0, browsed=false;
  // The list: the six items, none of them open. The Archive button of the top bar starts here, with the item seen
  // last marked, so the list is found and the last item is one press away (H19). listing: the box shows the list.
  let listing=false;
  const buttonNames=t=>['Z408','Z340','Z13','Z32',t('似顔絵','Sketch'),t('新聞・記事','News'),t('Z408の対応表','Z408 key'),t('Z340の対応表','Z340 key')];
  try{
    const entry=sessionStorage.getItem(shelfKey);
    // Items 6 and 7 too (the keys). One that is not in the box when the box opens gives way to the list (show).
    if(entry&&/^[0-7]:[0-2]$/.test(entry)){
      [shelf,lastPart]=entry.split(':').map(Number);
      browsed=true;
    }
  }catch{/* Keep the current shelf in memory when storage is disabled. */}
  // Keep viewing state separate from game progress. Never persist consent.
  const positions=new Map();
  let capture=null,allowScans=false;
  // The keys (R01, R02): the tab each key showed last in this tab of the browser (0 Key, 1 Solution, 2 How it was
  // solved), in memory only; and the keys added while this window is open, whose New tag and line stay until it closes.
  const tabs=[0,0],arrived=new Set();
  // leave() runs on every page of the box and on the way to the timeline or the guide, so it keeps the tabs and the
  // keys just added: only closing the window (closed) and erasing (resetShelf) let them go.
  function leave(){
    capture?.();
    capture=null;
  }
  function resetShelf(){
    capture=null;positions.clear();allowScans=false;
    shelf=1;lastPart=0;browsed=false;listing=false;
    tabs.fill(0);arrived.clear();
    try{
      sessionStorage.removeItem(shelfKey);
      return sessionStorage.getItem(shelfKey)===null;
    }catch{return false}
  }
  function closed(){arrived.clear()}
  // Browser Forward in this document only. show() checks that a key is still filed, then uses its last tab.
  // Opening the archive from the top bar never uses this position.
  function resumeShelf(){return listing||!browsed?[]:[shelf,lastPart]}
  // The desk (table.js) lends what the keys need (connect): which keys are in the box (filed) and which letters are
  // solved (ready), adding a key (file: true when it went in just now), the summary setting (brief, setBrief), a key's
  // Solution tab (result), whether motion is off (calm) or the dawn is breaking (dawning), its sounds (play), the
  // window's status line (say, and hush to empty it), its way of keeping a number with its unit (keepUnits), the box
  // drawing (box) and the practices solved (lessons).
  // Adding a key is the reader's own press, and the desk keeps the record; browsing the box still changes nothing.
  let desk=null;
  function connect(d){desk=d}
  const held=item=>item>=6&&!!desk?.filed(item-6);
  // The names of the button that adds a solved letter's key to the box (D6): on the letter's page, "add … to the
  // archive", then "open … in the archive"; on the scan's card in the box, "open …" once it is in.
  function keyLabel(t,i,filed,inBox=false){
    const z=['Z408','Z340'][i];
    if(!filed)return t(z+'の対応表を資料箱に入れる','Add the '+z+' key to the archive');
    return inBox?t(z+'の対応表を開く','Open the '+z+' key'):t('資料箱で'+z+'の対応表を開く','Open the '+z+' key in the archive');
  }
  const nb=s=>'<span class="unbroken">'+s+'</span>';
  const esc=s=>String(s).replace(/[&<>"]/g,m=>'&#'+m.charCodeAt(0)+';');
  // The key's line on a letter's card (D3, D4). Z408 and Z340, once solved: a button that adds the key (a record from
  // before the keys gets it here, not by itself) or, once it is in, opens it. Z13 and Z32: none, shown from the time
  // Z408's card has its line, so that "none" reads against it (R24).
  function archiveKeyGuide(t){
    return '<span class="archiveGuide" id="archiveKeyGuide">'+
      t('結果や経緯を探すには、対応表を開いて［解読結果］か［解き方］を選びます。','Open a key, then choose Solution or How it was solved.')+'</span>';
  }
  function keyRow(t,i){
    if(!desk)return '';
    if(i<2)return desk.ready(i)?'<dt>'+t('対応表','Key')+'</dt><dd>'+archiveKeyGuide(t)+'<button type="button" class="bookFile" aria-describedby="archiveKeyGuide" data-file="'+i+'">'+(desk.box||'')+
      '<span>'+keyLabel(t,i,held(6+i),true)+'</span></button></dd>':'';
    return desk.ready(0)?'<dt>'+t('対応表','Key')+'</dt><dd>'+t('なし（広く認められた解読結果がないため）','None (no generally accepted solution)')+'</dd>':'';
  }
  // The Key tab (D2; 4.2-4.5). One row for each letter, A to Z, with the symbols that stand for it: the most used first,
  // and the same count in the order they first appear on the page, read across from the top left (on Z340 too, not in
  // reading order). Not the order the writer first used them: on Z408 that shows the cycle of the later question on its
  // writing slips (decision 1). Under each symbol, how often it appears on the whole page. On Z408, the seven symbols
  // that the guess set are framed (D5); Z340's key is borrowed, so none. Read aloud by the transcription, with one
  // sentence before the rows that says so (R4-1), and the rows by letter: "E, 7 symbols", "W, 9 times".
  function keyTable(t,k){
    const z408=k===0,{ct,key,crib}=z408?CaseNight.z408:{ct:PAPERS[6].sheet,key:PAPERS[6].key,crib:[]};
    const draw=z408?CaseNight.sign:c=>Ink.icon(c);
    const count={},first={};
    [...ct].forEach((c,i)=>{count[c]=(count[c]||0)+1;if(!(c in first))first[c]=i});
    const rows=[...new Set(Object.values(key))].sort().map(letter=>{
      const signs=Object.keys(key).filter(c=>key[c]===letter).sort((a,b)=>(count[b]||0)-(count[a]||0)||(first[a]??ct.length)-(first[b]??ct.length));
      const n=signs.length;
      return '<li><b aria-hidden="true">'+letter+'</b><span class="sr">'+t(letter+'、'+n+'種類。',letter+', '+n+(n===1?' symbol.':' symbols.'))+'</span><span class="bookSigns">'+
        signs.map(c=>{
          const mine=crib.includes(c),times=count[c]||0;
          return '<span class="bookSign'+(mine?' framed':'')+'">'+draw(c)+'<small aria-hidden="true">'+times+'</small><span class="sr">'+
            esc(c)+t('、'+times+'回'+(mine?'、あなたが決めた':'')+'。',', '+times+(times===1?' time':' times')+(mine?', set by you':'')+'.')+'</span></span>';
        }).join('')+'</span></li>';
    }).join('');
    // The facts on screen are those of the research notes and the desk's own words; counts found only in the data (Z340's
    // 21 letters, its six symbols for E and T, + 24 times for H) are left to the table (R03).
    const points=z408?[
      t(nb('54種類')+'の記号が、'+nb('23種類')+'の英字を表す（J・Q・Zは出てこない）','54 kinds of symbols stand for 23 letters (J, Q and Z never appear).'),
      t('Eを表す記号は'+nb('7種類')+'で、どれも'+nb('9回')+'まで。いちばん多い記号（'+nb('16回')+'）はMを表す','E has seven symbols, none used more than nine times. The most common symbol (16 times) stands for M.'),
      t('Kを表す記号は'+nb('1種類')+'だけなので、KILLのKはいつも同じ形','K has only one symbol, so the K in KILL always looks the same.')]:[
      // Named as the practices name it (V1-4): the archive is where the methods of the night meet the real letters.
      t('記号は'+nb('63種類')+'（解読チームの数え方）で、英字の'+nb('26種類')+'より多い。そのため、同じ英字をいくつもの記号で表している（同音換字）',
        'There are 63 kinds of symbols, as the solvers count them, more than the 26 letters of English, so several symbols stand for the same letter (homophonic substitution).')];
    return '<p>'+(z408?t('広く認められているZ408の対応表です。枠の付いた'+nb('7つ')+'は、あなたがI・KILL・LIKEを当てはめて英字を決めた記号です。',
        'This is the generally accepted key to Z408. The seven framed symbols are the ones whose letters you set by placing I, KILL and LIKE.'):
      t('解読チームから借りた対応表です。この机であなたが見つけたのは、記号を読む順番のほうです。','This is the key borrowed from the solvers. What you found at this desk was the order in which to read the symbols.'))+'</p>'+
      '<ul class="bookPoints">'+points.map(s=>'<li>'+s+'</li>').join('')+'</ul>'+
      // The label over the rows is for the eyes; the list says it in words.
      '<p class="bookTag" aria-hidden="true">'+t('英字　→　記号（数字は出てくる回数）','Letter → symbols (number = times used)')+'</p>'+
      '<p class="sr">'+(z408?t('記号は、書き写しに使う英字や数字で読みます（画面の形と違うこともあります）。','Symbols are read by the letters and numbers used to copy them out (these may differ from the shapes on screen).'):
        t('記号は解読チームの転写の文字で読みます（画面の形とは違います）。','Symbols are read by the characters the solvers used to transcribe them (these differ from the shapes on screen).'))+'</p>'+
      '<ul class="bookRows" aria-label="'+t('英字ごとの記号（数字は出てくる回数）','Symbols for each letter (number = times used)')+'">'+rows+'</ul>';
  }
  // The How-it-was-solved tab (3.5): the three steps of this desk, named as on the record's cards (予想する, 試し読み,
  // 確かめる), each with what you did here and what really happened, then what is known and what is not. One sentence for
  // this desk, two at most for the real story, one under the other at every width (R20). Only facts in the research notes
  // (R1, R2): the dates of the solving and the hours are left out (G6, H26), no program's name (H9), no "AI", the FBI only
  // as announcing that it confirmed the solution. In the summary setting, Z340's last unknown does not say LIFE IS (the
  // owner's decision on letter 306): it names the six symbols instead.
  function keyHow(t,k){
    // The desk's guess was of the symbol for I, with the words Bettye expected (the case files give the words, then ask
    // where I goes): so the words are hers here, and the guess the player's (V1-5). Donald's first guess stands alone in its
    // column, without "too" (V2-07).
    const steps=k===0?[
      [t('予想する','Guess'),t('記号を数えるだけでは英字が決まらないので、'+nb('ベティ')+'が考えた語（IとKILL）を手がかりに、Iを書く記号を予想した','Counting the symbols could not tell which letter each one stood for, so you used the words Bettye expected (I and KILL) to guess which symbol to write I on.'),
        t(nb('ドナルド')+'は最初、'+nb('16回')+'出る記号をEだと思ったと、1969年8月9日付のクロニクル紙で話している。'+nb('ベティ')+'は、IとKILLが出てくると考えたと伝えられている',
          'Donald told the San Francisco Chronicle (August 9, 1969) that he first took the symbol that appears 16 times for E. Bettye is said to have guessed that I and KILL would appear.')],
      [t('試し読み','Try a reading'),t('KILLの札を'+nb('1行目')+'で動かして当てはめた','You slid the KILL slip along row 1 to fit it in.'),
        t(nb('ドナルド')+'は、KILLに合いそうな'+nb('4つ')+'の記号の並びを探したと、同じ記事で話している','In the same article, Donald said he looked for four symbols in a row that could fit KILL.')],
      [t('確かめる','Check'),t('KILLがほかの行でも読める位置を選び、すでに入った英字に合う語（LIKE）を当てはめた','You chose the place where KILL also reads in another row, then fitted in the word that agreed with the letters already written (LIKE).'),
        t('夫妻は語を当てはめては確かめ、'+nb('1週間')+'ほどで解いたと伝えられている。回答は、'+nb('1969年8月8日')+'に'+nb('クロニクル紙')+'に届いた',
          'The Hardens kept placing words and checking them, and are said to have solved it in about a week. Their solution reached the Chronicle on August 8, 1969.')]
    ]:[
      [t('予想する','Guess'),t('横に読んでも英語にならないので、記号のまま組を数え、'+nb('間隔19')+'の山（'+nb('37回')+'）を選んだ','Reading across gave no English, so you counted pairs of symbols as they were and chose the peak at gap 19 (37 repeats).'),
        // What the key was tried on, and in the desk's words for it (英字にする), not 当てる, which also means "to guess"
        // (V2-08, V3-6).
        t(nb('1969年')+'、FBIはZ408の対応表でZ340を英字にしてみたが、読めなかった。'+nb('間隔19')+'の組が多いことには、'+nb('2015年')+'に'+nb('ファン・エイク')+'とフォーラムの利用者が別々に気づいた',
          'In 1969, the FBI tried Z408’s key on Z340 and could not read it. In 2015, Van Eycke and a forum user each noticed that pairs 19 apart repeat often.')],
      [t('試し読み','Try a reading'),t(nb('下へ1行')+'・'+nb('右へ2列')+'の斜めの道で読み、'+nb('9行目')+'の次は区画の中で上に戻った','You read along the diagonal, one row down and two columns right, and after row 9 went back up inside the section.'),
        t('解読チームは並べ方の候補を'+nb('65万通り')+'以上作り、プログラムで候補ごとに対応表を探した。'+nb('2020年12月3日')+'、紙を区画に分けた候補から、HOPE YOU ARE などの句が出た',
          'The solvers made over 650,000 candidate orders and, with a computer program, looked for a key for each one. On December 3, 2020, a candidate that split the paper into sections gave phrases such as HOPE YOU ARE.')],
      [t('確かめる','Check'),t('英語が崩れる'+nb('3か所')+'を直すと、'+nb('340個')+'の記号が同じ対応表で最後まで英文になった','Once the three places where the English broke were fixed, all 340 symbols read as English to the end with the same key.'),
        t('最初の'+nb('9行')+'には'+nb('63種類')+'の記号がすべて出てくるので、出てきた句から対応表全体が決まった。'+nb('12月11日')+'、FBIが解読を確認したと発表した',
          'All 63 kinds of symbols appear in the first nine rows, so the phrases found there led to the whole key. On December 11, the FBI announced that it had confirmed the solution.')]
    ];
    // What each letter was, in the names the practices gave (V1-4), so the night's line closes here: transposition,
    // substitution, homophonic substitution, the two together, then Z408 and Z340. The practice is named only for a
    // player who solved it, as on Z408's page in the case files (story.js: Practice 3, else Practice 4).
    const lessons=desk.lessons?.()||[],same=lessons[2]===true?3:lessons[3]===true?4:0;
    const known=k===0?[t('Z408は、'+(same?nb('練習'+same)+'と同じ':'')+'同音換字の暗号で、文字の順番は入れ替えていなかった',
        'Z408 used homophonic substitution'+(same?', as in Practice '+same:'')+'. The order of the letters had not been changed.')]:
      [t('Z340は、'+(lessons[3]===true?nb('練習4')+'と同じく、':'')+'同音換字に転置を重ねた暗号だった',
        (lessons[3]===true?'Like the telegram in Practice 4, Z340':'Z340')+' added a transposition on top of homophonic substitution.'),
        t('同じ対応表で'+nb('340個')+'の記号が最後まで英文になることが、この解読が正しいと考えられている理由の'+nb('1つ')+'である','One reason the solution is accepted as correct is that a single key turns all 340 symbols into English, all the way to the end.')];
    const open=k===0?[t('最後の'+nb('18個')+'の記号の意味は、今もわかっていない','What the last 18 symbols mean is still unknown.'),
        t('書き手がだれかは、本文からはわからなかった','The message did not show who the writer was.')]:[
      desk.brief()?t(nb('10行目')+'の右端の'+nb('6字')+'を読む位置には'+nb('2つ')+'の案があり、解読チームの論文は、解く人の判断によるとしている','There are two places to read the six symbols at the right end of row 10; the solvers’ paper says the choice is a matter of judgment.'):
        t('LIFE IS を読む位置には'+nb('2つ')+'の案があり、解読チームの論文は、解く人の判断によるとしている','There are two places to read LIFE IS; the solvers’ paper says the choice is a matter of judgment.'),
      t('書き手がこの並べ方を手でどう作ったかは、わかっていない','How the writer made this arrangement by hand is still unknown.')];
    return '<p>'+(k===0?t('途中で飛ばした場面も含め、この机の手順と、'+nb('1969年')+'に'+nb('ハーデン夫妻')+'がしたことを並べました。','This guide includes steps you may have skipped. Compare the desk’s version with what the Hardens did in 1969.'):
        t('途中で飛ばした場面も含め、この机の手順と、'+nb('2020年12月')+'に解かれるまでのできごとを並べました。解読チームは、読む順番と対応表の両方を探しました。',
          'This guide includes steps you may have skipped. Compare the desk’s version with what happened before Z340 was solved in December 2020. The solvers had to find both the reading order and the key.'))+'</p>'+
      steps.map(([name,here,real])=>'<h3 class="bookStep">'+name+'</h3><dl class="bookPair"><dt>'+t('この机で','At this desk')+'</dt><dd>'+here+'</dd>'+
        '<dt>'+t('実際には','What really happened')+'</dt><dd>'+real+'</dd></dl>').join('')+
      '<h3 class="bookStep">'+t('わかったこと','What we know')+'</h3><ul class="bookList">'+known.map(s=>'<li>'+s+'</li>').join('')+'</ul>'+
      '<h3 class="bookStep">'+t('わかっていないこと','What we still don’t know')+'</h3><ul class="bookList">'+open.map(s=>'<li>'+s+'</li>').join('')+'</ul>';
  }
  // The card under a key's tabs (3.5): what it is, when the letter was mailed, who solved it, how its symbols were counted
  // (the number depends on whose transcription, R18), and for Z340, that this desk borrowed the key. Under the tabs, not
  // above as on the scans' pages: here the table comes first, and there is no photograph to name.
  function keyMeta(t,k){
    const rows=k===0?[[t('投函日','Mailed'),'1969.07.31'],[t('解読','Solved by'),t(nb('ハーデン夫妻')+'（'+nb('1969年')+'）','Donald and Bettye Harden (1969)')],
        [t('記号の種類','Kinds of symbols'),t('54（'+nb('デビッド・オランチャク')+'の転写で数えた数）','54, counted in David Oranchak’s transcription')]]:
      [[t('投函日','Mailed'),'1969.11.08'],[t('解読','Solved by'),t(nb('3人')+'の解読チーム（'+nb('2020年12月')+'）','A team of three (December 2020)')],
        [t('記号の種類','Kinds of symbols'),t('63（解読チームの数え方）','63, in the solvers’ transcription')],[t('この机では','At this desk'),t('対応表を借りて使った','The key was borrowed')]];
    return '<div class="archiveMeta"><span class="sourceTag">'+t('解読の資料','Solution notes')+'</span><dl>'+rows.map(([dt,dd])=>'<dt>'+dt+'</dt><dd>'+dd+'</dd>').join('')+'</dl></div>';
  }
  // A key's page (3.3): while this window is open after the key went in, a line that says so; the keys in the box, this
  // one pressed; the three tabs, each a button with aria-pressed as Z408's parts; the tab; its card; the way to the scans.
  // No warning before it, as before the scans: the Solution tab follows the summary setting.
  function keyPage(t,item,tab){
    const k=item-6,z=['Z408','Z340'][k],labels=buttonNames(t);
    return (arrived.has(item)?'<p class="shelfNote">'+t(labels[item]+'が資料箱に入りました。','The '+z+' key has been added to the archive.')+'</p>':'')+keyShelf(t,item)+
      '<div class="parts keyTabs">'+[t('対応表','Key'),t('解読結果','Solution'),t('解き方','How it was solved')].map((s,i)=>
        '<button type="button" data-tab="'+i+'" aria-pressed="'+(i===tab)+'">'+s+'</button>').join('')+'</div>'+
      '<div class="keyBook">'+(tab===1?desk.result(k):tab===2?keyHow(t,k):keyTable(t,k))+'</div>'+keyMeta(t,k)+
      '<p class="bookScans"><button type="button" class="textLink" id="toScans">'+t(z+'の原紙の複製へ →','To the '+z+' scans →')+'</button></p>';
  }
  // The links at the end of every page of the box, with the same name as the desk's button and the window's heading.
  // New-tab links are read aloud with a comma, not the middle dot.
  function closing(t,box){
    box.insertAdjacentHTML('beforeend','<div class="archiveLinks archiveEnd"><button id="event">'+t('事件の背景と遊び方','Background & guide')+'</button> '+link('https://arxiv.org/abs/2403.17350',t('解読者の論文','Solvers’ paper'))+'</div>');
    box.querySelectorAll('a[target="_blank"]').forEach(a=>{
      a.title=t('新しいタブで開く','Opens in a new tab');
      a.setAttribute('aria-label',a.textContent.replace(' ↗','').replaceAll(' · ',', ')+t('、',', ')+a.title);
    });
  }
  // The keys in the box, in a row of their own (D2): under the six items on the list, with its heading, and at the top of
  // a key's page, where the key shown is pressed. Only the keys added. New: added while this window is open (2.4). A key
  // just added is the item seen last too: it has New only, and Last viewed once New is gone (one tag to a key).
  // A tag on a button is heard after a pause, not run into the name ("Z408 key New Last viewed", V3-12): a comma for the
  // ear only, so the tags on screen and their text stay as they are.
  const pause=t=>'<span class="sr">'+t('、',', ')+'</span>';
  function keyShelf(t,current,seen=-1){
    const keys=[6,7].filter(held);
    if(!keys.length)return '';
    const labels=buttonNames(t);
    return (current<0?'<h3 class="shelfHead">'+t('解いた暗号の対応表','Keys to the solved ciphers')+'</h3>'+archiveKeyGuide(t):'')+
      '<div class="catalog keyShelf">'+keys.map(i=>'<button type="button" data-archive="'+i+'"'+(current<0?' aria-describedby="archiveKeyGuide"':'')+' aria-pressed="'+(i===current)+'">'+labels[i]+
        (arrived.has(i)?pause(t)+'<small class="newTag">'+t('新しく入った','New')+'</small>':'')+
        (i===seen&&!arrived.has(i)?pause(t)+'<small class="lastSeen">'+t('前に見た','Last viewed')+'</small>':'')+'</button>').join('')+'</div>';
  }
  // The list (H19). Nothing opens until an item is chosen; the item seen last in this tab carries a mark. Under the six
  // items, the keys added so far (none: no heading either).
  function list(t,box,focus=false){
    leave();
    // The status line said that a key went in; the list is another page (V4-3).
    desk?.hush?.();
    listing=true;
    const pane=box.closest('dialog');
    pane.querySelector('#boxTitle').textContent=t('資料箱','Archive');
    const seen=browsed?shelf:-1;
    box.innerHTML='<p class="shelfLead">'+t('見たい資料を選んでください。','Choose an item to view.')+'</p>'+
      '<div class="catalog shelfList">'+buttonNames(t).slice(0,6).map((s,i)=>'<button data-archive="'+i+'" aria-pressed="false">'+s+
        (i===seen?pause(t)+'<small class="lastSeen">'+t('前に見た','Last viewed')+'</small>':'')+'</button>').join('')+'</div>'+keyShelf(t,-1,seen);
    closing(t,box);
    box.querySelectorAll('[data-archive]').forEach(b=>b.onclick=()=>show(t,box,+b.dataset.archive,lastPart,'shelf'));
    pane.scrollTop=0;
    // The item seen last, or Z408 when that one is not on the list (a key no longer in the box).
    if(focus)(box.querySelector('[data-archive="'+seen+'"]')||box.querySelector('[data-archive="0"]')).focus({preventScroll:true});
  }
  // viewIndex: the item to show. Without one (the top bar's Archive, or the way back from the guide or the timeline
  // opened in the box), a box that opens now starts at the list, and the way back returns to the list or the item.
  // part: Z408's part (0-2); for a key (6, 7), its tab (0 Key, 1 Solution, 2 How it was solved).
  // focus: what brought the page. 'shelf' an item's button, 'part' a part, 'image' and 'warning' the scans' switches;
  // for a key, 'tab' a tab, 'arrive' the key added just now, 'key' a key already in, both from the letter's page or the
  // scan's card, and 'brief' the summary switch on its Solution tab. Those open the tab given; the other ways (an item's
  // button, back from the guide or the timeline, the browser's Back) open the tab the key showed last (R02).
  function show(t,box,viewIndex,part=lastPart,focus=false){
    const pane=box.closest('dialog');
    // The window's status line is about the key that has just gone in, and only until another page is shown: a tab, an
    // item, the list (V4-3). The visible line on the key's page stays until the window closes.
    if(focus!=='arrive')desk?.hush?.();
    if(viewIndex===undefined){
      if(!pane.open||listing){list(t,box);return}
      viewIndex=shelf;
    }
    // A key that is not in the box (erased in another tab, or an older record): the list instead.
    if(viewIndex>=6&&!held(viewIndex)){list(t,box,pane.open&&!!focus);return}
    leave();
    listing=false;
    shelf=viewIndex;browsed=true;
    if(viewIndex===0)lastPart=part;
    const key=viewIndex>=6,k=viewIndex-6;
    let tab=0;
    if(key){
      tab=['tab','arrive','key','brief'].includes(focus)&&[0,1,2].includes(part)?part:tabs[k];
      tabs[k]=tab;
      if(focus==='arrive')arrived.add(viewIndex);
    }
    // Each tab keeps its own place in the window, so the place read on one tab does not land on another (R02).
    const doc=viewIndex===0?'0:'+part:key?viewIndex+':'+tab:String(viewIndex);
    const state=positions.get(doc);
    const gated=viewIndex<4&&!allowScans;
    try{sessionStorage.setItem(shelfKey,shelf+':'+lastPart)}catch{}
    const labels=buttonNames(t);
    const item=names[viewIndex];
    const heading=pane.querySelector('#boxTitle');
    const itemName=labels[viewIndex]+(viewIndex===0?t('・第'+(part+1)+'部',' · Part '+(part+1)):'');
    const z=['Z408','Z340'][k];
    heading.innerHTML='<button type="button" id="catalogTop"><span>'+t('資料箱 ↑','Archive ↑')+'</span><b>'+itemName+'</b></button>';
    const top=heading.querySelector('button');
    top.title=t('資料の一覧に戻る','Back to archive list');
    top.setAttribute('aria-label',itemName.replace(' · ',', ')+t('、',', ')+top.title);
    // Back to the list itself, with the focus on the item just left (marked as seen last).
    top.onclick=()=>list(t,box,true);
    const plates=[
      ['z408'+('abc'[part])+'.jpg',files[part],'1969.07.31', ['Vallejo Times-Herald','San Francisco Examiner','San Francisco Chronicle'][part],
        t('新聞3紙が受け取ったのは、8行×17列の紙が1枚ずつです。3枚で1つの暗号文になります。','Each of the three newspapers received one sheet of eight rows of 17 symbols. Together, the three sheets form one cipher.')],
      ['z340.jpg','4abc_-_San_Francisco_Chronicle_Dripping_Pen_Card_November_8_1969_340_Cipher_COLOR.jpg','1969.11.08','San Francisco Chronicle',
        t('Z340のカラー写真です。横17列、縦20行。机の図は原紙の記号を読みやすく描き直しています。6行12列は原紙に修正跡があり、図では転写に従いました。','A color photograph of Z340: 17 columns and 20 rows. The desk redraws the original symbols for easier reading. The original shows a correction in row 6, column 12; the desk follows the transcription there.')],
      ['z13.gif',files[3],'1970.04.20','San Francisco Chronicle',
        // The symbols named as the case files name them (story.js: 8が入った丸の記号, 2回出てくる記号); 印 is the stamp
        // and the marks the box puts on symbols (V2-04).
        t('手紙の冒頭にある My name is のすぐ下がZ13です。8が入った丸の記号が3回出てきます。','Look under “My name is” near the top for Z13. Notice the circled 8, which appears three times.')],
      ['z32.jpg',files[4],'1970.06.26','San Francisco Chronicle',
        t('手紙のいちばん下の2行がZ32です。地図が同封されていました。記号の総数に比べて、2回出てくる記号が少ないことに注目してください。','Z32 occupies the bottom two lines. A map accompanied the letter. Notice how few of its symbols repeat, compared with how many there are.')],
      ['sketch.jpg','Zodiac-Killer.jpg','1969','San Francisco Police Department',
        t('犯人像の資料です。サンフランシスコ市警が目撃者の証言をもとに作成した似顔絵です。眼鏡や髪形も、目撃時の印象を描いたものです。この絵から本人を特定することはできません。','This sketch shows what witnesses said the suspect looked like. San Francisco police made it from their descriptions. Details such as hair and glasses reflect impressions at the time. The sketch alone cannot identify anyone.')]
    ];
    // The six items' row, on their own pages only: a key's page has the keys' shelf instead (keyPage).
    let html=key?keyPage(t,viewIndex,tab):'<div class="catalog">'+labels.slice(0,6).map((s,i)=>'<button data-archive="'+i+'" aria-pressed="'+(viewIndex===i)+'">'+s+'</button>').join('')+'</div>';
    if(item==='press'){
      const cuttings=reports(t);
      html+='<h3>San Francisco Chronicle</h3><b class="sourceTag">'+t('報道の要約','Press summaries')+'</b><p class="tagNote">'+t('1通目のZ408と2通目のZ340について、3件の報道を古い順に紹介します。','Three reports about the first two letters, Z408 and Z340, in date order.')+'</p>'+
        '<p class="sourceNotice">'+t('↗ は新聞社の記事です。新しいタブで開きます。事件の写真や記述を含む記事や、登録が必要な記事があります。','Links marked ↗ open the newspaper in a new tab. Articles may contain photos or details of the case or require a subscription.')+'</p>'+
        cuttings.map(([d,title,body,url,label])=>'<article class="cutting"><small>'+t('掲載日　','Published · ')+d+'</small><h3>'+title+'</h3><p>'+body+'</p>'+link(url,label)+'</article>').join('');
    }else if(!key){
      const [f,file,d,credit,desc]=plates[viewIndex];
      if(item==='Z408')html+='<div class="parts">'+[1,2,3].map((n,i)=>'<button data-part="'+i+'" aria-pressed="'+(i===part)+'">'+t('第'+n+'部','Part '+n)+'</button>').join('')+'</div>';
      const sketch=item==='sketch';
      const metadata='<div class="archiveMeta"><span class="sourceTag">'+(sketch?t('捜査資料の複製','Sketch reproduction'):t('原紙の複製','Letter reproduction'))+'</span>'+
        '<dl><dt>'+(sketch?t('作成年','Year'):t('投函日','Mailed'))+'</dt><dd>'+d+'</dd>'+
        '<dt>'+(sketch?t('作成','By'):t('宛先','To'))+'</dt><dd>'+credit+'</dd>'+(viewIndex<4?keyRow(t,viewIndex):'')+'</dl></div>';
      if(gated){
        html+='<section class="scanGate" aria-labelledby="scanWarning"><h3 id="scanWarning">'+t('原紙を見る前に','Before viewing the letters')+'</h3>'+
          '<p>'+t('手紙には死や暴力の記述があります。原紙を開かずに、1通目と2通目に関する新聞記事の要約も読めます。','These letters mention death and violence. You can read about the first two letters without opening the scans.')+'</p>'+
          '<div class="archiveLinks"><button id="pressOnly">'+t('1・2通目の報道へ','News on letters 1 and 2')+'</button><button id="showScans">'+t('複製を見る','View letter scans')+'</button></div></section>'+metadata;
      }else{
        html+=metadata+'<p>'+desc+'</p>'+
        '<button id="enlarge" aria-pressed="false">'+t('拡大して見る','Enlarge')+'</button>'+
        (item==='Z340'?' <button id="locate" aria-pressed="false">'+t('6行12列の修正跡','The correction at row 6, column 12')+'</button>':'')+
        '<div id="scan" tabindex="0" data-sheet="'+item+'"><img src="'+(item==='Z340'?'':'archive/')+f+'" alt="'+labels[viewIndex]+' · '+credit+' · '+d+'"></div>'+
        (item==='sketch'?'<p>'+t('手紙に書かれた人数や行動は、書き手の主張です。目撃者の証言や捜査で確認された事実とは区別して読みましょう。','The numbers of people and the events described in the letters are the writer’s claims. Keep them separate from what witnesses said and what the investigation confirmed.')+'</p>':'')+
        // What the Commons licence templates mean, in words. The letter scans carry PD-US-no-notice. The sketch carries
        // PD-CAGov (checked in its wikitext on 2026-12-20, round3_todo.md R3-1): a public record made by a California
        // government agency, public domain in the US.
        '<div class="sources">'+link(source+file,'Wikimedia Commons')+'<span>'+t('Commonsでの権利の表示　','Rights shown on Commons: ')+(item==='sketch'?
          t('米国ではパブリックドメイン（カリフォルニア州の公的機関が作った公文書のため）','Public domain in the US (a public record made by a California government agency)'):
          t('米国ではパブリックドメイン（著作権の表示なしで発行されたため）','Public domain in the US (published without a copyright notice)'))+'</span>'+
        (item==='Z340'?link('https://www.zodiackillerfacts.com/gallery/albums/userpics/10001/4abc_-_San_Francisco_Chronicle_Dripping_Pen_Card_November_8_1969_340_Cipher_COLOR.jpg','Zodiac Killer Facts'):'')+'</div>';
        if(!sketch)html+='<button id="hideScans">'+t('原紙を非表示にする','Hide letter scans')+'</button>';
      }
    }
    box.innerHTML=html;
    closing(t,box);
    box.querySelectorAll('[data-archive]').forEach(b=>b.onclick=()=>{
      const next=+b.dataset.archive;
      if(next!==shelf)show(t,box,next,lastPart,'shelf');
    });
    box.querySelectorAll('[data-part]').forEach(b=>b.onclick=()=>{
      if(+b.dataset.part!==part)show(t,box,0,+b.dataset.part,'part');
    });
    box.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>{
      if(+b.dataset.tab!==tab)show(t,box,viewIndex,+b.dataset.tab,'tab');
    });
    // The summary switch on a Solution tab: the desk's one setting, so the page under the window follows it too (as in
    // Settings), then this tab again, at its heading (R21).
    box.querySelectorAll('[data-brief]').forEach(b=>b.onclick=()=>{
      desk.setBrief(b.dataset.brief==='on');
      show(t,box,viewIndex,1,'brief');
    });
    // On a letter's card: the key goes in here and now (an older record, D3), with the same arrival as from the letter's page.
    box.querySelectorAll('[data-file]').forEach(b=>b.onclick=()=>{
      const i=+b.dataset.file;
      show(t,box,6+i,0,desk.file(i)?'arrive':'key');
    });
    const scans=box.querySelector('#toScans');
    if(scans)scans.onclick=()=>show(t,box,k,k===0?lastPart:0,'shelf');
    if(key){
      // Numbers keep their units in the sentences and the lists of words; the rows of the table are flex boxes.
      // The note of Z340's translation is a small (V2-02: 340｜個).
      box.querySelectorAll('.shelfNote,.keyBook p,.keyBook small,.bookPoints li,.bookList li,.keyBook dd,.archiveMeta dd').forEach(el=>desk.keepUnits(el));
      if(focus==='arrive'){
        // The key settles on its shelf (2.3): once, not with motion off nor while the dawn breaks (R07). The line at the top
        // stays until the window closes; the status line says it once. Added from a card in the open window: the sound of
        // a sheet laid in (from the letter's page, the window's opening plays it, table.js dialog).
        const placed=box.querySelector('.keyShelf [aria-pressed=true]'),still=desk.calm()||desk.dawning();
        if(!still){
          placed.classList.add('arriving');
          const settled=e=>{
            if(e.animationName!=='shelveKey')return;
            placed.classList.remove('arriving');
            placed.removeEventListener('animationend',settled);
            placed.removeEventListener('animationcancel',settled);
          };
          placed.addEventListener('animationend',settled);
          placed.addEventListener('animationcancel',settled);
        }
        desk.say(t(labels[viewIndex]+'が資料箱に入りました。','The '+z+' key has been added to the archive.'));
        if(pane.open)desk.dawning()?desk.play('paper',.45):desk.play('page',.6);
      }
    // The other pages: the scans' notes and cards, the warning before them and the press cuttings (V2-02: 縦20｜行).
    }else box.querySelectorAll(':scope > p, .scanGate p, .archiveMeta dd, .cutting h3, .cutting p').forEach(el=>desk?.keepUnits(el));
    if(gated){
      box.querySelector('#pressOnly').onclick=()=>show(t,box,5,lastPart,'shelf');
      box.querySelector('#showScans').onclick=()=>{allowScans=true;show(t,box,shelf,part,'image')};
    }
    const hide=box.querySelector('#hideScans');
    if(hide)hide.onclick=()=>{allowScans=false;show(t,box,shelf,part,'warning')};
    const zoom=box.querySelector('#enlarge'),scan=box.querySelector('#scan');
    function revealScan(){
      // Keep the fit/zoom control and the top of the image together under the sticky header.
      const heading=pane.querySelector('.dialog-title').getBoundingClientRect();
      const control=zoom.getBoundingClientRect();
      const edge=pane.getBoundingClientRect().bottom;
      if(control.top<heading.bottom+4||scan.getBoundingClientRect().bottom>edge-4)
        pane.scrollTop+=control.top-heading.bottom-8;
    }
    let detail=state?.detail;
    function detailPosition(){
      return scan?.classList.contains('large')?{x:scan.scrollLeft,y:scan.scrollTop}:detail;
    }
    function showDetail(){
      scan.scrollLeft=detail?.x??0;
      scan.scrollTop=detail?.y??(item==='Z32'?scan.scrollHeight:0);
    }
    function setZoom(large){
      scan.classList.toggle('large',large);
      zoom.setAttribute('aria-pressed',large);
      zoom.textContent=large?t('全体を見る','Show the whole sheet'):t('拡大して見る','Enlarge');
    }
    if(zoom)zoom.onclick=()=>{
      const large=!scan.classList.contains('large');
      if(!large)detail=detailPosition();
      setZoom(large);
      if(large)showDetail();else revealScan();
    };
    const img=scan?.querySelector('img');
    if(scan&&state?.large)setZoom(true);
    if(scan&&item==='Z340'){
      const locate=box.querySelector('#locate'),plate=document.createElement('div');
      plate.className='facsimile';scan.append(plate);plate.append(img);
      function mark(yes){
        plate.classList.toggle('positioned',yes);
        locate.setAttribute('aria-pressed',yes);
      }
      if(state?.marked)mark(true);
      zoom.addEventListener('click',()=>mark(false));
      locate.onclick=()=>{
        if(plate.classList.contains('positioned')){mark(false);return}
        if(!scan.classList.contains('large'))zoom.click();
        mark(true);
        const center=()=>{
          scan.scrollLeft=plate.offsetWidth*.644-scan.clientWidth/2;
          scan.scrollTop=plate.offsetHeight*.279-scan.clientHeight/2;
        };
        if(img.complete)center();else img.onload=center;
      };
    }
    // show() runs before showModal() on first open. Wait for layout and the image.
    const current=box.querySelector('.catalog');
    const remember=()=>positions.set(doc,{
      top:pane.scrollTop,large:scan?.classList.contains('large'),
      detail:detailPosition(),marked:!!scan?.querySelector('.positioned')
    });
    if(!gated)capture=remember;
    const restore=()=>{
      if(!current.isConnected||!pane.open)return;
      if(scan?.classList.contains('large'))showDetail();
      pane.scrollTop=gated||focus?0:state?.top||0;
      if(focus==='brief'){
        const head=box.querySelector('.bookHead');
        head.focus({preventScroll:true});
        head.scrollIntoView({block:'nearest'});
      }
      if(focus==='image'||focus==='warning'){
        const target=box.querySelector(focus==='image'?'#enlarge':'#showScans');
        target.focus({preventScroll:true});
        if(focus==='image')revealScan();else target.scrollIntoView({block:'nearest'});
      }
    };
    // The button pressed keeps the focus. A key added or opened from a card in the open window: its button on the shelf
    // (the card's button is gone). From the letter's page, the window opens with × focused (table.js dialog).
    const pressed=focus==='part'?'[data-part]':focus==='tab'?'[data-tab]':focus==='shelf'||pane.open&&(focus==='arrive'||focus==='key')?'[data-archive]':'';
    if(pressed)box.querySelector(pressed+'[aria-pressed=true]').focus({preventScroll:true});
    if(pane.open)restore();else requestAnimationFrame(restore);
    if(img&&!img.complete)img.addEventListener('load',restore,{once:true});
  }
  return {show,leave,reports,resetShelf,closed,connect,keyLabel,resumeShelf,hasHistory:()=>browsed};
})();

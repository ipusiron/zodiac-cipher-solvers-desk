'use strict';

// Optional clues for the fixed letters. The key is given, the reading order is not.
window.DeskClues=(()=>{
  // shape: add the note on letter-like symbols (table.js decides: Practice 4, the telegram, for a player who has not read
  // it in the notes of Practices 2 and 3, and the finale for a player who skipped Practice 4).
  function start(stage,t,shape=stage===5){
    if(stage===4)return '';
    const {sheet,key}=PAPERS[stage],sign=sheet[0],letter=key[sign];
    const glyph=Ink.icon(sign);
    return '<div class="clueStart">'+
      // Speech gives no transcription ID: the drawn shape does not match it.
      '<span class="sr">'+t('左上の記号は、対応表で英字の '+letter+' と読みます。',
        'The key gives the letter '+letter+' for the top-left symbol.')+'</span>'+
      // Some symbols look like letters. Inside the key, too, the symbol is named a symbol and the letter a letter.
      // Each step wraps as a whole, so a narrow screen never leaves the letter alone on a line.
      '<span aria-hidden="true"><span class="clueWord">'+t('左上の記号','Top-left symbol')+glyph+'</span> → '+
        '<span class="clueKey">'+t('対応表','Key')+'<span class="clueWord">'+t('記号','symbol')+glyph+'</span> → <span class="clueWord">'+t('英字','letter')+' <b>'+letter+'</b></span></span>'+
        '<span class="clueWord">→ '+t('先頭','Starts with')+' <b>'+letter+'</b></span></span>'+
      // Said once, on the first page of symbols a player meets: a letter-like shape says nothing about its letter.
      (shape?'<small class="clueShape">'+t('記号の中には英字に似た形もありますが、形と読みは関係ありません。','Some symbols look like letters, but a symbol’s shape tells you nothing about the letter it stands for.')+'</small>':'')+'</div>';
  }

  // Match only letters the player can already see in the trial reading.
  function words(stage,p,t){
    const {sheet,key}=PAPERS[stage];
    let head='';
    for(let i=0;i<(stage===4?7:8) && i*p<sheet.length;i++)head+=key[sheet[i*p]];
    if(stage===4){
      if(head.startsWith('THESHIP'))return t('THE ｜ SHIP（船）と区切ると、手紙の題と合うかな？','Try THE followed by SHIP. Does a ship fit the title?');
      if(head.startsWith('TEN'))return t('TEN（10）のあとも英語の文として読めそう？','TEN is a number. Can you make a sentence with what follows?');
      if(head.startsWith('TO'))return t('TO（〜へ）のあとに、行き先を表す言葉が続くかな？','TO can point to a place. Can you read a place name next?');
    }
    if(stage===5){
      if(head.startsWith('PEOPLEON'))return t('PEOPLE（人々）｜ ON…　ON は次の長い単語の始まりかも。続きも読もう。','Try PEOPLE. Could ON be the start of a longer word? Check the next letters.');
      if(head.startsWith('PEA'))return t('PEA（えんどう豆）のあとも、英語の文として読めそう？','PEA is a vegetable. Does the rest read like a sentence?');
      if(head.startsWith('PAN'))return t('PAN（フライパン）の次にも、意味の通る言葉があるかな？','PAN can mean a cooking pan. Can you read the next word too?');
      if(head.startsWith('PEG'))return t('PEG（木のくぎ）のあとに、どんな言葉が続くかな？','PEG can mean a small wooden pin. What word could come next?');
    }
    if(stage===6){
      // CAOOI is only the start of what follows IRON: "…", as after ON and YOU here (plain text: the note is set as text).
      if(head.startsWith('IRON'))return t('IRON（鉄）は英単語。次の CAOOI… も読めるかな？　1語だけなら偶然かも。','IRON is a metal. Can you read the letters after it (CAOOI…) too? One word alone could be chance.');
      if(head.startsWith('IHOPEYOU'))return t('I ｜ HOPE ｜ YOU…（あなたが〜だといいな）。その次の言葉は何かな？','I HOPE YOU… starts a wish. What word comes next?');
      if(head.startsWith('IN'))return t('IN（〜の中に）と区切ってみよう。そのあとも英語が続くかな？','IN can mean “inside.” Do the next letters form a word?');
      if(head.startsWith('IT'))return t('IT（それ）のあとに動詞が続くかな？','IT can stand for a thing. Can you find a verb next?');
      return t('先頭の I を「私」と読むなら、次にどんな言葉が続くかな？','If I stands for the writer, what might come next?');
    }
    return t('棒が高くても1語だけなら偶然かも。先頭から2語続けて読めるかな？','Even a tall bar can give a word by chance. Can you read two words in a row?');
  }

  // Columns are one-based, just as on the desk. A gap in a strip marks omitted columns.
  // limit is the height the path wraps at: 9 inside the first section, 20 down the whole paper.
  function strip(row,columns,from,to,limit=9){
    const {sheet,cols}=PAPERS[6];
    const cells=columns.map(c=>c?sheet[(row-1)*cols+c-1]:null);
    const tiles=(items,focus,style)=>items.map((v,i)=>'<span'+(i===focus?' class="'+style+'"':'')+'>'+
      (v===null?'…':Ink.icon(v))+'</span>').join('');
    const heading=columns.map(c=>'<span>'+(c||'…')+'</span>').join('');
    const source=tiles(cells,columns.indexOf(from),'clueFrom');
    let next,arrow;
    if(row===9){
      next=columns.map(c=>c?sheet[(row%limit)*cols+c-1]:null);
      arrow=limit===9?'M220 29V24Q220 15 210 15H30Q20 15 20 6V2M14 9L20 2L26 9':
        'M220 1V6Q220 15 210 15H30Q20 15 20 24V28M14 21L20 28L26 21';
    }else{
      const shifted=Array.from(sheet.slice((row-1)*cols,row*cols));
      shifted.splice(to-1,0,shifted.pop());
      next=columns.map(c=>c?shifted[c-1]:null);
      arrow='M140 1V6Q140 15 130 15H30Q20 15 20 24V28M14 21L20 28L26 21';
    }
    const dest=tiles(next,columns.indexOf(to),'clueTo');
    const link='<svg class="clueLink" viewBox="0 0 '+(row===9?240:160)+' 30" preserveAspectRatio="none"><path d="'+arrow+'"/></svg>';
    return '<div class="clueStrip'+(row===9?'':' clueShift')+'" aria-hidden="true"><span></span>'+heading+
      (row!==9?'<b>15</b>'+source+link+'<b>↳</b>'+dest:limit===9?'<b>1</b>'+dest+link+'<b>9</b>'+source:'<b>9</b>'+source+link+'<b>10</b>'+dest)+'</div>';
  }

  const wrapDiagram=(limit=9)=>strip(9,[1,2,3,0,15,16,17],17,2,limit);
  // brief: the summary setting, where no English after letter 91 is shown but the three exceptions' short stretches (G3).
  // So here the six symbols of row 10 keep their shapes without their letters, and are named by their place, as letter
  // 306 names them (the owner, 12/21; V1-3, V2-01).
  function notes(t,brief){
    const {sheet,key,cols}=PAPERS[6];
    const saved=Array.from(sheet.slice(9*cols+11,10*cols),sign=>'<span>'+Ink.icon(sign)+(brief?'':'<b>'+key[sign]+'</b>')+'</span>').join('');
    return '<figure class="clueNote"><strong>'+t('9行17列 → 1行2列','Row 9, column 17 → row 1, column 2')+'</strong>'+
      wrapDiagram()+
      '<figcaption>'+t('下に1行進むと、9行目から1行目に戻ります。右に2列進むと、17列目から1列目を通って2列目に着きます。10〜18行目の区画でも、同じように折り返します。',
        'Move down one row, from row 9 back to row 1. Move right two columns: from column 17, past column 1, to column 2. The section from row 10 to row 18 wraps the same way.')+'</figcaption></figure>'+
      '<figure class="clueNote"><strong>'+t('15行目の右端を4列目に戻す','Row 15 · Put the last symbol back in column 4')+'</strong>'+
      strip(15,[1,2,3,4,5,0,17],17,4)+
      '<figcaption>'+t('書き手は15行目で記号を1つ書き飛ばし、それを行の右端に書き足していました。17列目の記号を4列目に入れ、もとの4〜16列目を1つずつ右へずらして読みます。',
        'In row 15, the writer skipped a symbol and added it at the right end of the row. Put the column-17 symbol into column 4 and shift the symbols in columns 4–16 one column to the right.')+'</figcaption></figure>'+
      '<figure class="clueNote"><strong>'+t('10行目の右端6字は並べ替えなし','Row 10 · The last six symbols, not rearranged')+'</strong>'+
      '<div class="clueSaved" aria-hidden="true">'+saved+'</div><figcaption>'+
      t('10行12〜17列の6字は、並べ替えずに書かれていました。斜めの道からはずし、10〜18行目の区画を読み終えたところでまとめて読みます。'+(brief?'':'対応表で読むと LIFE IS です。'),
        'The six symbols in row 10, columns 12–17, were not rearranged. They stay off the diagonal path and are read together after the section of rows 10–18.'+(brief?'':' The key gives LIFE IS.'))+'</figcaption></figure>'+
      '<p>'+t('最後の2行は左から横に読み、逆向きに書かれた6語は語ごとに右から読みます。',
        'The last two rows are read across from the left, and the six backward words are each read from the right.')+'</p>'+
      // Both places read all 340 symbols as English. The paper reads it at the end and calls the place subjective.
      '<p>'+(brief?t('10行目の右端の6字を読む位置には2つの案があり、どちらでも340個の記号がすべて英文になります。この机の読み順では、最後の2行の前で読みます。解読チームの論文は最後の単語の直前に置いていますが、どこに置くかは解く人の判断によると書いています。',
          'There are two places to read the six symbols at the right end of row 10, and either way all 340 symbols read as English. The desk reads them before the last two rows. The solvers’ paper puts them just before the final word, but notes that where they go is a matter of judgment.'):
        t('LIFE IS を読む位置には2つの案があり、どちらでも340個の記号がすべて英文になります。この机の読み順では、最後の2行の前で読みます。解読チームの論文は最後の単語の直前に置いていますが、どこに置くかは解く人の判断によると書いています。',
          'There are two places to read LIFE IS, and either way all 340 symbols read as English. The desk reads it before the last two rows. The solvers’ paper puts it just before the final word, but notes that where it goes is a matter of judgment.'))+'</p>'+
      // Each line says whose reading it is, as the note of the Japanese translation does (table.js .endings).
      (brief?'':'<div class="endings"><b>'+t('この机の読み順','This desk’s reading')+'</b><div lang="en">MY NEW <mark>LIFE IS</mark> LIFE WILL BE … PARADICE DEATH</div>'+
        '<b>'+t('論文の案','The solvers’ paper')+'</b><div lang="en">MY NEW LIFE WILL BE … PARADICE <mark>LIFE IS</mark> DEATH</div></div>');
  }

  // The plain text in reading order and the step at which each word ends.
  function reading(){
    const {sheet,key,order,text}=PAPERS[6];
    const plain=order.map(i=>key[sheet[i]]).join(''),ends=new Set();
    let n=0;
    for(const word of text.split(' ')){n+=word.replace(/[^A-Z]/gi,'').length;ends.add(n)}
    return {plain,ends};
  }
  // Items are [letter, step or -1 for an extra letter, marked]. A space follows the last letter
  // of each word. Neighboring marked letters share one highlight.
  function show(items,ends){
    let html='',open=false;
    items.forEach(([ch,k,hit],i)=>{
      if(hit!==open){html+=hit?'<mark>':'</mark>';open=hit}
      html+=ch;
      if(k>=0&&ends.has(k+1)&&i<items.length-1){
        if(open){html+='</mark>';open=false}
        html+=' ';
      }
    });
    return html+(open?'</mark>':'');
  }
  // Row 15 when its last symbol goes back to column `col` (17 leaves it where it was written).
  // The solution reads columns 1–3 as written, the end symbol in column 4 and the written 4–16 in 5–17.
  // Returns the letter read at step k, or null where the step is not in row 15.
  function rowFifteen(col){
    const {sheet,key,order,cols}=PAPERS[6],first=14*cols;
    return k=>{
      const i=order[k];
      if(i<first||i>=first+cols)return null;
      const w=i-first,x=w<3?w:w===cols-1?3:w+1;
      return key[sheet[x<col-1?first+x:x===col-1?first+cols-1:first+x-1]];
    };
  }
  // Two stretches that pass row 15: WHERE EVERYONE ELSE HAS (letters 198–217) and SO THEY ARE (246–254),
  // where letter 249 reads the end symbol. Every column but 4 breaks THEY. Neither stretch is about death.
  // Marked letters are the ones that differ from the solution when the symbol sits in column `mark`.
  function shiftLetters(col,mark=col){
    const {plain,ends}=reading(),read=rowFifteen(col),test=rowFifteen(mark);
    // Each stretch stays on one line, and the ellipsis stays with the first.
    return [['WHEREEVERYONEELSEHAS',20,' …'],['SOTHEYARE',9,'']].map(([w,n,gap])=>{
      const a=plain.indexOf(w);
      return '<span class="fixRun">'+show(Array.from({length:n},(_,j)=>{const k=a+j;return [read(k)??plain[k],k,(test(k)??plain[k])!==plain[k]]}),ends)+gap+'</span>';
    }).join(' ');
  }
  // The second section's diagonal walked again, this time also stepping on the six row-10 symbols
  // at the right end. Each of the six adds one letter (step -1). They come every nine letters.
  // The fourth item is the cell of an extra letter, the fifth the step it follows.
  function walkSaved(){
    const {sheet,key,cols}=PAPERS[6],{plain}=reading(),path=[];
    let j=153;
    for(let s=0;s<153;s++){
      const local=(s%9)*cols+(2*s)%cols;
      path.push(local>=11&&local<cols?[key[sheet[153+local]],-1,true,153+local,j-1]:[plain[j],j++,false]);
    }
    return path;
  }
  // The reading as it stands before an exception is fixed (table.js shows it in the running text and on the
  // paper until the fix is found). shift: the cell read at step k with row 15 as written, or null outside
  // row 15. reversed: the cell read at step k with the last two rows taken diagonally, or null before them.
  function rawCell(kind,k){
    const {order,cols}=PAPERS[6];
    if(kind==='shift'){
      const first=14*cols,i=order[k];
      if(i<first||i>=first+cols)return null;
      const w=i-first;
      return first+(w<3?w:w===cols-1?3:w+1);
    }
    // Rows 1-18 hold 306 cells, so the last section starts at step 306 as well as at cell 306.
    const base=18*cols,s=k-base;
    return s<0?null:base+(s%2)*cols+(2*s)%cols;
  }
  // saved: the second section with the six row-10 symbols on the diagonal. Regular steps keep their number;
  // each extra letter gives its cell, its letter and the step after which it is read.
  const savedPath=()=>walkSaved().map(([letter,k,extra,cell,after])=>extra?{k:-1,cell,letter,after}:{k});
  // I AM NOT AFRAID BECAUSE has no misspelling, so the reading without the six is plain English.
  function savedLetters(on){
    const {plain,ends}=reading(),phrase='IAMNOTAFRAIDBECAUSE',a=plain.indexOf(phrase),b=a+phrase.length;
    if(!on)return show(Array.from({length:phrase.length},(_,i)=>[plain[a+i],a+i,false]),ends);
    const path=walkSaved(),from=path.findIndex(x=>x[1]===a),to=path.findIndex(x=>x[1]===b-1);
    return show(path.slice(from,to+1),ends);
  }
  // Shown with middle dots, read aloud with commas (V3-23: "L · I · F · E · I · S" was read with its dots).
  const extraLetters=t=>{
    const letters=walkSaved().filter(x=>x[1]<0).map(x=>x[0]);
    return '<span class="fixLetters" aria-hidden="true">'+letters.join(t('・',' · '))+'</span><span class="sr">'+letters.join(t('、',', '))+'</span>';
  };
  // The stretch of the last section shown at letter 307: LIFE WILL BE AN EASY ONE IN PARADICE, 29 letters, which hold
  // all six backward words (EFIL, EB, NA, ENO, NI, ECIDARAP) and no word of death or violence. Only DEATH is left out.
  const lastStretch='LIFEWILLBEANEASYONEINPARADICE';
  // The last section, rows 19 and 20: read diagonally like the others, or straight across, and each
  // backward word from the right or not. back reorders as the solution does (the order of the data).
  // Read diagonally, each letter that differs is marked. Read across, the six backward words are marked whole (H27,
  // rB-R5: ENO and ONE share their N, which a mark letter by letter left out): they are what the button reads again.
  function lastLetters(way,back){
    const {sheet,key,order,cols}=PAPERS[6],{plain,ends}=reading(),base=18*cols,size=2*cols;
    const seq=Array.from({length:size},(_,s)=>way==='diag'?base+(s%2)*cols+(2*s)%cols:base+s);
    const a=plain.lastIndexOf(lastStretch),whole=way==='across'&&!back?backwardSteps():null;
    return show(Array.from({length:lastStretch.length},(_,j)=>{
      const k=a+j,s=k-base,ch=key[sheet[back?seq[order[k]-base]:seq[s]]];
      return [ch,k,whole?whole.has(k):ch!==plain[k]];
    }),ends);
  }
  // The steps of the stretch shown at letter 307 that belong to a word written backward (EFIL, EB, NA, ENO, NI,
  // ECIDARAP): read straight across, the word is not the solved one.
  function backwardSteps(){
    const {sheet,key}=PAPERS[6],{plain,ends}=reading(),a=plain.lastIndexOf(lastStretch),out=new Set();
    let start=a;
    for(let k=a;k<a+lastStretch.length;k++){
      if(!ends.has(k+1)&&k<a+lastStretch.length-1)continue;
      const across=Array.from({length:k+1-start},(_,i)=>key[sheet[start+i]]).join('');
      if(across!==plain.slice(start,k+1))for(let x=start;x<=k;x++)out.add(x);
      start=k+1;
    }
    return out;
  }

  // The three fixes in the finale, each set beside the reading it repairs, once the player has found it.
  // Letters come from the paper itself: the row 15 slip left in place, the six row-10 symbols kept on
  // the diagonal, or the last rows read straight across. The summary mode shows the same short stretches:
  // none of them has a word of death or violence (WHERE EVERYONE ELSE HAS … SO THEY ARE, I AM NOT AFRAID
  // BECAUSE, LIFE WILL BE AN EASY ONE IN PARADICE), as letters 1–91 of the running text in table.js.
  function fix(kind,t){
    const {sheet}=PAPERS[6];
    // Hidden punctuation keeps the label and the reading apart when the pair is read aloud.
    const row=(label,html)=>'<div><dt>'+label+'<span class="sr">'+t('：',': ')+'</span></dt><dd class="type" lang="en">'+html+
      '<span class="sr">'+t('。','. ')+'</span></dd></div>';
    const before=t('直す前','Before'),after=t('直した後','After');
    if(kind==='shift'){
      const {cols}=PAPERS[6];
      return '<dl class="fixPair">'+row(before,shiftLetters(cols))+row(after,shiftLetters(4,cols))+'</dl>';
    }
    if(kind==='saved')return '<dl class="fixPair">'+row(before,savedLetters(true))+row(after,savedLetters(false))+
      row(t('余分な文字','Extra letters'),extraLetters(t))+'</dl>';
    // The last two rows are not rearranged, so step k reads cell k when taken straight across.
    // Backward words are how these rows were written, not a slip, so the labels name the two ways of reading.
    // The marked words are the ones read from the right.
    const {key}=PAPERS[6],{plain,ends}=reading(),a=plain.lastIndexOf(lastStretch),steps=Array.from({length:lastStretch.length},(_,i)=>a+i);
    const across=steps.map(k=>key[sheet[k]]),turned=new Set();
    let start=0;
    steps.forEach((k,i)=>{
      if(!ends.has(k+1)&&i<steps.length-1)return;
      if(across.slice(start,i+1).join('')!==plain.slice(steps[start],k+1))for(let x=start;x<=i;x++)turned.add(x);
      start=i+1;
    });
    return '<dl class="fixPair">'+row(t('横に読むと','As written'),show(steps.map((k,i)=>[across[i],k,turned.has(i)]),ends))+
      row(t('逆向きの語を右から読むと','Backward words flipped'),show(steps.map((k,i)=>[plain[k],k,turned.has(i)]),ends))+'</dl>';
  }

  // The player's own try at one of the three fixes (table.js keeps the state, as in fixes[249] and so on).
  // shift: {col} 1–17, where the end symbol of row 15 goes back. saved: {on}, the six row-10 symbols on the
  // diagonal or off it. reversed: {way:'diag'|'across', back}. Returns the line to show (the summary mode
  // shows it too, as in fix()), the status line, and whether the reading is English.
  // The words of the two stretches at letter 249 that read wrong with the end symbol back in column `col`, as they
  // read then (ESERYONE, ELHE, TREY), and those that read as English again compared with where it was written.
  // pairs keeps each broken word with the word it should be, so the status can name the letter that is off.
  function shiftWords(col){
    const {cols}=PAPERS[6],{plain,ends}=reading(),read=rowFifteen(col),written=rowFifteen(cols),out={broken:[],mended:[],pairs:[]};
    for(const [w,n] of [['WHEREEVERYONEELSEHAS',20],['SOTHEYARE',9]]){
      const a=plain.indexOf(w);
      for(let k=a,start=a;k<a+n;k++){
        if(!ends.has(k+1)&&k<a+n-1)continue;
        const right=plain.slice(start,k+1),at=f=>Array.from(right,(c,j)=>f(start+j)??c).join(''),now=at(read);
        if(now!==right){out.broken.push(now);out.pairs.push([now,right])}
        else if(at(written)!==right)out.mended.push(right);
        start=k+1;
      }
    }
    return out;
  }
  // A, B and C / A、B、C (two words: A と B).
  const list=(words,t)=>words.length<3?words.join(t(' と ',' and ')):words.slice(0,-1).join(t('、',', '))+t('、',' and ')+words.at(-1);
  function trial(kind,state,t){
    const line=(label,html)=>'<span class="fixLabel">'+label+'</span><span class="type" lang="en">'+html+'</span>';
    if(kind==='shift'){
      // The status names the words that read as English again and the ones still broken (G19), so moving the
      // symbol along shows which word is left to mend (THEY, read at letter 249).
      const c=state.col,ok=c===4,end=c===17,{broken,mended,pairs}=shiftWords(c),one=broken.length===1;
      // With only one word left broken (TREY, in every column but 4 from 15 down and 1-3), the status stays the same
      // from column to column, so it points to where that word's wrong letter is read: the ringed cell of row 15
      // (letter 249, read as written there). It names the cell's mark, not its column.
      const [now,right]=one&&mended.length?pairs[0]:[],off=now?[...now].findIndex((ch,j)=>ch!==right[j]):-1;
      const where=off>=0?t(now+' の '+now[off]+' は、15行目で丸を付けたマスから読んでいます。',' The '+now[off]+' of '+now+' is read from the circled cell in row 15.'):'';
      // ring: the status points to the ringed cell, so a narrow screen offers the way up to it (table.js fixSee).
      return {ok,ring:!!where,
        live:line(end?t('書かれたまま読むと','As written'):t(c+'列目に戻して読むと','Back in column '+c),shiftLetters(c)),
        status:ok?t('4列目に戻すと、英語が続きました。','Back in column 4, the English continues.'):
          end?t('書かれたままの位置です。'+list(broken,t)+' で、英語が崩れています。','This is where it was written. The English breaks at '+list(broken,t)+'.'):
          t(c+'列目に戻しても、まだ英語が崩れます。','Back in column '+c+', the English still breaks. ')+
          (mended.length?t(list(mended,t)+' は英語になりましたが、'+list(broken,t)+' は崩れたままです。',
            list(mended,t)+(mended.length===1?' now reads':' now read')+' as English, but '+list(broken,t)+(one?' is':' are')+' still broken.'):
            t(list(broken,t)+' は崩れたままです。',list(broken,t)+(one?' is':' are')+' still broken.'))+where};
    }
    if(kind==='saved'){
      const on=state.on;
      return {ok:!on,
        live:line(on?t('道に入れて読むと','On the path'):t('道からはずして読むと','Off the path'),savedLetters(on)),
        status:on?t('道に入れると、9文字ごとに余分な文字が混ざります。','On the path, an extra letter slips in every nine letters.'):
          t('道からはずすと、英語になりました。','Off the path, it reads as English.')};
    }
    // Only the six backward words turn round; WILL and EASY stay as they are. The labels say so. Flipping applies
    // to the rows read across only (table.js offers it there, G7), so the diagonal reading is always as it stands.
    const {way}=state,across=way==='across',back=across&&!!state.back,ok=back;
    return {ok,
      live:line(across?(back?t('横に読み、逆向きの語を右から読むと','Across, with the backward words flipped'):t('横に読むと','Across')):t('斜めに読むと','Diagonally'),lastLetters(way,back)),
      status:ok?t('横に読み、逆向きの語を右から読むと、英語になりました。','Reading across and flipping the backward words makes English.'):
        across?t('横に読むと、WILL や EASY は英語です。ほかの語はどうでしょう。','Reading across gives WILL and EASY, which are English. What about the other words?'):
        t('斜めに読むと、英語になりません。','Read diagonally, the letters do not make English.')};
  }
  // Two hints for each fix. The second one gives the move.
  function fixHints(kind,t){
    return {
      // Where the broken letter comes from, as a way to find it on the paper: the T of TREY, then the next cell.
      shift:[t('TREY の T は、14行2列の記号です。斜めの道でその次に読むマス（下へ1行、右へ2列）の記号が、崩れた R です。15行目の何列目でしょう。',
        'The T of TREY is the symbol in row 14, column 2. The symbol in the next cell on the diagonal (one row down, two columns right) is the broken R. Which column of row 15 is it in?'),
        t('4列目です。つまみを4に合わせよう。','Column 4. Set the slider to 4.')],
      saved:[t('余分な文字は、どれも枠の中の6字から来ています。','Every extra letter comes from the six framed symbols.'),
        t('「道からはずす」を押そう。','Press “Off the path.”')],
      // The flip button shows only while the rows are read across, so the second hint says to read across first. Its
      // name does not say the way (H27): the hint does.
      reversed:[t('最後の区画は2行しかありません。斜めをやめて、横に読んでみよう。','The last section is only two rows high. Try reading straight across.'),
        t('EFIL は、LIFE を右から書いた形です。横に読んでから「印の付いた語を読み直す」を押すと、印の付いた語を右から読めます。','EFIL is LIFE written from the right. Read straight across, then press “Read the marked words again” to read each marked word from the right.')]
    }[kind];
  }

  // The first block read with another height. Only 9 rows keep the English going to the end of the block.
  // Returns the first 17 letters (I HOPE YOU ARE HAVING when right) and how many letters read as English.
  // Every letter from the first break on is marked, so the mark and "breaks at letter n" agree.
  function heights(h,t){
    const {sheet,key,cols}=PAPERS[6],{plain,ends}=reading();
    const at=n=>key[sheet[(n%h)*cols+(2*n)%cols]];
    let good=0;
    while(good<153&&at(good)===plain[good])good++;
    // The first 17 letters of the section, like a trial reading at a gap: "…" after them (hidden from speech).
    return {good,
      live:'<span class="fixLabel">'+t('高さ'+h+'行で読むと','With '+h+' rows')+'</span><span class="type" lang="en">'+
        show(Array.from({length:17},(_,k)=>[at(k),k,k>=good]),ends)+'<i class="more" aria-hidden="true">…</i></span>',
      status:good===153?t('高さ9行なら、最初の区画の153文字が最後まで英語になります。','With 9 rows, all 153 letters of the first section read as English.'):
        t('高さ'+h+'行では、'+(good+1)+'文字目から英語が崩れます。','With '+h+' rows, the English breaks at letter '+(good+1)+'.')+chance(h,good,t)};
  }
  // A word of the letter that turns up whole after the break, in a word's place (H6, K6: TRYING at 10 rows, marked with
  // the rest from the break on, looked like a mistake). It is said to be a word that does not belong there.
  function chance(h,good,t){
    const {sheet,key,cols,text}=PAPERS[6],{ends}=reading(),known=new Set(text.toUpperCase().split(/[^A-Z]+/));
    const at=n=>key[sheet[(n%h)*cols+(2*n)%cols]];
    let start=0,first='',found='';
    for(let k=0;k<17;k++){
      if(!ends.has(k+1))continue;
      const word=Array.from({length:k+1-start},(_,i)=>at(start+i)).join('');
      if(k>=good&&!first)first=word;
      else if(start>good&&!found&&known.has(word))found=word;
      start=k+1;
    }
    return found?t(found+' は英単語ですが、その前の '+first+' で英語が崩れているので、ここに入る語ではありません。',' '+found+' is an English word, but the English has already broken at '+first+', so it is not the word that belongs here.'):'';
  }

  // Hold the key and the diagonal fixed. Change only where the path goes after row 9:
  // limit 9 wraps inside the block, 20 goes down the whole paper as in practice.
  function foldText(limit){
    const {sheet,key,cols}=PAPERS[6];
    const at=n=>key[sheet[(n%limit)*cols+(2*n)%cols]];
    const head=Array.from({length:9},(_,i)=>at(i)).join('');
    const extra=at(9)+at(10);
    const phrase=head.slice(0,1)+' '+head.slice(1,5)+' '+head.slice(5,8)+' '+head[8];
    // Only the first eleven letters of a longer reading: "…" after them, as after the other partial readings on the
    // desk (table.js ellipsis; the owner, 12/21). Hidden from speech, which hears the letters only.
    return phrase+'<mark>'+extra+'</mark><i class="more" aria-hidden="true">…</i>';
  }
  function turnReading(limit,t){
    const path=limit===9?t('9行17列 → 1行2列 → 2行4列','Row 9, col 17 → row 1, col 2 → row 2, col 4'):
      t('9行17列 → 10行2列 → 11行4列','Row 9, col 17 → row 10, col 2 → row 11, col 4');
    const {sheet,key,cols}=PAPERS[6];
    const pairs=[8,9,10].map(i=>{
      const sign=sheet[(i%limit)*cols+(2*i)%cols];
      return '<span>'+Ink.icon(sign)+' → '+key[sign]+'</span>';
    }).join('');
    return wrapDiagram(limit)+'<p>'+path+'</p><div class="foldKey">'+pairs+'</div>'+
      '<p class="type" lang="en">'+foldText(limit)+'</p>'+
      // The task line above the buttons asks for the comparison, so the result only says what it reads.
      '<p>'+(limit===9?t('1行目に戻ると、A に RE が続いて ARE になります。','Going back to row 1, A is followed by RE, making ARE.'):
      t('下へ進むと、A の次も A、その次は U です。','Going down, A is followed by another A, then U.'))+'</p>';
  }
  return {start,words,notes,fix,trial,fixHints,heights,turnReading,foldText,wrapDiagram,rawCell,savedPath};
})();

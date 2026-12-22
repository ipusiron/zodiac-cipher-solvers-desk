/* Day140 keepsake. Standalone classic script or paste before desk initialization. */
;(function (root) {
  'use strict';
  const W = 1200, H = 1500, file = 'solvers-desk-keepsake.png';
  const letters = ['Z408','Z340','Z13','Z32'];
  const serif = 'Georgia, "Times New Roman", "Yu Mincho", "Hiragino Mincho ProN", serif';
  const sans = '"Segoe UI", "Yu Gothic", "Hiragino Kaku Gothic ProN", sans-serif';
  const pen = '"Segoe Print", "Bradley Hand", "Yu Mincho", Georgia, serif';
  const mono = '"Courier New", "Yu Gothic", monospace';
  const ink = '#183b3b', teal = '#10544e', sepia = '#674624', brass = '#a77835', red = '#9d3f29';
  const strings = {
    ja: {
      open:'記念の一枚を作る',
      detail:'上の「解読記録を画像で保存」には、日付や番号付きヒントの利用記録も入ります。',
      read:'内容を文字で確認', sign:'署名（任意・20文字まで）',
      note:'画像に入る署名です。空欄なら「あなた」と表示します。本名や連絡先は不要です。',
      privacy:'署名を変えても、机に向かう人の名前は変わりません。閉じると署名の変更と選択は消えます。',
      dates:'調査の日付を入れる', time:'机を開いていた時間を入れる', absent:'記録なし',
      save:'このカードをPNGで保存', success:'画像を作成しました。',
      failed:'画像を作れませんでした。記録はこの画面で読めます。',
      hold:'保存されないときは、見本の画像を長押しするか、右クリックして保存してください。',
      manual:'見本の画像を長押しするか、右クリックして保存してください。',
      preview:'記念カードの見本。内容は下のボタンで文字でも確認できます。',
      title:'ゾディアック暗号解読机', subtitle:'ある夜の調査記録', reviewed:'調査済',
      counts:['事件の手紙を開いた数','調査済みの印','練習を終えた数','別の手紙（追加練習）を読んだ数'],
      lower:'確認できた開封数', facts:['調査開始','最終章を終えた日','机を開いていた時間'],
      who:'調査した人', you:'あなた', guide:'案内', name:'ミジンコ', close:'夜が明けても、問いは残る。',
      long:'署名を20文字以内にしてください。', line:'署名は改行せず、1行で入力してください。',
      control:'署名から制御文字を外してください。', bidi:'署名から文字の方向を変える制御文字を外してください。',
      invisible:'見える文字を入力するか、署名を空欄にしてください。',
      fit:'署名を短くするか、表示できない文字を外してください。',
      invalid:'署名を確認してください。', stamped:'調査済みの印を更新しました。'
    },
    en: {
      open:'Make a keepsake',
      detail:'The separate “Save record as PNG” above also includes dates and the numbered hints you opened.',
      read:'Read the card as text', sign:'Signature (optional, up to 20 characters)',
      note:'This signature goes on the image. Leave it blank for “You”. No real name or contact details needed.',
      privacy:'Edits here won’t change your desk name. Closing the card discards edits and selections.',
      dates:'Include dates', time:'Include time at the desk', absent:'Not recorded',
      save:'Save this card as a PNG', success:'Your image is ready.',
      failed:'Couldn’t create the image. Your record is still here.',
      hold:'If the download did not start, touch and hold or right-click the preview to save it.',
      manual:'Touch and hold or right-click the preview to save the image.',
      preview:'Keepsake preview. Use the button below to read the card as text.',
      title:'Zodiac Cipher Solver’s Desk', subtitle:'A night at the desk', reviewed:'Reviewed',
      counts:['Case letters opened','Review stamps','Practice letters finished','Extra practice letters finished'],
      lower:'Case letters opened', facts:['Started','Finale completed','Time at the desk'],
      who:'Investigator', you:'You', guide:'Guide', name:'Daphnia', close:'Dawn breaks. Questions remain.',
      long:'Use up to 20 characters.', line:'Keep your signature on one line.',
      control:'Remove control characters from your signature.', bidi:'Remove bidirectional controls from your signature.',
      invisible:'Enter visible characters or leave the signature blank.',
      fit:'Shorten your signature or remove unsupported characters.',
      invalid:'Check your signature.', stamped:'Review stamps updated.'
    }
  };

  // Do not give an exporter a reference to the main save, hint log or history.
  function unique(list, allowed) {
    return allowed.filter(id=>Array.isArray(list) && list.includes(id));
  }
  function date(s) {
    if (typeof s !== 'string' || !/^[0-9]{4}-[0-9]{2}-[0-9]{2}$/.test(s)) return null;
    const [y,m,d]=s.split('-').map(Number);
    const leap=y%4===0 && (y%100!==0 || y%400===0);
    return y>0 && d>0 && d<=[0,31,leap?29:28,31,30,31,30,31,31,30,31,30,31][m] ? s : null;
  }
  function capture(record, lang='ja') {
    const s=record.snapshot();
    if (s.stale) return null;
    const unknown=key=>!Array.isArray(s.unknown) || s.unknown.includes(key);
    const opened=unique(s.opened,[0,1,2,3]).length;
    const partial=opened<4 && (unknown('opened') || !Array.isArray(s.opened));
    const start=unknown('started') ? null : date(s.started), finish=date(s.finale);
    // DeskRecord.card owns rounding and translation. Read once per opening.
    const time=!unknown('seconds') && Number.isFinite(s.seconds) && s.seconds>=0
      ? record.card({lang,time:true}).time : null;
    return {lang, opened:partial && !opened ? null : opened,partial,
      stamps:unique(s.stamps,[0,1,2,3]),practices:unique(s.practices,[4,1,2,5]).length,
      posts:unique(s.posts,[0,1,2]).length, started:start && (!finish || start<=finish) ? start : null,
      finale:finish, time:typeof time==='string' && time ? time : null};
  }

  function validate(value,lang='ja') {
    const s=String(value??'');
    // Check first. trim() would otherwise silently swallow newlines, tabs or a BOM.
    if (/[\r\n\u0085\u2028\u2029]/u.test(s)) return {error:'line'};
    if (/\p{Cc}/u.test(s)) return {error:'control'};
    if (/\p{Bidi_Control}/u.test(s)) return {error:'bidi'};
    if (/^\p{Zs}*$/u.test(s)) return {text:strings[lang].you,parts:[strings[lang].you]};
    const text=s.trim();
    if (!/[^\p{Default_Ignorable_Code_Point}\p{M}\p{Cf}\p{Zs}\u2800]/u.test(text)) return {error:'invisible'};
    if (/[\p{Cs}\uFFFD\uFFFE\uFFFF]/u.test(text)) return {error:'fit'};
    const parts=[];
    if (typeof Intl.Segmenter==='function') {
      for (const {segment} of new Intl.Segmenter(lang,{granularity:'grapheme'}).segment(text)) {
        parts.push(segment);
        if (parts.length>20) return {error:'long'};
      }
    } else {
      // No speculative breaks in complex clusters on old engines.
      if (!/^[\x20-\x7E\u3041-\u3096\u30A1-\u30FA\u30FC\u4E00-\u9FFF]+$/u.test(text)) return {error:'fit'};
      if (text.length>20) return {error:'long'};
      parts.push(...text);
    }
    return {text,parts};
  }

  function content(data,{dates=false,time=false,guide=true,signature=''}={}) {
    const {lang}=data, t=strings[lang], en=lang==='en';
    const sign=validate(signature,lang), counts=[], facts=[];
    if (data.opened!==null) {
      const n=String(data.opened);
      counts.push(data.partial ? [t.lower,en?'At least '+n:n+'通以上'] : [t.counts[0],en?n:n+'通']);
    }
    [data.stamps.length,data.practices,data.posts].forEach((n,i)=>{
      counts.push([t.counts[i+1],String(n)+(en?'':i===0?'個':'通')]);
    });
    if (dates && data.started) facts.push([t.facts[0],data.started.replaceAll('-','.')]);
    if (dates && data.finale) facts.push([t.facts[1],data.finale.replaceAll('-','.')]);
    if (time && data.time) facts.push([t.facts[2],data.time]);
    return {lang,sign,counts,facts,guide,mail:letters.map((code,i)=>[code,data.stamps.includes(i)?t.reviewed:''])};
  }
  function asText(model) {
    const t=strings[model.lang];
    const rows=arr=>arr.map(pair=>pair.filter(Boolean).join('　'));
    return [t.title,t.subtitle,...rows(model.mail),...rows(model.counts),...rows(model.facts),
      t.who+'　'+(model.sign.error?t.invalid:model.sign.text),
      ...(model.guide?[t.guide+'　'+t.name]:[]),t.close].join('\n');
  }

  // Use measured ink as well as advances. Italic swashes and stacked marks
  // can extend beyond measureText().width.
  function metrics(ctx,text,font) {
    ctx.font=font;
    ctx.textAlign='left';
    ctx.textBaseline='alphabetic';
    const m=ctx.measureText(text);
    const l=Math.max(0,m.actualBoundingBoxLeft||0),r=Math.max(m.width,m.actualBoundingBoxRight||0);
    return {width:l+r,offset:l,ascent:m.actualBoundingBoxAscent,descent:m.actualBoundingBoxDescent};
  }
  function signatureFit(ctx,sign,max) {
    if (sign.error) return null;
    const fits=(text,size)=>{
      const m=metrics(ctx,text,size+'px '+pen);
      return m.width>0 && m.width<=max && (m.ascent??size*.8)+(m.descent??size*.2)<=50;
    };
    for (let size=48;size>=36;size--) if (fits(sign.text,size)) return {size,lines:[sign.text]};
    const cuts=sign.parts.map((_,i)=>i).slice(1)
      .sort((a,b)=>Math.abs(2*a-sign.parts.length)-Math.abs(2*b-sign.parts.length));
    for (const i of cuts) {
      const pair=[sign.parts.slice(0,i).join(''),sign.parts.slice(i).join('')];
      if (pair.every(line=>fits(line,36))) return {size:36,lines:pair};
    }
    return null;
  }

  // A blank player name stays blank. Each view supplies its own localized fallback.
  function validateName(value,lang='ja') {
    const input=String(value??'');
    const sign=validate(input,lang);
    if (sign.error) return sign;
    if (!input.trim()) return {text:''};
    let ctx;
    try {ctx=root.document?.createElement('canvas').getContext('2d');}
    catch { /* Without a canvas only the character checks are available. */ }
    if (ctx && !signatureFit(ctx,sign,600)) return {error:'fit'};
    return {text:sign.text};
  }

  function layout(model) {
    const counts=model.counts.length*75;
    const facts=model.facts.length ? 20+model.facts.length*80 : 0;
    const top=(H-220-260-counts-facts-180-120)/2;
    const sign=top+480+counts+facts;
    return {title:top,mail:top+220,counts:top+480,facts:top+480+counts,sign,closing:sign+180,bottom:sign+300};
  }
  function draw(canvas,model) {
    canvas.width=W;
    canvas.height=H;
    const ctx=canvas.getContext('2d');
    if (!ctx) throw Error('canvas');
    const t=strings[model.lang], y=layout(model);
    const split=signatureFit(ctx,model.sign,model.guide?600:930);
    if (!split) return false;
    function path(points,color,width=1,fill=null) {
      ctx.beginPath();
      points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));
      if (fill) {ctx.closePath();ctx.fillStyle=fill;ctx.fill();}
      if (color) {ctx.lineWidth=width;ctx.strokeStyle=color;ctx.stroke();}
    }
    function rule(x,x2,y,color=brass,width=1.6) {path([[x,y],[x2,y]],color,width);}
    function circle(x,y,r,color,width,fill) {
      ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);
      if (fill) {ctx.fillStyle=fill;ctx.fill();}
      if (color) {ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke();}
    }
    function text(value,x,mid,size,family=serif,color=ink,weight=400,align='center') {
      const m=metrics(ctx,value,weight+' '+size+'px '+family);
      const left=align==='left'?x:align==='right'?x-m.width:x-m.width/2;
      ctx.fillStyle=color;
      ctx.fillText(value,left+m.offset,mid+((m.ascent??size*.8)-(m.descent??size*.2))/2);
    }
    function linear(x,y,u,v,stops) {
      const paint=ctx.createLinearGradient(x,y,u,v);
      for (const [at,color] of stops) paint.addColorStop(at,color);
      return paint;
    }
    function paper() {
      ctx.fillStyle=linear(0,0,W,H,[[0,'#e4c897'],[.21,'#ffefc9'],[.47,'#fff4d9'],[.81,'#f3e3bd'],[1,'#e7c99b']]);
      ctx.fillRect(0,0,W,H);
      ctx.fillStyle=linear(0,0,1100,650,[[0,'#9e652012'],[.28,'#b185440d'],[.285,'#fffce952'],
        [.57,'#fffce920'],[.585,'#9e65200a'],[.66,'#9e65200a'],[.665,'#fffcf22a'],[1,'#fff7de00']]);
      ctx.fillRect(0,0,W,H);
      // Fixed grain, independent of time, signature and platform.
      let seed=140;
      const rand=()=>{seed=seed*16807%2147483647;return seed/2147483647;};
      ctx.fillStyle='#88582e18';
      for (let i=0;i<6000;i++) ctx.fillRect(rand()*W,rand()*H,1+rand()*2,1);
    }
    function compass(cx,cy) {
      ctx.save();ctx.translate(cx,cy);
      circle(0,0,31,brass,2.3);circle(0,0,26,brass,1);
      for (let i=0;i<8;i++) {
        const r=i%2?26:39;
        path([[-5,0],[0,-r],[5,0]],sepia,1,'#cc9839');
        path([[0,0],[0,-r],[5,0]],null,0,teal);
        ctx.rotate(Math.PI/4);
      }
      circle(0,0,5,sepia,1,'#ffebae');ctx.restore();
      rule(112,cx-55,cy);rule(cx+55,1088,cy);
      for (const x of [108,1092]) path([[x-6,cy],[x,cy-6],[x+6,cy],[x,cy+6]],null,0,brass);
    }
    function mail(cx,cy,[code,badge],i) {
      ctx.save();ctx.translate(cx,cy);
      const edge='#886237';
      ctx.fillStyle='#72401f29';ctx.fillRect(-103,-60,218,146);
      ctx.fillStyle='#e4c892';ctx.fillRect(-110,-62,220,142);
      ctx.fillStyle=linear(0,-70,0,70,[[0,'#fbe4b0'],[1,'#d1a15e']]);
      ctx.fillRect(-110,-70,220,142);
      ctx.strokeStyle=edge;ctx.lineWidth=2.2;ctx.strokeRect(-110,-70,220,142);
      path([[-110,72],[-5,-17],[110,72]],edge,1.6,'#f6ddab');
      path([[-110,-70],[0,13],[110,-70]],null,0,'#74431936');
      path([[-110,-70],[0,7],[110,-70]],edge,2,'#ffecc1');
      path([[-92,-66],[0,1],[92,-66]],brass,1.2);
      // A small coast vignette in the corner of each copy. No player dates.
      const sea=['#356263','#8e533b','#52677c','#75612d'][i];
      ctx.fillStyle='#fff5d3';ctx.fillRect(53,-62,47,51);
      ctx.fillStyle=sea;ctx.fillRect(57,-58,39,43);
      circle(84,-46,6,null,0,'#f7cf79');
      path([[58,-24],[67,-39],[78,-29],[86,-34],[95,-24]],null,0,'#f5e9c9');
      rule(62,91,-20,'#f5e9c9',1.5);
      for (const x of [-1,0,1]) rule(-88,-48,-40+x*7,'#916a3f',1.5);
      circle(0,3,12,'#6c462a',2,'#bd833d');circle(0,3,7,'#f9d790',1.4,teal);
      text(code,0,42,37,mono,ink,700);
      if (badge) {
        ctx.save();ctx.translate(0,132);ctx.rotate((i%2?1:-1)*.046);
        ctx.strokeStyle=red;ctx.lineWidth=3.2;ctx.strokeRect(-101,-31,202,62);
        ctx.lineWidth=1;ctx.strokeRect(-96,-26,192,52);
        text(badge,0,0,36,serif,red,700);
        ctx.restore();
      }
      ctx.restore();
    }
    function sigil(x,y) {
      ctx.save();ctx.translate(x,y);ctx.rotate(-.17);
      circle(0,0,39,'#a47714',2.4,'#ffdd672b');
      circle(0,0,34,'#cb8c16',1.5);
      for (let i=0;i<2;i++) {
        path([[0,-32],[28,16],[-28,16],[0,-32]],'#b4790b',2.4);
        ctx.rotate(Math.PI);
      }
      for (let i=0;i<6;i++) {circle(0,-39,3.2,null,0,'#b17a12');ctx.rotate(Math.PI/3);}
      circle(0,0,6,brass,1.5,'#ffda68');ctx.restore();
    }
    function nibLine(left,right,y) {
      ctx.fillStyle=ink;ctx.beginPath();ctx.moveTo(left,y);
      ctx.bezierCurveTo(left+60,y+6,right-70,y-5,right,y-2);
      ctx.bezierCurveTo(right-60,y+2,left+15,y+7,left,y);
      ctx.fill();
      path([[right-5,y-2],[right+4,y-8],[right+10,y-8],[right+7,y-3]],null,0,ink);
    }
    function row([label,value],cy,number) {
      text(label,124,cy,36,sans,ink,500,'left');
      const isDate=/^\d{4}\./.test(value);
      text(value,1076,cy,number?42:36,isDate||number?mono:sans,teal,700,'right');
      rule(124,1076,cy+32,'#94653365',1.3);
    }

    paper();
    compass(600,y.title+42);
    text(t.title,600,y.title+126,62,serif,ink,700);
    text(t.subtitle,600,y.title+193,40,serif,sepia);
    model.mail.forEach((entry,i)=>mail(213+i*258,y.mail+92,entry,i));
    model.counts.forEach((pair,i)=>row(pair,y.counts+36+i*75,true));
    model.facts.forEach((pair,i)=>row(pair,y.facts+54+i*80,false));
    const cx=model.guide?412:600;
    text(t.who,cx,y.sign+28,36,sans,sepia);
    split.lines.forEach((line,i)=>text(line,cx,y.sign+104+(split.lines.length===1?0:i*56-28),split.size,pen,teal));
    nibLine(112,model.guide?712:1088,y.sign+161);
    if (model.guide) {
      text(t.guide,930,y.sign+28,36,sans,sepia);
      sigil(811,y.sign+103);
      text(t.name,970,y.sign+105,41,pen,teal,600);
      nibLine(768,1088,y.sign+161);
    }
    text(t.close,600,y.closing+70,42,serif,ink,600);
    return true;
  }

  let serial=0;
  function mount(host,{record,lang='ja',guide=true,manual=false,playerName=''}={}) {
    const doc=host.ownerDocument, win=doc.defaultView, t=strings[lang];
    const prefix='dk-'+(++serial)+'-';
    function add(parent,tag,key,value) {
      const el=doc.createElement(tag);
      el.className='dk-'+key;
      el.id=prefix+key;
      if (value!==undefined) el.textContent=value;
      parent.append(el);
      return el;
    }
    function button(parent,key,label) {
      const b=add(parent,'button',key,label);
      b.type='button';
      return b;
    }
    function disclosure(b,area,show) {
      b.setAttribute('aria-expanded',String(show));
      b.setAttribute('aria-controls',area.id);
      area.hidden=!show;
    }
    const wrap=add(host,'div','card');
    wrap.lang=lang;
    const toggle=button(wrap,'toggle',t.open);
    const body=add(wrap,'div','body');
    disclosure(toggle,body,false);
    const label=add(body,'label','label',t.sign);
    // A single-row textarea preserves pasted newlines so they can be rejected.
    const field=add(body,'textarea','sign');
    label.htmlFor=field.id;
    field.rows=1;
    field.dir='auto';
    field.autocomplete='off';
    field.spellcheck=false;
    field.setAttribute('autocorrect','off');
    field.setAttribute('autocapitalize','off');
    const note=add(body,'p','note',t.note+' '+t.privacy);
    const error=add(body,'p','error');
    error.setAttribute('role','alert');
    field.setAttribute('aria-describedby',note.id+' '+error.id);
    const frame=add(body,'div','frame');
    const canvas=add(frame,'canvas','canvas');
    canvas.setAttribute('role','img');
    canvas.setAttribute('aria-label',t.preview);
    const png=add(frame,'img','png');
    png.alt=t.preview;
    png.hidden=true;
    const placeholder=add(frame,'p','placeholder');
    const read=button(body,'read',t.read);
    const transcript=add(body,'div','text');
    disclosure(read,transcript,false);
    add(body,'p','detail',t.detail);
    const missing=add(body,'p','missing');
    function choice(key) {
      const line=add(body,'label',key+'-line');
      const check=add(line,'input',key);
      check.type='checkbox';
      check.autocomplete='off';
      add(line,'span',key+'-label',t[key]);
      line.htmlFor=check.id;
      return check;
    }
    const dates=choice('dates'), time=choice('time');
    const save=button(body,'save',t.save);
    const status=add(body,'p','status');
    status.setAttribute('role','status');
    status.setAttribute('aria-atomic','true');
    let data=null, composing=false, disposed=false, epoch=0, objectURL=null;
    let busy=false, drawn=false, last=null, initialName='';
    function tell(node,msg) {
      if (node.textContent!==msg) node.textContent=msg;
    }
    function lock() {
      save.disabled=composing || !data || !!error.textContent;
      save.setAttribute('aria-disabled',String(save.disabled||busy));
      save.setAttribute('aria-busy',String(busy));
    }
    function invalidate() {
      epoch++;
      busy=false;
      drawn=false;
      last=null;
      png.hidden=true;
      png.onerror=null;
      png.removeAttribute('src');
      if (objectURL) win.URL.revokeObjectURL(objectURL);
      objectURL=null;
      tell(status,'');
    }
    function erase() {
      invalidate();
      data=null;
      composing=false;
      initialName=field.value='';
      field.setAttribute('aria-invalid','false');
      dates.checked=time.checked=false;
      tell(missing,'');tell(error,'');tell(placeholder,'');tell(transcript,'');
      disclosure(read,transcript,false);
      canvas.width=canvas.height=0;
      lock();
    }
    function close() {
      disclosure(toggle,body,false);
      erase();
    }
    function showMissing() {
      const info=[];
      if (data.opened===null) info.push(t.counts[0]);
      if (!data.started) info.push(t.facts[0]);
      if (!data.finale) info.push(t.facts[1]);
      if (!data.time) info.push(t.facts[2]);
      missing.hidden=!info.length;
      tell(missing,info.length?t.absent+' — '+info.join(lang==='ja'?'、':', '):'');
      dates.disabled=!data.started && !data.finale;
      time.disabled=!data.time;
      for (const box of [dates,time]) {
        if (box.disabled) box.setAttribute('aria-describedby',missing.id);
        else box.removeAttribute('aria-describedby');
      }
    }
    function render(force=false) {
      if (!data || composing || disposed) return;
      if (!force && last && last.input===field.value && last.dates===dates.checked && last.time===time.checked) return;
      invalidate();
      last={input:field.value,dates:dates.checked,time:time.checked};
      const model=content(data,{signature:field.value,dates:dates.checked,time:time.checked,guide});
      if (!model.sign.error) {
        try {
          drawn=draw(canvas,model);
          if (!drawn) model.sign={error:'fit'};
        } catch { drawn=false; }
      }
      const reason=model.sign.error?t[model.sign.error]:'';
      if (!drawn) canvas.width=canvas.height=0;
      canvas.hidden=!drawn;
      placeholder.hidden=drawn;
      tell(placeholder,drawn?'':reason?t.invalid:t.failed);
      tell(error,reason);
      field.setAttribute('aria-invalid',String(!!reason));
      tell(transcript,asText(model));
      if (!drawn && !reason) tell(status,t.failed);
      lock();
    }
    // Track settings changes until the player edits this card's signature.
    function syncName() {
      if (composing || field.value!==initialName) return false;
      const name=typeof playerName==='function'?playerName():playerName;
      const next=typeof name==='string'?name:'';
      if (next===initialName) return false;
      initialName=field.value=next;
      return true;
    }
    function open() {
      if (disposed || data) return;
      erase();
      data=capture(record,lang);
      if (!data) return;
      syncName();
      disclosure(toggle,body,true);
      showMissing();
      render();
    }
    function refresh(next={}) {
      const before=guide;
      if (typeof next.guide==='boolean') guide=next.guide;
      if (!data || disposed) return;
      const current=record.snapshot();
      if (current.stale) {close();return;}
      const stamps=unique(current.stamps,[0,1,2,3]);
      const changed=stamps.join(',')!==data.stamps.join(',');
      const renamed=syncName();
      if (!changed && before===guide && !renamed) return;
      data.stamps=stamps;
      render(true);
      if (changed && drawn && !composing) tell(status,t.stamped);
    }
    function savePNG() {
      if (!data || disposed || composing || busy) return;
      refresh();
      render(!drawn && !error.textContent);
      if (!data || !drawn || save.disabled) return;
      busy=true;
      lock();
      tell(status,'');
      const request=++epoch;
      function ready(blob) {
        if (!busy || request!==epoch || disposed || !data || body.hidden || !wrap.isConnected) return;
        if (last.input!==field.value || last.dates!==dates.checked || last.time!==time.checked) {
          render(true);
          return;
        }
        busy=false;
        lock();
        if (!blob || !blob.size || blob.type!=='image/png') {tell(status,t.failed);return;}
        let url;
        try {url=win.URL.createObjectURL(blob);}
        catch {tell(status,t.failed);return;}
        if (objectURL) win.URL.revokeObjectURL(objectURL);
        objectURL=url;
        // The same PNG also becomes the visible, long-pressable image. A
        // successful click cannot tell us whether the OS honored download.
        png.onerror=()=>{
          if (request!==epoch || objectURL!==url) return;
          png.hidden=true;
          canvas.hidden=false;
          png.onerror=null;
          png.removeAttribute('src');
          win.URL.revokeObjectURL(url);
          objectURL=null;
          tell(status,t.failed);
        };
        png.src=url;
        png.hidden=false;
        canvas.hidden=true;
        let direct=false;
        if (!manual) {
          const a=doc.createElement('a');
          if ('download' in a) {
            a.download=file;
            a.href=url;
            a.hidden=true;
            try {body.append(a);a.click();direct=true;}
            catch { /* The image remains available in place. */ }
            finally {a.remove();}
          }
        }
        if (request===epoch) tell(status,t.success+' '+(direct?t.hold:t.manual));
      }
      try {canvas.toBlob(ready,'image/png');}
      catch {ready(null);}
    }
    // Only scroll on expansion. Keep the trigger and its focus ring in view.
    function reveal(trigger,end) {
      const page=doc.documentElement;
      if (!page?.clientHeight) return;
      const inset=parseFloat(win.getComputedStyle(page).scrollPaddingTop)||0;
      const room=trigger.getBoundingClientRect().top-inset-8;
      const overflow=end.getBoundingClientRect().bottom+8-page.clientHeight;
      const shift=Math.min(room,overflow);
      if (shift>0) win.scrollBy(0,Math.ceil(shift));
    }
    toggle.onclick=()=>{
      if (!body.hidden) return close();
      open();
      if (!body.hidden) reveal(toggle,read);
    };
    read.onclick=()=>{
      disclosure(read,transcript,transcript.hidden);
      if (!transcript.hidden) reveal(read,transcript);
    };
    function beginComposition(){
      composing=true;
      invalidate();
      canvas.hidden=!canvas.width;
      tell(error,'');
      field.setAttribute('aria-invalid','false');
      lock();
    }
    function endComposition(){composing=false;render(true);}
    field.addEventListener('compositionstart',beginComposition);
    field.addEventListener('compositionend',endComposition);
    field.oninput=e=>{
      if (e.isComposing && !composing) beginComposition();
      if (!composing) render();
    };
    dates.onchange=time.onchange=()=>render();
    save.onclick=savePNG;
    const storage=()=>{if (data && record.snapshot().stale) close();};
    win.addEventListener('pagehide',close);
    win.addEventListener('storage',storage);
    function destroy() {
      if (disposed) return;
      close();
      disposed=true;
      win.removeEventListener('pagehide',close);
      win.removeEventListener('storage',storage);
      wrap.remove();
    }
    return {open,close,refresh,destroy};
  }

  const api=Object.freeze({mount,capture,content,validate,validateName,asText,layout,draw});
  if (typeof module!=='undefined' && module.exports) module.exports=api;
  else root.DeskKeepsake=api;
})(globalThis);

/* Offline keepsake. All progress and translated status strings come from the desk. */
(() => {
  'use strict';

  const serif = 'Georgia, "Times New Roman", "Yu Mincho", "Hiragino Mincho ProN", "Noto Serif CJK JP", serif';
  const sans = '"Segoe UI", "Yu Gothic", "Hiragino Kaku Gothic ProN", sans-serif';
  const type = '"Courier New", "Yu Gothic", monospace';
  const dark = '#193938', sepia = '#715132', red = '#963f2c', brass = '#9c7844';
  const stampInk = {green:'#155c51', red, amber:'#854810'};
  const W = 1500, left = 110, right = W - left;

  const TOKEN = /[A-Za-z0-9]+(?:[.:/'’-][A-Za-z0-9]+)*|./gu, CLOSING = /^[、。！？）」』，,.!?]/u;
  const LATIN = /[A-Za-z0-9]+(?:[.:/'’-][A-Za-z0-9]+)*/gu;
  // Japanese wraps between words where the browser can segment them (Intl.Segmenter: Chrome 87, Safari 14.1,
  // Firefox 125), so a word such as 英字 or 記号 is not split across two lines. Latin words, numbers and dates
  // stay whole as before. Without a segmenter, each other character is a piece of its own.
  const words = typeof Intl === 'object' && Intl.Segmenter ? new Intl.Segmenter('ja', {granularity: 'word'}) : null;
  // An opening bracket travels with the word after it, so a line never ends with one.
  function tokens(text) {
    let out = [];
    if (!words) out = text.match(TOKEN) || [];
    else {
      let at = 0;
      const rest = part => {for (const {segment} of words.segment(part)) out.push(segment)};
      for (const m of text.matchAll(LATIN)) {
        if (m.index > at) rest(text.slice(at, m.index));
        out.push(m[0]);
        at = m.index + m[0].length;
      }
      if (at < text.length) rest(text.slice(at));
    }
    return out.reduce((list, piece) => {
      if (list.length && /[（「『(]$/u.test(list.at(-1))) list[list.length - 1] += piece;
      else list.push(piece);
      return list;
    }, []);
  }
  // A last line of one to five characters moves back with a few words from the line above, so a word such as
  // だった is not split before its last character. The new break falls after a particle or punctuation,
  // before a bracket, or at a space. spaced: the old break fell at a space, which the two lines join with again
  // ("the THE slip (1/3)", not "slip(1/3)").
  function settle(ctx, para, width, spaced) {
    const [prev, last] = para.slice(-2);
    if (para.length < 2 || Array.from(last).length >= 6) return;
    const pieces = tokens(prev);
    let moved = last;
    for (let k = 1; k <= 12 && pieces.length > 1; k++) {
      moved = pieces.pop() + (k === 1 && spaced ? ' ' : '') + moved;
      const before = pieces.join('').trimEnd(), after = moved.trim();
      if (Array.from(after).length < 4 || CLOSING.test(after)) continue;
      if (!/[、。，,.!?！？）」』のはがをにでともへや\s]$/u.test(pieces.join('')) && !/^[（「『(]/u.test(after)) continue;
      if (ctx.measureText(after).width > width) return;
      para.splice(-2, 2, before, after);
      return;
    }
  }
  // Keep dates and short Latin words together. Break long runs at character boundaries.
  function lines(ctx, value, font, width) {
    ctx.font = font;
    const out = [];
    for (const para of String(value).split(/\r?\n/)) {
      let line = '', spaced = false;
      const rows = [];
      function add(piece) {
        if (line && ctx.measureText(line + piece).width > width && !CLOSING.test(piece)) {
          // Whether this break falls at a space (dropped from both lines), for settle.
          spaced = /\s$/.test(line) || /^\s/.test(piece);
          rows.push(line.trimEnd());
          line = '';
        }
        if (line || piece.trim()) line += piece;
      }
      for (const token of tokens(para)) {
        if (ctx.measureText(token).width > width) Array.from(token).forEach(add);
        else add(token);
      }
      rows.push(line.trimEnd());
      settle(ctx, rows, width, spaced);
      out.push(...rows);
    }
    return out;
  }

  function paper(ctx, h, random) {
    ctx.fillStyle = '#f6ebce';
    ctx.fillRect(0, 0, W, h);
    // Print a small, repeatable grain tile, avoiding a page-sized pixel buffer.
    const tile = document.createElement('canvas');
    tile.width = 193; tile.height = 181;
    const g = tile.getContext('2d'), grain = g.createImageData(tile.width, tile.height);
    for (let i = 0; i < grain.data.length; i += 4) {
      const light = random() < .56;
      grain.data[i] = light ? 255 : 107;
      grain.data[i+1] = light ? 255 : 73;
      grain.data[i+2] = light ? 248 : 38;
      grain.data[i+3] = random() * 23;
    }
    g.putImageData(grain, 0, 0);
    ctx.fillStyle = ctx.createPattern(tile, 'repeat');
    ctx.fillRect(0, 0, W, h);
    for (const [x,y,dx,dy] of [[0,0,145,0],[W,0,-137,0],[0,0,0,158],[0,h,0,-165]]) {
      const edge = ctx.createLinearGradient(x,y,x+dx,y+dy);
      edge.addColorStop(0,'#80451957');
      edge.addColorStop(.23,'#a4652020');
      edge.addColorStop(1,'#a4652000');
      ctx.fillStyle = edge;
      ctx.fillRect(0,0,W,h);
    }
    for (let i = 0; i < h * .8; i++) {
      ctx.fillStyle = i % 3 ? '#92502219' : '#92502230';
      ctx.beginPath();
      ctx.arc(random()*W,random()*h,.5+random()**5*2.4,0,Math.PI*2);
      ctx.fill();
    }
  }

  // entries: the desk's path cards (heading, clue → finding, an optional note and record).
  // method: the steps used on every letter. close: the closing lines under the cards.
  function draw(canvas, {t, rows, title = t('ゾディアック暗号解読机','Zodiac Cipher Solver’s Desk'), entries = [], method = '', close = ''}) {
    const ctx = canvas.getContext('2d');
    const heading = 'bold 40px ' + serif, body = '600 33px ' + sans, meta = 'bold 28px ' + type;
    const aside = 'italic 600 29px ' + serif, steps = 'bold 31px ' + serif, ending = 'bold 33px ' + serif;
    const notes = entries.map(entry => {
      const head = lines(ctx, entry.heading, heading, 1210);
      const text = lines(ctx, entry.body, body, 1210);
      const remark = entry.note ? lines(ctx, entry.note, aside, 1210) : [];
      const detail = entry.meta ? lines(ctx, entry.meta, meta, 1210) : [];
      return {head,text,remark,detail,height:66 + head.length*55 + text.length*48 + remark.length*44 + detail.length*41};
    });
    const methodLines = method ? lines(ctx, method, steps, 1240) : [];
    const closeLines = close ? lines(ctx, close, ending, 1210) : [];
    const lead = methodLines.length ? 24 + methodLines.length*46 + 26 : 0;
    const tail = closeLines.length ? 40 + closeLines.length*50 + 14 : 0;
    const cards = {
      Z408:['#21605a', t('新聞3紙に分けられた手紙','Split among three newspapers'), t('最後の18個の記号の意味は不明。','The last 18 symbols remain unexplained.')],
      Z340:['#8d392e', t('51年間の沈黙','51 years of silence'), t('1969年11月から2020年12月へ。','Nov. 1969 – Dec. 2020')],
      Z13: ['#385572', t('私の名前は……','My name is…'), t('書き手の本名は確認できない。','The writer’s identity remains unconfirmed.')],
      Z32: ['#895019', t('地図に残された謎','A map enclosed'), t('場所は特定されていない。','The location remains unconfirmed.')]
    };
    const firstRow = 430, rowHeight = 211;
    const endRows = firstRow + rows.length*rowHeight;
    const H = endRows + (notes.length ? 105 + lead + tail : 0) + notes.reduce((sum,n) => sum+n.height,0) + 175;
    canvas.width = W; canvas.height = H;
    let seed = 140;
    function random() {
      seed = Math.imul(seed,1664525) + 1013904223 >>> 0;
      return seed / 4294967296;
    }
    paper(ctx,H,random);
    ctx.lineJoin = 'round';
    function print(text,x,y,font,ink=dark,align='left',width=W) {
      ctx.font = font;
      ctx.textAlign = align;
      ctx.fillStyle = ink;
      ctx.fillText(text,x,y,width);
    }
    function stroke(path,ink=brass,weight=2,fill='') {
      const p = new Path2D(path);
      if (fill) {ctx.fillStyle = fill; ctx.fill(p)}
      ctx.lineWidth = weight; ctx.strokeStyle = ink; ctx.stroke(p);
    }
    function rule(y,ink=brass,weight=2,x1=left,x2=right) {
      stroke('M'+x1+' '+y+'H'+x2,ink,weight);
    }
    function ring(radius,ink,weight) {
      ctx.beginPath(); ctx.arc(0,0,radius,0,Math.PI*2);
      ctx.lineWidth = weight; ctx.strokeStyle = ink; ctx.stroke();
    }
    function frame() {
      ctx.strokeStyle = sepia; ctx.lineWidth = 4; ctx.strokeRect(41,41,W-82,H-82);
      ctx.strokeStyle = brass; ctx.lineWidth = 1.7; ctx.strokeRect(54,54,W-108,H-108);
      for (const x of [41,W-41]) for (const y of [41,H-41]) {
        ctx.save(); ctx.translate(x,y); ctx.scale(x===41?1:-1,y===41?1:-1);
        stroke('M0 71H27V53Q27 27 53 27H71V0 M13 84H40V63Q40 40 63 40H84V13',sepia,2.5);
        stroke('M13 5L21 13 13 21 5 13Z',sepia,2,brass);
        ctx.restore();
      }
    }
    function compass() {
      ctx.save(); ctx.translate(210,210);
      ring(78,brass,2); ring(69,brass,1.4); ring(54,sepia,2);
      for (let i=0;i<48;i++) {
        stroke(i%3?'M0 -74V-69':'M0 -78V-63',sepia,1.9);
        ctx.rotate(Math.PI/24);
      }
      for (let i=0;i<8;i++) {
        ctx.save();
        ctx.rotate(Math.PI/4 * i + Math.PI/4);
        if (i%2===0) ctx.scale(.57,.57);
        stroke('M0 -92L15 -15 0 0 -15 -15Z',dark,2,'#f6ebce');
        stroke('M0 -92L15 -15 0 0Z',dark,2,dark);
        ctx.restore();
      }
      ring(13,brass,6); ring(7,red,10);
      ctx.restore();
    }
    function seal() {
      ctx.save(); ctx.translate(W-210,210); ctx.rotate(.145);
      ring(89,red,4); ring(82,red,1.8); ring(57,red,2.6);
      function arc(text,step,radius) {
        ctx.save(); ctx.rotate(-step*(text.length-1)/2);
        for (const ch of text) {
          print(ch,0,radius,'bold 20px '+type,red,'center');
          ctx.rotate(step);
        }
        ctx.restore();
      }
      // The site's name, as in the heading above (HACKING LAB ONLINE / DAY 140).
      arc('HACKING LAB',.215,-62);
      arc('ONLINE',-.224,76);
      print('DAY',0,-12,'bold 21px '+type,red,'center');
      print('140',0,27,'bold 44px '+serif,red,'center');
      for (const x of [-70,70]) {
        ctx.save(); ctx.translate(x,0);
        stroke('M0 -7L3 -2 8 0 3 2 0 7 -3 2 -8 0 -3 -2Z',red,1,red);
        ctx.restore();
      }
      ctx.restore();
    }
    function section(y,number,label,aside) {
      ctx.fillStyle = dark; ctx.fillRect(left,y-40,60,53);
      print(number,left+30,y,'bold 34px '+serif,'#fff3d8','center');
      print(label,left+83,y,'bold 40px '+serif,dark,'left',815);
      print(aside,right,y-3,'bold 27px '+type,sepia,'right',376);
      rule(y+34,dark,3);
    }
    function illustration(id,ink) {
      const face = '#fff6dd', wash = ink+'24';
      const pen = (path,fill='',w=3) => stroke(path,ink,w,fill);
      ctx.save();
      ctx.rotate(-.08);
      if (id==='Z408') {
        for (let i=-1; i<=1; i++) {
          ctx.save(); ctx.translate(17*i,3*Math.abs(i)); ctx.rotate(.15*i);
          pen('M-42 -55H41V55H-42Z',face);
          pen('M-32 -45H31V-32H-32Z',wash,2);
          pen('M-32 -24H31 M-32 -18H31 M-32 -8H-6V16H-32Z M3 -8H31 M3 0H31 M3 8H31 M3 16H31 M-32 26H31 M-32 34H31 M-32 42H23','',2);
          ctx.restore();
        }
      } else if (id==='Z340' || id==='sealed') {
        pen('M-64 -43H64V43H-64Z',face);
        pen('M-63 42L0 -8 63 42Z',wash);
        pen('M-64 -43L-7 4Q0 10 7 4L64 -43Z',face);
        pen('M-53 -40L0 -1 53 -40','',1.5);
        ctx.translate(0,3); ring(10,ink,16); ring(12,face,1.6);
        pen('M0 -7L2 -2 7 0 2 2 0 7 -2 2 -7 0 -2 -2Z',face,1.1);
      } else if (id==='Z13') {
        pen('M-52 -49H35V51H-52Z',face);
        pen('M-40 -33H14 M-40 -23H3 M-40 -12H-5 M-40 34H20','',2);
        pen('M-40 21Q-23 -4 -28 15T-14 11Q-15 22 -7 18','',2.5);
        pen('M-3 18L9 -15 43 -53Q54 -61 60 -51Q63 -46 56 -37L23 1Z',face);
        pen('M10 -15L45 -55Q56 -63 61 -48L22 -1Z',ink);
        pen('M-3 18L11 0 M12 -17L25 -2 M16 -22L29 -7','',2);
      } else if (id==='Z32') {
        pen('M-62 -41L-21 -54 21 -39 62 -52V40L21 54 -21 39 -62 52Z',face);
        pen('M-21 -54L21 -39V54L-21 39Z',wash,2);
        pen('M-62 19L-42 -6 -21 14 3 4 21 18 43 12 62 22 M-44 46L-33 19 -42 -6 -34 -31 -49 -45 M-13 -51L-4 -25 3 4 -6 23 3 47','',2);
        ctx.translate(40,-21);
        pen('M0 -15L3 -3 13 0 3 3 0 15 -3 3 -13 0 -3 -3Z',ink,1.8);
      }
      ctx.restore();
    }
    function stamp(row,x,y,index) {
      const ink = stampInk[row.ink] || sepia;
      const font = 'bold 32px '+sans;
      const parts = lines(ctx,row.status,font,330);
      const h = 36 + parts.length*40;
      ctx.save(); ctx.translate(x,y); ctx.rotate(index%2 ? .022 : -.032);
      ctx.strokeStyle = ink; ctx.fillStyle = ink+'09';
      ctx.fillRect(-187,-h/2,374,h);
      ctx.lineWidth = 4; ctx.strokeRect(-187,-h/2,374,h);
      ctx.lineWidth = 1.5; ctx.strokeRect(-180,7-h/2,360,h-14);
      parts.forEach((line,i) => print(line,0,30-h/2+40*(i+0.5),font,ink,'center',338));
      ctx.restore();
    }
    frame();
    compass();
    seal();
    rule(134,brass,2,354,458); rule(134,brass,2,W-458,W-354);
    print('HACKING LAB ONLINE   /   DAY 140',W/2,143,'bold 28px '+type,red,'center');
    print(t('事件調査報告書','Case Report'),W/2,234,'bold 76px '+serif,dark,'center',800);
    print(title,W/2,296,'bold 36px '+serif,sepia,'center',880);
    rule(339,sepia,3); rule(347,sepia,1.4);
    section(firstRow-34,'I',t('4通の調査記録','Four letters'),t('投函順','IN MAILING ORDER'));
    rows.forEach((row,i) => {
      const center = firstRow + i*rowHeight + rowHeight/2;
      const [ink,caption,note] = cards[row.id];
      const reviewed = row.ink==='green' || row.ink==='amber';
      ctx.fillStyle = ink; ctx.fillRect(left,center-66,7,132);
      ctx.save(); ctx.translate(208,center); illustration(reviewed ? row.id : 'sealed',ink); ctx.restore();
      print(row.id,309,center-6,'bold 56px '+serif,ink);
      print(row.date,309,center+43,'bold 29px '+type,sepia);
      stroke('M513 '+(center-59)+'v118',brass,1.4);
      if (reviewed) {
        const detail = lines(ctx,note,'600 30px '+sans,415);
        const top = center-24-(detail.length-1)*20;
        print(caption,545,top+10,'bold 37px '+serif,dark,'left',424);
        detail.forEach((line,n) => print(line,545,top+62+40*n,'600 30px '+sans,sepia,'left',430));
      } else {
        print(t((i+1)+'通目の手紙','Letter No. 0'+(i+1)),545,center-8,'bold 37px '+serif,sepia);
        ctx.save(); ctx.setLineDash([4,7]); rule(center+38,brass,2,545,954); ctx.restore();
      }
      stamp(row,1196,center,i);
      rule(center+rowHeight/2,i===rows.length-1?dark:brass,2);
    });
    if (notes.length) {
      let y = endRows + 105;
      section(y-34,'II',t('解読の道すじ','Your path through the letters'),t('机の記録','DESK NOTES'));
      if (methodLines.length) {
        const bottom = y+lead;
        y += 24;
        for (const s of methodLines) {y+=46; print(s,W/2,y,steps,'#21605a','center',1240)}
        y = bottom; rule(y,brass,2);
      }
      for (const n of notes) {
        const bottom = y+n.height;
        ctx.fillStyle = brass; ctx.fillRect(left,y+36,7,n.height-72);
        y += 19;
        for (const s of n.head) {y+=55; print(s,149,y,heading)}
        for (const s of n.text) {y+=48; print(s,149,y,body)}
        for (const s of n.remark) {y+=44; print(s,149,y,aside,sepia)}
        for (const s of n.detail) {y+=41; print(s,149,y,meta,red)}
        y = bottom; rule(y,brass,2);
      }
      if (closeLines.length) {
        const top = y+28;
        ctx.fillStyle = '#21605a'; ctx.fillRect(left,top,7,closeLines.length*50+12);
        y += 40;
        for (const s of closeLines) {y+=50; print(s,149,y-12,ending)}
      }
    }
    rule(H-167,brass,1.5);
    print('SAN FRANCISCO BAY',left,H-102,'bold 27px '+type,sepia);
    print('1969   —   2020',W/2,H-100,'bold 31px '+serif,dark,'center');
    print('Z 340',right,H-102,'bold 28px '+type,sepia,'right');
  }
  window.CaseFolio = Object.freeze({draw});
})();

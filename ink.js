// The desk's paper. Letters in 04 (Practice 1); drawn shapes in 01 and 02 (Practices 2 and 3), 05 (Practice 4) and 06.
// Small ASCII symbols are transcription IDs, not printable facsimiles. The ten non-ASCII IDs (☆ ◇ …) are shapes
// drawn for 01 only. They have no transcription, so 01's symbols are named by their shape (name).
window.Ink = (() => {
  const ring = '<circle cx="0" cy="0" r="7.2"/>';
  const box = '<rect x="-6.8" y="-7" width="13.6" height="14"/>';
  const tri = '<path d="M-7 7L1 -8 7 7Z"/>';
  const dot = '<circle r="1.65" fill="currentColor" stroke="none"/>';
  const filled = d => '<path d="'+d+'" fill="currentColor" stroke="none"/>';
  const beam='<path d="M-8 -6H8M-8 6H8M0 -6V6"/>';
  // Matched to the archival photo, with ID pairs kept distinct at small sizes.
  const parts = {
    'Y':'<path d="M-7 -8L0 0M7 -8L-6 8"/>',
    'y':'<path d="M7 -8L0 0M-7 -8L6 8"/>',
    '+':'<path d="M-8 0H8 M0 -8V8"/>','-':'<path d="M-8 0H8"/>','|':'<path d="M0 -8V8"/>',
    '>':'<path d="M-4 -7L5 0 -4 7"/>','<':'<path d="M4 -7L-5 0 4 7"/>',
    '/':'<path d="M-6 8L6 -8"/>','^':'<path d="M-7 7L1 -7 7 7"/>',
    '.':dot, '1':ring+filled('M-7.2 0a7.2 7.2 0 0 0 14.4 0Z'),
    '2':ring+filled('M-7.2 0a7.2 7.2 0 0 1 14.4 0Z'),
    '3':ring+filled('M0 -7.2a7.2 7.2 0 0 1 0 14.4Z'),
    '4':ring+filled('M0 -7.2a7.2 7.2 0 0 0 0 14.4Z'),
    '5':'<circle r="7" fill="currentColor"/>','6':ring+dot,'7':tri+'<g transform="translate(0 2)">'+dot+'</g>',
    '8':'<g fill="currentColor">'+tri+'</g>','9':tri,
    '(':ring+'<path d="M0 -10V10"/>', ')':ring+'<path d="M-10 0H10"/>',
    'z':ring+'<path d="M-10 0H10 M0 -10V10"/>',
    '@':box+dot,
    'q':ring+'<path d="M-9 9L1 -1"/>',
    '_':box,'#':'<g fill="currentColor">'+box+'</g>',
    '%':box+filled('M-7 7H7V-7Z'), '*':box+filled('M-7 -7V7H7Z'),
    ';':beam+'<g transform="translate(-4.7 0)">'+dot+'</g>',
    ':':beam+'<g transform="translate(4.7 0)">'+dot+'</g>',
    'j':'<path d="M-8 -7H6 M0 -7V1Q0 10 7 5"/>',
    '&':'<path d="M-5 8V-7H1C10 -7 9 2 1 2H-5" fill="currentColor"/>',
    // Z13 and Z32, after archive/z13.gif and archive/z32.jpg. Oranchak writes the circled 8 as 0 (Z13 only),
    // the reversed-J-like symbol as [ (both letters) and the horseshoe, like Ω, as ? (Z32 only).
    '0':ring+'<path stroke-width="1.6" d="M0 -.1C-3.3 -1.2 -2.6 -4.6 0 -4.6S3.3 -1.2 0 -.1C-3.8 1.1 -3.4 5 0 5S3.8 1.1 0 -.1Z"/>',
    '[':'<path d="M-1.5 -5V6M-7 6H4Q8 6 8 -.5"/>',
    '?':'<path d="M-8.2 7H-3.6Q-7.4 4.2 -7.4 -.6A7.4 7.4 0 0 1 7.4 -.6Q7.4 4.2 3.6 7H8.2"/>',
    // Practice 2 (01) only: ten shapes drawn for this desk, in the same 24-unit box and stroke, none of them like
    // a symbol of 05 (Practices 3 and 4). Seen most first (E, H, S, I, T, P, L, A, R, N).
    '☆':'<path d="M0.0 -8.6 L2.2 -3.0 L8.2 -2.7 L3.5 1.1 L5.1 7.0 L0.0 3.7 L-5.1 7.0 L-3.5 1.1 L-8.2 -2.7 L-2.2 -3.0Z"/>',
    '◇':'<path d="M0 -8.6L7 0 0 8.6 -7 0Z"/>',
    '≈':'<path d="M-8.5 -2.6Q-6.4 -5.6 -4.2 -2.6T0 -2.6T4.2 -2.6T8.5 -2.6M-8.5 4.2Q-6.4 1.2 -4.2 4.2T0 4.2T4.2 4.2T8.5 4.2"/>',
    '✳':'<path d="M0 -8.6V8.6M-8.6 0H8.6M-6.1 -6.1L6.1 6.1M6.1 -6.1L-6.1 6.1"/>',
    '♡':'<path d="M0 7.6C-4.6 3.8 -8.4 0.6 -8.4 -3A4.2 4.2 0 0 1 0 -5.2A4.2 4.2 0 0 1 8.4 -3C8.4 0.6 4.6 3.8 0 7.6Z"/>',
    '☂':'<path d="M-8.6 0.4A8.6 8.2 0 0 1 8.6 0.4ZM0 0.4V6.4Q0 8.8 -2.6 8.8Q-4.4 8.8 -4.4 7"/>',
    '⌂':'<path d="M-7 8.2V-1.2L0 -8.4 7 -1.2V8.2Z"/>',
    '⬡':'<path d="M0.0 8.0 L-6.9 4.0 L-6.9 -4.0 L-0.0 -8.0 L6.9 -4.0 L6.9 4.0Z"/>',
    '⧗':'<path d="M-6.8 -8H6.8L0 0ZM-6.8 8H6.8L0 0Z"/>',
    '∞':'<path d="M0 0C2.6 -4.4 8.4 -4.6 8.4 0S2.6 4.4 0 0S-8.4 -4.6 -8.4 0S-2.6 4.4 0 0Z"/>'
  };
  // The words that name each symbol of 01 (Practice 2), Japanese and English, by its shape: its key list reads
  // "star → E". The ten new shapes have no transcription ID to read, so all 18 are named the same way.
  // JSON, so ../codex_checks/check.py ramp() reads it as it is.
  const names = {
    "☆":["星","star"],
    "◇":["ひし形","diamond"],
    "≈":["2本の波","two waves"],
    "✳":["8本の線の星","eight-spoked star"],
    "♡":["ハート","heart"],
    "☂":["傘","umbrella"],
    "⌂":["家","house"],
    "⬡":["六角形","hexagon"],
    "⧗":["砂時計","hourglass"],
    "∞":["横にした8の字","sideways eight"],
    "z":["丸に十字","circle with a cross"],
    "j":["かぎ","hook"],
    "|":["縦の線","upright line"],
    "[":["逆向きのかぎ","reversed hook"],
    "q":["丸に斜めの線","circle with a slanted line"],
    "0":["丸に8の字","circle with an eight"],
    "y":["鏡に映したY","mirrored Y"],
    "?":["馬てい形","horseshoe"]
  };
  // How far a symbol is drawn above and below its cell's center, where it reaches further than the letters (±7.3) and
  // the other shapes (±9): a run of a pair beside it in the next row keeps away from it (layout in create).
  const reach={'(':[11.1,11.1],'z':[11.1,11.1],'q':[7.8,10.1]};
  // The pairs as counted (the owner, 12/21: lines that lay over each other, and the line across the paper where a pair
  // goes on to the next row). Where pairs are counted (the lessons, the pairs of a bar, the peaks, the breakdown), a pair
  // in one row is an arc over its two rings, or under them where it would run along another arc, so each pair keeps its
  // own two ends; a pair whose second letter is in a later row is two lines, as a line of text goes on: out at the right
  // edge, in at the left edge of the second letter's row, both with the same head. A pair a short step down to the right
  // (one row down and one or two columns right, as gap 14 on 13 columns; two rows down and one right) stays a short
  // slanted line, which passes between the letters (as two lines, it would run the length of both rows and lie over the
  // others again). Reading (Trace reading, the path on the cards, trace) keeps the straight lines from letter to
  // letter, slanting as the reading goes.
  // LIFT: a run's height over (or under) the centers of its row, between the rings (11.5, drawn 12 wide) and the letters
  // of the next row (18.7 away). LOW: the height of a run that passes a ring (or a tall symbol) of the next row and no
  // ring of its own, clear of that ring (26 - 12 away) and of its own letters. HEAD, WING: a head's length and half
  // width, inside the paper's margin at the first and last rows. BEND: the rounded corner where a run levels off.
  // TAG: how far outside the paper's edge a head's number is centered (counted, V1-7).
  const LIFT=14.5,LOW=12.5,RING=11.5,HEAD=8,WING=3.5,BEND=5,SHOULDER=RING*Math.SQRT1_2,TAG=5;
  const num=v=>String(+v.toFixed(2));
  const at=(x,y)=>num(x)+' '+num(y);
  // A head at the edge of the paper, its base at x, pointing right (the way of reading).
  const head=(x,y)=>'M'+at(x,y-WING)+'L'+at(x+HEAD,y)+'L'+at(x,y+WING)+'Z';
  // One run along a row whose centers are at height y, over the letters (s=-1) or under them (s=1), lift away from them:
  // from a ring (its center x) or the left edge (null) to a ring or the right edge (null) of a paper w wide. It leaves
  // and reaches a ring at its shoulder, 45° from its top (bottom) toward the run; beside a head, where that leaves no
  // room, at its top (bottom). Two rings one cell apart get one curve over (under) the gap between them, as high as the
  // others. At the right edge the line stops at the head's base; at the left edge it starts inside the head, half its
  // width from the base (the head covers its round end, and the line leaves the tip at its full width). dips: the
  // x of each ring (or tall symbol) of the next row that the run passes: there it bends down to LOW over 8 units, with 5
  // to go down and 5 to come back (dips close together share one; one near an end keeps LOW to that end).
  // tips: where a head's number goes (counted, V1-7), just outside the paper beside the head, at its height.
  function run(y,s,from,to,w,lift=LIFT,dips=[]){
    const heads=[],tips=[],at2=(x,l)=>at(x,y+s*l);
    if(from!=null&&to!=null&&to-from<2*(lift+BEND)){
      const c=y+s*(lift-SHOULDER/4)/.75;
      return {d:'M'+at(from+SHOULDER,y+s*SHOULDER)+'C'+at(from+SHOULDER+3,c)+' '+at(to-SHOULDER-3,c)+' '+at(to-SHOULDER,y+s*SHOULDER),heads,tips};
    }
    const low=[];
    for(const x of dips){if(low.length&&x-4-low.at(-1)[1]<10)low.at(-1)[1]=x+4;else low.push([x-4,x+4])}
    const wideFrom=from!=null&&(to!=null||from+lift+BEND<=w-2-HEAD),wideTo=to!=null&&(from!=null||to-lift-BEND>=2+HEAD);
    const fx0=from==null?2+HEAD:wideFrom?from+lift+BEND:from+BEND,tx0=to==null?w-2-HEAD:wideTo?to-lift-BEND:to-BEND;
    const startLow=low.length>0&&low[0][0]-5<fx0+3,endLow=low.length>0&&low.at(-1)[1]+5>tx0-3;
    const l0=startLow?LOW:lift,l1=endLow?LOW:lift;
    let d,x;
    if(from==null){x=2+HEAD;heads.push(head(2,y+s*l0));tips.push([-TAG,y+s*l0]);d='M'+at2(3.5,l0)}
    else if(wideFrom){x=from+l0+BEND;d='M'+at(from+SHOULDER,y+s*SHOULDER)+'Q'+at2(from+l0,l0)+' '+at2(x,l0)}
    else{x=from+BEND;d='M'+at(from,y+s*RING)+'Q'+at2(from,l0)+' '+at2(x,l0)}
    const tx=to==null?w-2-HEAD:wideTo?to-l1-BEND:to-BEND;
    low.forEach(([l,r],i)=>{
      if(i||!startLow){
        const a=Math.max(x,l-5),b=Math.max(a+.5,l);
        d+='H'+num(a)+'C'+at2((a+b)/2,lift)+' '+at2((a+b)/2,LOW)+' '+at2(b,LOW);x=b;
      }
      if(i<low.length-1||!endLow){
        const e=Math.min(tx,r+5),c=Math.min(r,e-.5);
        d+='H'+num(c)+'C'+at2((c+e)/2,LOW)+' '+at2((c+e)/2,lift)+' '+at2(e,lift);x=e;
      }
    });
    d+='H'+num(tx);
    if(to==null){heads.push(head(w-2-HEAD,y+s*l1));tips.push([w+TAG,y+s*l1])}
    else if(wideTo)d+='Q'+at2(to-l1,l1)+' '+at(to-SHOULDER,y+s*SHOULDER);
    else d+='Q'+at2(to,l1)+' '+at(to,y+s*RING);
    return {d,heads,tips};
  }
  function letter(ch) {
    const reflect=ch===ch.toLowerCase() && ch!=='t';
    return '<text text-anchor="middle" y="7.3" font-family="Trebuchet MS,Arial,sans-serif" font-size="20" font-weight="600" stroke-width=".22" fill="currentColor" transform="scale('+(reflect?-1:1)+' '+(ch==='t'?-1:1)+')">'+ch.toUpperCase()+'</text>';
  }
  function symbol(v,plain=false){return plain?letter(v):parts[v]||letter(v)}
  function icon(v,plain=false) {
    return '<svg class="ideogram" aria-hidden="true" viewBox="-12 -12 24 24"><g fill="none" stroke="currentColor" stroke-width="2.15" stroke-linejoin="round" stroke-linecap="round">'+symbol(v,plain===true)+'</g></svg>';
  }
  function count(sheet,p) {
    const map=new Map();
    for(let i=0;i<sheet.length-p;i++) {
      const k=sheet[i]+sheet[i+p];
      if(!map.has(k))map.set(k,[]);
      map.get(k).push(i);
    }
    return {total:sheet.length-p-map.size, groups:[...map.values()].filter(g=>g.length>1).sort((a,b)=>b.length-a.length)};
  }
  // Shared coordinates keep circled source pairs and highlighted words in sync.
  // A paper read in place (01, 02: no order, no target) has no pairs to circle.
  function evidence(stage) {
    const {sheet,order,target,key}=PAPERS[stage];
    const starts=target&&({4:[0,13],5:[121,5,169],6:[96,9]})[stage];
    if(!starts)return [];
    return starts.map(a=>{
      const b=a+target,i=order.indexOf(a),j=order.indexOf(b);
      if(j!==i+1)throw new Error('Expected adjacent letters in reading order');
      return {a,b,i,j,pair:key[sheet[a]]+key[sheet[b]]};
    });
  }
  function create(el,stage,onPick) {
    const {cols,rows,sheet,key,order,target}=PAPERS[stage];
    // A paper read in place (01, 02: no order) puts a line for the letter under each symbol: the symbol sits a little
    // smaller and higher, and the line (.found) stays empty until letters() writes the letters found. No cell holds
    // its letter before then (the other papers keep it in .plain, hidden until the reading reaches the cell).
    const keyed=!order,stepY=keyed?36:26;
    const step=26,margin=5,w=step*cols+2*margin,h=stepY*rows+2*margin;
    const point=i=>[margin+13+(i%cols)*step,margin+13+Math.floor(i/cols)*stepY];
    const defs=[...new Set(sheet)].map(ch=>'<g id="letter'+ch.charCodeAt(0)+'">'+symbol(ch,stage===4)+'</g>').join('');
    const cells=[...sheet].map((ch,i)=>{
      const [x,y]=point(i);
      const glyph='<g class="glyph" transform="rotate('+((i*73%11)-5)+')"><use href="#letter'+ch.charCodeAt(0)+'"/></g>';
      return '<g class="cell" data-index="'+i+'" transform="translate('+x+' '+y+')">'+(keyed?
        '<rect x="-13" y="-13" width="26" height="'+stepY+'" fill="transparent"/><rect class="keyBox" x="-12" y="-12" width="24" height="32" rx="3" fill="none"/>'+
        '<g transform="translate(0 -4) scale(.82)"><circle class="ink-ring" r="11.5"/>'+glyph+'</g>'+
        '<text class="found" text-anchor="middle" y="17.5" fill="#7a2416" font-family="Consolas,Courier New,monospace" font-size="15" font-weight="700"></text>':
        '<rect x="-13" y="-13" width="26" height="26" fill="transparent"/>'+
        '<circle class="ink-ring" r="11.5"/>'+glyph+
        '<text class="plain" text-anchor="middle" y="7">'+key[ch]+'</text>')+'</g>';
    }).join('');
    const rules=stage===6?'<path class="division" d="M3 239H449M3 473H449"/>':'';
    el.innerHTML='<svg class="chart" aria-hidden="true" viewBox="0 0 '+w+' '+h+'"><defs>'+defs+'</defs>'+rules+
      '<g class="traces"></g><g stroke-linejoin="round" stroke-linecap="round">'+cells+'</g></svg>';
    const svg=el.querySelector('svg'),marks=el.querySelector('.traces'),nodes=[...el.querySelectorAll('.cell')];
    svg.onclick=e=>{const item=e.target.closest('.cell');if(item)onPick(+item.dataset.index)};
    const pairs=evidence(stage);
    const line=(a,b,kind='',tag='')=>{
      const [x,y]=point(a),[x2,y2]=point(b);
      return '<path class="'+kind+'"'+tag+' d="M'+x+' '+y+'L'+x2+' '+y2+'"/>';
    };
    const rowOf=i=>Math.floor(i/cols);
    // How a counted pair is drawn (see run above): an arc in one row; a straight slanted line where it passes between
    // the letters, one row down and one or two columns right (gap 14 on 13 columns, the peaks of 05 and 06) or two rows
    // down and one right; two lines, out at the right edge and in at the left edge, for any other pair in a later row
    // (back to the left, right below, or far to the right, where a straight line would cross the letters).
    const shape=(a,b)=>{
      const down=rowOf(b)-rowOf(a),right=b%cols-a%cols;
      return !down?'arc':down===1&&right>0&&right<3||down===2&&right===1?'slant':'split';
    };
    // The columns of the row across its band that a run passes: those between its ends, and the ring a run leaves or
    // reaches at its top, beside a head.
    const passes=r=>{
      const c=[];
      for(let x=r.lo+1;x<r.hi;x++)c.push(x);
      if(r.lo===cols-1&&r.hi===cols)c.push(r.lo);
      if(r.lo===-1&&r.hi===0)c.push(0);
      return c;
    };
    // A symbol reaching from its center toward a run's line (drawn 3 wide) in the band next to it: up (0) or down (1).
    const tall=(i,toward)=>(reach[sheet[i]]||[0,0])[toward]>stepY-LIFT-1.5;
    // Where each run of a group goes: in the band over its row's letters or in the band under them (band b lies between
    // rows b-1 and b). A band takes one run at a column: two runs there, of one row or of the rows on either side of it,
    // would lie along each other. A run also keeps away, where it can, from the rings and the tall symbols of the row
    // across its band, from the group's straight lines crossing it, and from the dashed line between the sections (06,
    // once named). The two lines of a pair keep one side, so their heads match. Every choice is tried for the few runs of
    // a group, and the first best is kept: the same pairs are always drawn the same way. Columns: lo -1 is the left edge,
    // hi cols the right edge. straight: the pairs (their places in the group) drawn straight instead of as two lines.
    // runs.clash: the runs still lying along another in their band.
    function layout(group,p,straight){
      const runs=[],slants=[],ends=new Set(group.flatMap(a=>[a,a+p]));
      group.forEach((a,k)=>{
        const b=a+p,form=straight.has(k)?'slant':shape(a,b);
        if(form==='arc')runs.push({k,row:rowOf(a),lo:a%cols,hi:b%cols});
        else if(form==='split')runs.push({k,row:rowOf(a),lo:a%cols,hi:cols},{k,row:rowOf(b),lo:-1,hi:b%cols});
        else slants.push({top:rowOf(a),bottom:rowOf(b),lo:a%cols,hi:b%cols});
      });
      // side 0: over the letters, 1: under them.
      const near=(r,side)=>{
        const band=r.row+side,across=side?r.row+1:r.row-1;
        let n=stage===6&&(band===9||band===18)?2:0;
        for(const l of slants)if(l.top<band&&band<=l.bottom&&r.lo<l.hi&&l.lo<r.hi)n++;
        if(across<0||across>=rows)return n;
        for(const c of passes(r)){
          const i=across*cols+c;
          if(ends.has(i))n++;
          if(tall(i,side?0:1))n++;
        }
        return n;
      };
      const crowd=runs.map(r=>[near(r,0),near(r,1)]);
      // The cost of run i given the runs before it.
      const n=runs.length,side=Array(n).fill(0),cost=i=>{
        let c=crowd[i][side[i]]+side[i]*.1;
        for(let j=0;j<i;j++)if(runs[j].row+side[j]===runs[i].row+side[i]&&runs[i].lo<runs[j].hi&&runs[j].lo<runs[i].hi)c+=100;
        if(i&&runs[i-1].k===runs[i].k&&side[i-1]!==side[i])c+=.3;
        return c;
      };
      if(n<=14){
        // From all over, the later runs turn under first: of two overlapping arcs, the left one stays over.
        let low=Infinity,best=side.slice();
        for(let m=0;m<1<<n;m++){
          for(let i=0;i<n;i++)side[i]=m>>n-1-i&1;
          let c=0;
          for(let i=0;i<n&&c<low;i++)c+=cost(i);
          if(c<low){low=c;best=side.slice()}
        }
        best.forEach((v,i)=>side[i]=v);
      }else for(let i=0;i<n;i++){side[i]=0;const over=cost(i);side[i]=1;if(cost(i)>=over)side[i]=0}
      runs.forEach((r,i)=>r.s=side[i]?1:-1);
      runs.clash=runs.filter((r,i)=>runs.some((q,j)=>j!==i&&q.row+(q.s>0)===r.row+(r.s>0)&&r.lo<q.hi&&q.lo<r.hi));
      return runs;
    }
    // A counted pair's lines: one path (a split pair's two lines in one path, its heads in another, in a group drawn at
    // the lines' opacity, so the head and its line do not darken where they meet). data-pair names its two cells,
    // data-form how it is drawn (arc, split, slant), data-side the side of each run (over or under).
    // A pair far down to the right is two lines wherever the bands have room for them. Where its lines would lie along
    // others (two such pairs between the same rows), the later one keeps the straight line it had before, crossing the
    // letters between, until no two lines lie along each other. A pair back to the left (or right below) is always two
    // lines.
    function counted(group,p){
      const straight=new Set();
      let runs=layout(group,p,straight);
      for(;;){
        const k=runs.clash.map(r=>r.k).filter(k=>rowOf(group[k]+p)>rowOf(group[k])&&(group[k]+p)%cols>group[k]%cols).sort((x,y)=>y-x)[0];
        if(k==null)break;
        straight.add(k);
        runs=layout(group,p,straight);
      }
      // A run that still passes a ring or a tall symbol across its band (both sides of it were taken), or runs beside the
      // dashed line between the sections (06), goes LOW where no ring or tall symbol of its own row is in the way; past
      // one of those, it dips to LOW only at the ones across.
      const ends=new Set(group.flatMap(a=>[a,a+p]));
      const fit=r=>{
        const across=r.s>0?r.row+1:r.row-1,band=r.row+(r.s>0),own=[];
        const hit=across<0||across>=rows?[]:passes(r).filter(c=>ends.has(across*cols+c)||tall(across*cols+c,r.s>0?0:1));
        for(let c=r.lo+1;c<r.hi;c++)if(ends.has(r.row*cols+c)||tall(r.row*cols+c,r.s>0?1:0))own.push(c);
        if(!own.length)return [hit.length||stage===6&&(band===9||band===18)?LOW:LIFT,[]];
        return [LIFT,hit.filter(c=>!own.includes(c)).map(c=>point(c)[0])];
      };
      // The two heads of each pair drawn as two lines, for their numbers.
      const tips=[];
      const drawn=group.map((a,k)=>{
        const b=a+p,form=straight.has(k)?'slant':shape(a,b),tag=' data-pair="'+a+' '+b+'" data-form="'+form+'"';
        if(form==='slant')return line(a,b,'sample',tag);
        const mine=runs.filter(r=>r.k===k),pieces=mine.map(r=>run(point(r.row*cols)[1],r.s,r.lo<0?null:point(r.row*cols+r.lo)[0],r.hi>=cols?null:point(r.row*cols+r.hi)[0],w,...fit(r)));
        const sides=' data-side="'+mine.map(r=>r.s<0?'over':'under').join(' ')+'"',d=pieces.map(x=>x.d).join('');
        if(form==='split')tips.push({pair:a+' '+b,at:pieces.flatMap(x=>x.tips)});
        return form==='arc'?'<path class="sample arc"'+tag+sides+' d="'+d+'"/>':
          '<g class="split"'+tag+sides+'><path class="sample" d="'+d+'"/><path class="head" d="'+pieces.flatMap(x=>x.heads).join('')+'"/></g>';
      }).join('');
      // Two or more pairs drawn as two lines (V1-7): the heads look alike, so the head out at the right edge and the head in
      // at the left edge of one pair carry the same number (1, 2, … in reading order), just outside the paper beside
      // them, where no letter or line is. Text, so it stays in forced colors; the paper is not read aloud.
      if(tips.length<2)return drawn;
      return drawn+'<g class="pairTags">'+tips.map(({pair,at},k)=>at.map(([x,y])=>
        '<text data-tag="'+pair+'" x="'+num(x)+'" y="'+num(y+4.5)+'" text-anchor="middle">'+(k+1)+'</text>').join('')).join('')+'</g>';
    }
    let read=0,walked=order;
    function selected(i) {
      for (const [j,n] of nodes.entries()) {
        n.classList.toggle('selected',i!=null && sheet[j]===sheet[i]);
        n.classList.toggle('point',i===j);
      }
    }
    function clearSample(){
      marks.replaceChildren();
      nodes.forEach(node=>node.classList.remove('sampled'));
    }
    function sample(p,focusPairs=false) {
      const groups=count(sheet,p).groups;
      // Statistics cover every matching pair. Playback follows only the examples.
      const group=p===target
        ? (focusPairs?pairs.map(x=>x.a):groups.find(g=>g.includes(pairs[0].a)))
        : groups[0]||[0];
      return markPairs(group,p);
    }
    // join: draw the lines (false: rings only). read: a reading path (Trace reading, the cards' path), straight from
    // letter to letter; otherwise the pairs as counted (counted above).
    function markPairs(group,p=1,join=true,read=false) {
      marks.innerHTML=!join?'':read?group.map(a=>line(a,a+p,'sample')).join(''):counted(group,p);
      const ids=new Set(group.flatMap(a=>[a,a+p]));
      nodes.forEach((node,i)=>{
        node.classList.toggle('sampled',ids.has(i));
        node.classList.remove('decoded','active','evidence');
      });
      read=0;
      return group;
    }
    // path: the cells in the order they are read. The finale passes its own path while an exception
    // is still unfixed (the reading as it stands, table.js shownPath); a new path redraws from the start.
    function trace(n,quick=false,finish=false,path=order) {
      if (n<read || read===0 || path!==walked) {
        nodes.forEach(c=>c.classList.remove('decoded','active','sampled','evidence'));
        read=0;walked=path;
      }
      if(read)nodes[path[read-1]].classList.remove('active');
      for(let j=read;j<n;j++)nodes[path[j]].classList.add('decoded');
      if(n&&!finish)nodes[path[n-1]].classList.add('active');
      const pieces=[];
      for(let j=Math.max(1,n-8);j<n&&!finish;j++){
        const a=path[j-1],b=path[j];
        if(b-a===target && b%cols>a%cols)pieces.push(line(a,b,j===n-1&&!quick?'tracing':''));
        else {
          const [x,y]=point(a),[x2,y2]=point(b);
          pieces.push('<path class="wrap" d="M'+x+' '+y+'l11 10 M'+x2+' '+y2+'l-11 -10"/>');
        }
      }
      for(const {a,b,j} of pairs){
        if(n>j||finish){
          nodes[a].classList.add('evidence');
          nodes[b].classList.add('evidence');
          pieces.push(line(a,b,'proofLine'));
        } else pieces.push(line(a,b,'future'));
      }
      if(stage===6&&n===249){
        const [x,y]=point(14*cols+3);
        const [rx]=point(14*cols+16);
        // The head is a filled triangle along the curve's last direction (control point to end), not part of the dashed line.
        const cx=x+140,cy=y-28,ex=x+15,ey=y,len=Math.hypot(ex-cx,ey-cy),ux=(ex-cx)/len,uy=(ey-cy)/len;
        const bx=ex-ux*10,by=ey-uy*10,f=v=>v.toFixed(1);
        pieces.push('<g class="shift"><rect x="'+(x-12)+'" y="'+(y-12)+'" width="24" height="24" rx="3"/><path d="M'+(rx-12)+' '+y+' Q'+cx+' '+cy+' '+f(bx)+' '+f(by)+'"/>'+
          '<path class="head" d="M'+f(bx-uy*5)+' '+f(by+ux*5)+'L'+ex+' '+ey+'L'+f(bx+uy*5)+' '+f(by-ux*5)+'Z"/></g>');
      }
      marks.innerHTML=pieces.join('');
      read=n;
    }
    // A paper read in place: write the letters found (symbol → letter, an object or a Map) under every copy of
    // their symbols, and empty the other lines. Returns the cells whose line got a new letter (after create, every
    // letter written is new), so a caller can ink in only what a move added. Cells with a letter get .keyed.
    function letters(found){
      const get=found instanceof Map?s=>found.get(s):s=>found?.[s],fresh=[];
      nodes.forEach((n,i)=>{
        const line=n.querySelector('.found'),v=get(sheet[i])||'';
        if(!line||line.textContent===v)return;
        line.textContent=v;n.classList.toggle('keyed',!!v);
        if(v)fresh.push(i);
      });
      return fresh;
    }
    // Give a class to these cells (indexes, an array or a Set) and take it from the rest: under the slip, a clash,
    // a pencil letter.
    function mark(cls,cells){
      const set=new Set(cells);
      nodes.forEach((n,i)=>n.classList.toggle(cls,set.has(i)));
    }
    return {sample,markPairs,clearSample,selected,trace,cell:i=>nodes[i],letters,mark};
  }
  // The name of a symbol of 01 by its shape, [Japanese, English] (undefined for other IDs).
  const name=v=>Object.hasOwn(names,v)?[...names[v]]:undefined;
  // One pair at the edge drawn both ways, for the Counting window (the owner, 12/21: the two lines of the counting
  // screens and the slanted line of the reading ones are the same pair). A paper of 2 rows of 5 cells at the paper's
  // own scale, its letters as dots: the pair from row 1, column 4 to row 2, column 2 (3 cells across, the right end of
  // row 1 going on at the left end of row 2), as two lines with their heads (run, head: the paper's own), "=", and as
  // one straight line from letter to letter, as Trace reading draws it (two columns back, so it shows as a slanted
  // line between the rings). The rings are drawn over the lines, as on the paper. The sheet is drawn a little larger
  // than the cells' area, as the paper's own lies around its cells.
  // label: what the figure shows, in one sentence.
  function edgeFigure(label){
    const cols=5,w=26*cols+10,h=62,pad=6,W=w+2*pad,H=h+2*pad,a=3,b=cols+1,xy=i=>[18+26*(i%cols),18+26*Math.floor(i/cols)];
    const [ax,ay]=xy(a),[bx,by]=xy(b);
    const sheet=lines=>'<rect class="sheet" x="'+(.5-pad)+'" y="'+(.5-pad)+'" width="'+(W-1)+'" height="'+(H-1)+'" rx="3"/>'+
      Array.from({length:2*cols},(_,i)=>i===a||i===b?'':'<circle class="dot" cx="'+xy(i)[0]+'" cy="'+xy(i)[1]+'" r="2.2"/>').join('')+lines+
      [a,b].map(i=>'<circle class="ring" cx="'+xy(i)[0]+'" cy="'+xy(i)[1]+'" r="'+RING+'"/><circle class="dot" cx="'+xy(i)[0]+'" cy="'+xy(i)[1]+'" r="2.6"/>').join('');
    const out=run(ay,-1,ax,null,w),back=run(by,-1,null,bx,w);
    return '<figure class="edgeFigure" role="img" aria-label="'+label+'"><svg viewBox="0 0 '+(2*W+32)+' '+H+'" aria-hidden="true">'+
      '<g class="twoLines" transform="translate('+pad+' '+pad+')">'+
        sheet('<g class="pair"><path class="line" d="'+out.d+back.d+'"/><path class="head" d="'+out.heads.concat(back.heads).join('')+'"/></g>')+'</g>'+
      '<path class="equals" d="M'+(W+8)+' '+(H/2-4)+'h16M'+(W+8)+' '+(H/2+4)+'h16"/>'+
      '<g class="oneLine" transform="translate('+(W+32+pad)+' '+pad+')">'+sheet('<g class="pair"><path class="line" d="M'+ax+' '+ay+'L'+bx+' '+by+'"/></g>')+'</g></svg></figure>';
  }
  return {create,count,icon,evidence,name,edgeFigure};
})();

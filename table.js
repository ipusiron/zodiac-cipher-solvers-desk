'use strict';
(() => {
const $=id=>document.getElementById(id);
const body=document.body;
const titleJa=document.title;
const storageKey='hlo.solverstable.preview.1';
const motionPref=matchMedia('(prefers-reduced-motion: reduce)');
// A screen worked by touch: instructions name touching, not hovering with a mouse or keys.
const coarse=()=>matchMedia('(pointer: coarse)').matches;
// The chapters, in one table. The practice letters in play order (Practice 1 to 4), then the finale. The numbers are
// what the record saves (stage, done), so 4, 5 and 6 mean what they meant in older records: 4 is Practice 1, 5 the
// telegram (now Practice 4), 6 the finale. 1 and 2 are the new Practices 2 and 3.
const PRACTICES=[4,1,2,5],STAGES=[...PRACTICES,6];
// How each paper hides its message: the order only, one symbol per letter, several symbols per letter, both, the finale.
const KIND={4:'order',1:'sub',2:'homo',5:'both',6:'finale'};
// Practices 2 and 3 keep the order of the letters. They are read where they stand, on the key desk (KeyDesk, post.js).
const keyLetter=n=>KIND[n]==='sub'||KIND[n]==='homo';
// Title, desk clock, the window's hour (body[data-hour], story.css), and the other letter offered once it is read.
// The practice clocks all come before the case files (19:30).
const CHAPTERS={
  4:{title:['海からの便り','A letter from the sea'],clock:'18:30',hour:'sea',post:0},
  1:{title:['灯台からの返事','A reply from the lighthouse'],clock:'18:45',hour:'dusk'},
  2:{title:['灯台の夜','Night at the lighthouse'],clock:'19:00',hour:'evening'},
  5:{title:['電信の記録','The telegram'],clock:'19:15',hour:'telegram',post:1},
  6:{title:['Z340　51年間の沈黙','Z340 · 51 years of silence'],clock:'03:00',hour:'03:00',post:2}
};
let storeOK=true, unreadable=false, staleRecord=false, failedMain=false, failedShelf=false;
let initialRaw,playerName='';
function generation(data){
  return typeof data?.generation==='string'&&/^[a-zA-Z0-9_-]{1,96}$/.test(data.generation)?data.generation:null;
}
function validDay(day){
  if(typeof day!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(day)||day.startsWith('0000'))return false;
  const d=new Date(day+'T00:00:00Z');
  return Number.isFinite(d.getTime())&&d.toISOString().slice(0,10)===day;
}
function completedOn(id){return saved.done.find(row=>row.id===id)?.date||t('日付不明','Date unknown')}
// filedKeys: the keys added to the archive (1 Z408, 2 Z340; CaseArchive), as stamps keeps the ink stamps.
// A shared language link takes precedence over the saved language and browser locale.
const linkedLanguage=new URLSearchParams(location.search).get('lang');
const browserLanguage=/^ja(?:-|$)/i.test(navigator.language||'ja')?'ja':'en';
let saved={lang:browserLanguage,posts:[],hiddenRuns:{},cardModes:{},shownScenes:{},latest:{},trials:{},hits:{},fixHints:{},caseHints:{},keyHints:{},memoRead:[],done:[],stage:4,calm:false,slow:false,basePace:'normal',showGuide:true,caseProgress:0,stamps:0,filedKeys:0,caseView:CaseNight.restore(),resumeCase:false};
// The hints the record names (hintLog), besides each chapter's three-step hint (hits): the two-step hints at the
// finale's three exceptions (fixHints, by letter) and the hints of the case files' guess on Z408 (caseHints, by
// move, sent by story.js through ctx.noteHint). Each keeps the most opened. The counts are the hints on screen.
// The record has no word of killing (as every path card), so the KILL slip is named the slip.
const fixHintMoves={249:[2,'15行目','row 15'],301:[2,'10行目の6字','the six in row 10'],307:[2,'最後の2行','the last two rows']};
const caseHintMoves={i:[1,'Iを書く記号','where to write I'],kill:[3,'札の位置','where the slip goes'],word:[2,'2〜5番目の語','the word for symbols 2–5']};
// The hints of Practices 2 and 3, kept as the case files' are (keyHints, by practice and by move, sent by KeyDesk through
// ctx.noteHint): how many steps each move's hint has, and its name in the record.
const keyHintMoves={
  1:{count:[3,'いちばん多い記号','the most common symbol'],slip:[3,'THEの札','the THE slip']},
  2:{count:[1,'いちばん多い記号','the most common symbol'],slip:[3,'LIGHTHOUSEの札','the LIGHTHOUSE slip'],th:[1,'TH?の予想','the guess on TH?']}
};
try {
  initialRaw=localStorage.getItem(storageKey);
  const s=JSON.parse(initialRaw);
  // Every chapter number must pass here: a record saved on a chapter left out would be dropped whole (language and
  // case files too). The gap records (trials, hiddenRuns, latest) belong to the chapters with gaps, 4, 5 and 6.
  if(s && STAGES.includes(s.stage) && Array.isArray(s.done) && s.hits) {
    if(generation(s))saved.generation=s.generation;
    if(Array.isArray(s.posts))saved.posts=[...new Set(s.posts.filter(id=>[0,1,2].includes(id)))];
    saved.stage=s.stage; if(s.lang==='ja'||s.lang==='en')saved.lang=s.lang;saved.showGuide=s.showGuide!==false;
    saved.brief=s.brief===true;
    saved.caseView=CaseNight.restore(s.caseView);
    saved.caseProgress=Number.isInteger(s.caseProgress)&&s.caseProgress>=0&&s.caseProgress<=8?s.caseProgress:0;
    // Preserve visits recorded before the separate ink stamps were added.
    saved.stamps=Number.isInteger(s.stamps)&&s.stamps>=0&&s.stamps<=15?s.stamps:
      [2,Infinity,5,7].reduce((mask,n,i)=>saved.caseProgress>=n?mask|(1<<i):mask,0);
    saved.resumeCase=s.resumeCase===true;
    saved.silent=s.silent===true;
    playerName=fromRecord(s);
    saved.basePace=s.basePace==='fast'?'fast':'normal';
    saved.calm=!!s.calm;saved.slow=s.slow===true;saved.intro=s.intro===true;saved.taught=s.taught===true;saved.telegramOpened=s.telegramOpened===true;
    for(const n of [4,5,6])if(Array.isArray(s.trials?.[n])){
      saved.trials[n]=[...new Set(s.trials[n].filter(g=>Number.isInteger(g)&&g>=1&&g<=30))];
    }
    for(const n of [4,5,6])if(Array.isArray(s.hiddenRuns?.[n])){
      saved.hiddenRuns[n]=[...new Set(s.hiddenRuns[n].filter(g=>Number.isInteger(g)&&g>=1&&g<=30))];
      const mode=s.cardModes?.[n];
      if(mode===1||mode===2)saved.cardModes[n]=mode;
    }
    for(const n of [4,5,6])if(Array.isArray(s.latest?.[n])){
      saved.latest[n]=s.latest[n].filter(g=>Number.isInteger(g)&&g>=1&&g<=30).slice(-3);
    }
    for(const row of s.done){
      if(!STAGES.includes(row?.id))continue;
      const date=validDay(row.date)?row.date:null;
      const existing=saved.done.find(d=>d.id===row.id);
      if(!existing)saved.done.push({id:row.id,date});
      else if(!existing.date&&date)existing.date=date;
    }
    for(const id of [4,5,6]){
      const list=s.shownScenes?.[id],valid=sceneStops(id).map(([n])=>n);
      if(Array.isArray(list)&&list.length<=valid.length&&list.every(n=>valid.includes(n))){
        saved.shownScenes[id]=[...new Set(list)];
      }
    }
    // The keys in the archive: 0 to 3 only, and only for letters solved here (Z408 read, the finale done), so that a
    // broken record cannot show a key before its letter is solved. A record from before the keys has none: they are
    // added from the scans' cards (D3), not by themselves.
    saved.filedKeys=Number.isInteger(s.filedKeys)&&s.filedKeys>=0&&s.filedKeys<=3?s.filedKeys:0;
    if(saved.caseProgress<2)saved.filedKeys&=~1;
    if(!saved.done.some(d=>d.id===6))saved.filedKeys&=~2;
    for (const k of STAGES)saved.hits[k]=[1,2,3].includes(s.hits[k])?s.hits[k]:0;
    for(const [moves,from,to] of [[fixHintMoves,s.fixHints,saved.fixHints],[caseHintMoves,s.caseHints,saved.caseHints],
      ...Object.entries(keyHintMoves).map(([n,moves])=>[moves,s.keyHints?.[n],saved.keyHints[n]={}])])
      for(const [k,[top]] of Object.entries(moves))if(Number.isInteger(from?.[k])&&from[k]>=1&&from[k]<=top)to[k]=from[k];
    // The practices whose sender's note has been read (2 and 3): they open at the first step.
    if(Array.isArray(s.memoRead))saved.memoRead=[...new Set(s.memoRead.filter(n=>Number.isInteger(n)&&keyLetter(n)))];
  }else if(initialRaw!==null)unreadable=true;
} catch {unreadable=true}
if(!unreadable)initialRaw=null;
if(linkedLanguage==='ja'||linkedLanguage==='en')saved.lang=linkedLanguage;
storeOK=!unreadable;
let stage=saved.stage,phase='cover',p=1,step=0,board,counts=[],focus=null,hint=0,paused=false,attempted=false;
let caseView=saved.caseView;
// The other letters (PostDesk) and the key desk of Practices 2 and 3 (KeyDesk, both in post.js) keep their own state.
let postState=null,keyState=null,showPath=false,seenSigns=[];
let folds=[],revealClick=null,readClick=null;
let retryMode=0,keyShown=false,lesson=0,blind=false,round=[],revealed=false,foundRuns=[],eeLines=[];
// A review with the peaks hidden keeps each gap's count back until its "Read on" is pressed (opened).
let opened=[];
let timer=0, idle=0, prior=0, trial=0, lines=[], original=false, lastProof='';
// The finale's reading chosen on the wrap page ([YOU ARE]) starts from letter 1 again, after the eleven letters read
// there (H5): letter 0 says so, and waits for Play so that it can be read (startReading, beat).
let retrace=false;
const t=(ja,en)=>saved.lang==='en'?en:ja;
const paper=()=>PAPERS[stage];
const calm=()=>motionPref.matches||saved.calm;
// Slow keeps the original longer rests. Fast shortens only ordinary letter gaps.
// Turning off the Slow shortcut restores the previously selected base speed.
const paceName=()=>saved.slow?'slow':saved.basePace;
const pace=(letter=true)=>saved.slow?2:(letter&&saved.basePace==='fast'?0.5:1);
// Practice 4 (the telegram, stage 5) follows what the player has met. fromP3: Practice 3 is solved, so its key is the
// one the player built. metHomophones: homophonic substitution has been met, in Practice 3 or at Z408's guess in the case
// files (caseProgress 2); the ? tiles and the guess on the second P are only for a player who has not (the owner's
// decision 4 of 2026-12-20 evening).
const fromP3=()=>hasDone(2);
const metHomophones=()=>hasDone(2)||saved.caseProgress>=2;
const brief=()=>stage===6&&saved.brief===true;
const play=(name,gain=1)=>Foley.play(name,gain);
const date=()=>{const d=new Date();return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')};
const title=n=>t(...CHAPTERS[n].title);
const safe=txt=>String(txt).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const announce=txt=>{$('announce').textContent=txt};
// A heading and its note, read aloud as two sentences. A heading that already ends one (a question, or a trailing
// ellipsis as in "PEOPLE ON…") gets no extra stop.
const said=(head,text)=>head+(/[?？!！。.…]$/.test(head.trim())?' ':t('。','. '))+text;
// " repeat" for one, " repeats" otherwise (English only; Japanese counts end in 回).
const repeatWord=n=>n===1?' repeat':' repeats';
// What a part of the page says aloud: its text without buttons, sliders, hidden parts and drawings,
// with a space before and after each block, so a note and the line next to it are not read as one word.
// The speaker's name in a speech bubble is followed by a colon, and so is a question's tag (予想しよう: V3-9). The tag on
// an answer is for the eyes only (aria-hidden, thAnswer), so it is not heard as a question there (V1-8); the answer, a
// block on screen, starts a sentence of its own. The count of the dotted pairs is a line of its own (huntTally).
function spoken(el){
  const copy=el.cloneNode(true);
  copy.querySelectorAll('button,input,select,[hidden],[aria-hidden="true"]').forEach(e=>e.remove());
  copy.querySelectorAll('.speech>b,.guessCall').forEach(e=>e.append(t('：',': ')));
  copy.querySelectorAll('p,div,small,dl,dt,dd,li,h2,h3,.speech>b,.guessCall,.guessAnswer,.numbers>strong,.some>span,.fixLabel,.type,.holdNote,.huntTally').forEach(e=>{e.prepend(' ');e.append(' ')});
  return copy.textContent.replace(/\s+/g,' ').replace(/ ([。、：.,:])/g,'$1').trim();
}
const hasDone=n=>saved.done.some(r=>r.id===n);
const logo='<img alt="" src="art/rose.svg">';
const icons={
 lamp:'<path d="M8 3h8M10 3v3c-7 7-5 11 2 11s9-4 2-11V3M9 17l-2 4h10l-2-4M12 14v-3"/>',
 audio:'<path d="M3 9h4l5-5v16l-5-5H3zM16 8q4 4 0 8m3-11q7 7 0 14"/>',
 silent:'<path d="M3 9h4l5-5v16l-5-5H3zM16 9l6 6m0-6-6 6"/>',
 box:'<path d="M3 9v11h18V9M2 4h20v5H2zM9 13h6"/>',
 motion:'<path d="M5 4l15 8-15 8z"/>',
 still:'<path d="M7 5v14M17 5v14" stroke-width="4"/>',
 loupe:'<circle cx="10" cy="10" r="6.5"/><path d="M15 15l6 6M7 10h6M10 7v6"/>',
 replay:'<path d="M3 10a9 9 0 1 1 2 8M3 4v6h6"/>',
 skip:'<path d="M4 5l11 7-11 7zM19 5v14"/>',
 next:'<path d="M5 12h15M13 5l7 7-7 7"/>',
 note:'<path d="M5 3h14v18H5zM9 7h6m-6 5h6m-6 5h3"/>',
 check:'<path d="M4 13l5 5L20 6"/>'
};
function icon(name){return '<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'+icons[name]+'</svg>'}
let audioUnavailable=false;
function motionNote(){
  return t('端末の設定で動きを減らしています。','Your device has reduced motion turned on.');
}
// Optional desk enhancements. A damaged add-on must never catch an exception from the game itself.
// A failed stylesheet request can still expose a CSSStyleSheet. Check an applied rule.
function deskStyleReady(name){
  return getComputedStyle(document.documentElement).getPropertyValue('--desk-'+name+'-ready').trim()==='1';
}
function optionalDesk(part,action){
  try{return action()}catch{console.warn('Day140 / '+part)}
}
let extraWarning=null,failedDesk=false,deskEvent=null,deskRevision=0;
let deskRecord;
function createDeskRecord(){
  extraWarning=null;
  return optionalDesk('record',()=>globalThis.DeskRecord?.create?.({
    saved,isCurrent:()=>unreadable?!staleRecord:currentRecord(),
    onWarning:message=>{extraWarning=message;queueMicrotask(storageNotice)},
    onFirst:event=>{deskEvent=event}
  }));
}
function clearDesk(){
  const key=storageKey+'.desk.v1';
  try{
    if(deskRecord?.erase)return deskRecord.erase()===true&&localStorage.getItem(key)===null;
    localStorage.removeItem(key);
    return localStorage.getItem(key)===null;
  }catch{return false}
}
function deskView(){
  const day=body.classList.contains('dawn');
  const held=phase==='case'?globalThis.DeskRecord?.caseId?.(caseView):
    stage===6&&['find','fold','read','done'].includes(phase)?1:null;
  return {phase,stage,caseView,held,paper:held!=null,day,hour:body.dataset.hour};
}
function deskBlock(name,value){
  optionalDesk('clock',()=>deskRecord?.block?.(name,value));
}
let deskGuide,deskActor=null,deskChapter;
function chapterSettings(){return {guide:saved.showGuide,animate:!calm(),muted:!!saved.silent}}
function cancelChapter(reason){optionalDesk('chapter',()=>deskChapter?.cancel(reason))}
function forward(go){
  return optionalDesk('chapter',()=>deskChapter?.next(go))??go;
}
function leaveMessage(){
  cancelChapter('text');
  announce('');
}
const openedPractices=new Set();
function refreshCompanion(view=deskView()){
  if(!deskGuide)return;
  const welcome=$('box').open&&$('box').dataset.view==='first';
  const quiet=!welcome&&($('box').open||phase==='read'||!!hint&&phase==='find'||
    !!document.querySelector('#deskEnding[open],.firstLight'));
  const page=welcome?'welcome':phase==='case'?[caseView.at,caseView.parts].join('-'):
    [stage,lesson,phase==='key'?keyState?.scene:''].join('-');
  const screen=phase+'/'+page;
  const paper=phase==='case'?document.querySelector('.slidingPacket'):$('deck');
  const flights=paper?.getAnimations?.().map(a=>a.finished)||[];
  deskActor=deskGuide.paint({phase,stage,screen,quiet,welcome,guide:saved.showGuide,motion:!calm(),
    mood:$('story').dataset.mood||'think',event:view.event,firstPractice:view.firstPractice,
    ready:flights.length?Promise.allSettled(flights):null,filled:keyState?.scene==='fill'});

}
function bindCompanion(){
  if(!deskStyleReady('gestures'))return;
  deskGuide=globalThis.DeskFamiliar?.bind?.();
  if(!deskGuide)return;
  // KeyDesk and the tutorial also replace a speech bubble without changing chapters.
  const observe=new MutationObserver(records=>{
    if(!records.some(r=>[...r.addedNodes,...r.removedNodes].some(n=>n.nodeType===1&&
      (n.matches('.memoGuide,#senderMemo,.keyTitle')||n.querySelector('.memoGuide,.keyTitle')))))return;
    optionalDesk('guide',()=>refreshCompanion());
  });
  observe.observe($('deck'),{subtree:true,childList:true});
}
function deskBefore(action){
  const painted=optionalDesk('record',()=>deskRecord?.begin?.(action,saved));
  return (firstPractice=false)=>deskAfter(painted,firstPractice);
}
function deskAfter(painted,firstPractice=false){
  deskRevision++;
  const view=deskView();
  deskEvent=null;
  const snapshot=optionalDesk('record',()=>{
    if(painted)painted(saved,view);
    else deskRecord?.sync?.(saved,view);
    return deskRecord?.snapshot?.();
  });
  view.event=deskEvent;
  const art=snapshot&&deskStyleReady('art')?
    optionalDesk('art',()=>globalThis.DeskArt?.paint?.(snapshot,view)):null;
  view.firstPractice=firstPractice;
  optionalDesk('guide',()=>refreshCompanion(view));
  if(view.event)optionalDesk('chapter',()=>deskChapter?.first(view.event,{
    ...art,actor:deskActor,next:view.event.type==='practice'?nextAfter(stage):null,
    quiet:phase==='recap'||$('box').open
  }));
}
// Render functions rebuild the tray after controls(). A committed action consumes this refresh.
function scheduleDesk(){
  const ticket=++deskRevision;
  queueMicrotask(()=>{if(ticket===deskRevision)deskAfter()});
}
function retireDesk(){
  removeKeepsake();
  optionalDesk('record',()=>deskRecord?.revoke?.());
  scheduleDesk();
}
window.addEventListener('focus',scheduleDesk);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)scheduleDesk()});

function storageNotice(){
  const audioNote=audioUnavailable?t('この環境では音なしで続けます。','Sound isn’t available here, so the desk will stay silent.'):'';
  const recordNote=[
    staleRecord?t('別のタブで記録が消されました。読み込み直してください','Progress was erased in another tab. Reload this page.'):
    failedMain?t('進み具合を消せませんでした。設定からもう一度お試しください。','Could not erase your progress. Try again in Settings.'):
    unreadable?t('記録を読み込めませんでした。上書きを止めています。','Could not read your progress. Saving has stopped to protect the record.'):
    !storeOK?t('この画面を閉じると、今回の変更は残りません。','Changes will be lost when you leave this page.'):'',
    failedDesk?t('机の追加記録を消せませんでした。設定からもう一度お試しください。','Could not erase extra desk details. Try again in Settings.'):
      extraWarning?t(extraWarning.ja,extraWarning.en):'',
    failedShelf?t('資料箱の閲覧位置を消せませんでした。設定からもう一度お試しください。','Could not clear the archive position. Try again in Settings.'):''
  ].filter(Boolean).join(' ');
  $('notice').textContent=[recordNote,audioNote].filter(Boolean).join(' ');
  if($('optionNotice'))$('optionNotice').textContent=[motionPref.matches?motionNote():'',audioNote,recordNote].filter(Boolean).join(' ');
}
function syncPreferences(){
  optionalDesk('card',()=>keepsake?.refresh?.({guide:saved.showGuide}));
  for(const [id,label,active] of [
    ['optionSound',t('効果音','Sound'),Foley.enabled],
    ['optionMotion',t('画面の動き','Motion'),!calm()],
    ['creature',t('案内役のミジンコを表示','Show the Daphnia guide'),saved.showGuide],
    // The same setting as the boxes in the case files and the finale (saved.brief). Off unless turned on.
    ['optionBrief',t('死や暴力に触れる全文を省き、要旨だけ読む','Read a summary instead of the full text about death and violence'),saved.brief===true]
  ]){
    const button=$(id);if(!button)continue;
    button.setAttribute('aria-pressed',String(active));
    button.innerHTML='<span>'+label+'</span><b aria-hidden="true">'+(active?'ON':'OFF')+'</b>';
  }
  document.querySelectorAll('#box [data-pace]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.pace===paceName())));
  // The same setting beside Play (H1): one switch, pressed while the replay is slow.
  if($('slow')){
    $('slow').setAttribute('aria-pressed',String(saved.slow));
    $('slow').textContent=t('ゆっくり','Slow');
    const speed=saved.basePace==='fast'?t('はやい','Fast'):t('ふつう','Normal');
    $('slow').title=saved.slow?t('解除すると「'+speed+'」に戻ります。','Turn off to return to '+speed+'.'):
      t('今の速さは「'+speed+'」です。','Current speed is '+speed+'.');
    $('slow').setAttribute('aria-description',$('slow').title);
  }
  const locked=motionPref.matches;
  $('motion').title=locked?motionNote():'';
  $('motion').setAttribute('aria-disabled',String(locked||phase==='enter'));
  if($('optionMotion'))$('optionMotion').disabled=locked;
}
// Keep the name in this browser's main record, outside the data passed to the
// progress tracker. A card's one-off signature never comes back through here.
function fromRecord(data){
  const value=data?.playerName;
  if(typeof value!=='string'||!value)return '';
  // Preserve the preference if the optional card script failed to load.
  if(!globalThis.DeskKeepsake?.validateName)return value;
  return globalThis.DeskKeepsake.validateName(value,saved.lang).text||'';
}
function currentName(){
  return globalThis.DeskKeepsake?.validateName&&!staleRecord?playerName:'';
}
function syncName(name){
  if(name===playerName)return;
  playerName=name;
  const field=$('playerName');
  if(field){
    field.value=currentName();
    field.removeAttribute('aria-invalid');
    $('playerError').textContent='';
  }
  optionalDesk('card',()=>keepsake?.refresh?.());
  if(!name)globalThis.DeskEnding?.resetName?.();
}
function playerField(){
  if(!globalThis.DeskKeepsake?.validateName)return '';
  return '<div class="playerField"><label for="playerName">'+
    t('机に向かう人の名前（任意・20文字まで）','Desk name (optional, up to 20 characters)')+'</label>'+
    '<textarea id="playerName" rows="1" dir="auto" wrap="off" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" enterkeyhint="done" aria-describedby="playerNote playerError"></textarea>'+
    '<small id="playerError" role="alert"></small><small id="playerNote">'+
    t('本名や連絡先は不要です。この端末に保存し、エンディングと記念カードに使います。',
      'No real name or contact details needed. Saved here for the credits and keepsake.')+'</small></div>';
}
function bindPlayerField(){
  const field=$('playerName');
  if(!field)return;
  const error=$('playerError');
  field.value=currentName();
  field.placeholder=t('空欄なら「あなた」','Leave blank for “You”');
  field.disabled=staleRecord;
  let composing=false;
  const messages={
    long:t('名前は20文字までです。','Use up to 20 characters.'),
    line:t('名前は改行せず、1行で入力してください。','Enter your name on one line.'),
    control:t('名前から制御文字を外してください。','Remove control characters from the name.'),
    bidi:t('文字の方向を変える制御文字を外してください。','Remove bidirectional controls from the name.'),
    invisible:t('見える文字を入力するか、空欄にしてください。','Enter visible characters or leave the field blank.'),
    fit:t('名前を短くするか、表示できない文字を外してください。','Shorten the name or remove unsupported characters.')
  };
  function update(){
    if(composing||staleRecord)return;
    const result=globalThis.DeskKeepsake.validateName(field.value,saved.lang);
    const message=result.error?(messages[result.error]||messages.fit):'';
    if(error.textContent!==message)error.textContent=message;
    field.setAttribute('aria-invalid',String(!!message));
    if(message||result.text===playerName)return;
    playerName=result.text;
    save(true);
  }
  field.addEventListener('compositionstart',()=>{composing=true});
  field.addEventListener('compositionend',()=>{composing=false;update()});
  field.oninput=ev=>{if(!ev.isComposing)update()};
  field.onblur=()=>{
    if(!composing&&!error.textContent)field.value=currentName();
    optionalDesk('card',()=>keepsake?.refresh?.());
  };
  field.onkeydown=ev=>{
    if(ev.key!=='Enter'||ev.isComposing||composing)return;
    ev.preventDefault();
    if(!error.textContent)($('begin')||$('close')).focus();
  };
}
// Compare again at write time, even if the storage event has yet to arrive.
function currentRecord(erasing=false,editingName=false){
  if(staleRecord||(!erasing&&unreadable))return false;
  const raw=localStorage.getItem(storageKey);
  if(unreadable&&raw===initialRaw)return true; // explicit confirmation for the same unreadable record
  const latest=JSON.parse(raw);
  if(generation(latest)!==generation(saved)){
    staleRecord=true;
    retireDesk();
    syncName('');
    if($('playerName')){$('playerName').value='';$('playerName').disabled=true}
    return false;
  }
  // Do not bring back a name cleared or changed in another tab on a routine save.
  if(!editingName&&!erasing&&(latest?.playerName??'')!==playerName)syncName(fromRecord(latest));
  return !unreadable;
}
function writeProgress(value,erasing=false,editingName=false){
  try{
    if(!currentRecord(erasing,editingName))return false;
    const encoded=JSON.stringify(!erasing&&playerName?{...value,playerName}:value);
    localStorage.setItem(storageKey,encoded);
    if(erasing&&localStorage.getItem(storageKey)!==encoded)return false;
    unreadable=false;
    return true;
  }catch{return false}
}
function save(editingName=false){
  // hiddenRuns holds the current attempt. Only the view (compare or selected) is extra.
  if(phase==='find'&&!lesson&&!keyLetter(stage)){
    if(blind&&retryMode&&saved.hiddenRuns[stage])saved.cardModes[stage]=retryMode;
    else delete saved.cardModes[stage];
  }else if(phase==='done'&&past.at(-1)?.phase!=='recap')delete saved.cardModes[stage];
  storeOK=writeProgress(saved,false,editingName===true);
  storageNotice();
  return storeOK;
}
window.addEventListener('storage',event=>{
  if(event.key!==null&&event.key!==storageKey)return;
  try{if(currentRecord())return}catch{}
  storeOK=false;storageNotice();
});
function toggleDay(dawn){body.classList.toggle('dawn',dawn)}
let keepsake=null;
function removeKeepsake(){
  optionalDesk('card',()=>keepsake?.destroy?.());
  keepsake=null;
}
function stop(){
  readClick=null;
  removeKeepsake();
  leaveMessage();
  optionalDesk('guide',()=>deskGuide?.companion.stop());
  deskBlock('manual',false);
  clearTimeout(timer);clearTimeout(idle);
  timer=idle=0;Foley.stop();
  // The key desk's line still to come is not said on the next page (V4-2).
  KeyDesk.stop();
  document.querySelectorAll('.traveler,.firstLight,.slidingPacket').forEach(e=>e.remove());
}
function scrollToStart(){window.scrollTo(0,0)}
// A small bookmark replaces the whole toolbar when it is well above the viewport.
const marker=$('deskMarker');
let coverPlace=null,backAt=-1,markerFrame=0,bookmarkTimer;
function updateMarker(){
  markerFrame=0;
  const inView=phase!=='cover'&&phase!=='enter'&&scrollY>210&&innerHeight>=420;
  if(!inView){marker.hidden=true;backAt=-1;return}
  if(Math.abs(scrollY-backAt)>48)backAt=-1;
  const welcome=backAt>=0&&saved.showGuide;
  const where=phase==='case'?CaseNight.name(caseView.at,t):
    phase==='recap'?t('振り返り','Your record'):phase==='post'?t('別の手紙','Other letters'):chapter(stage)+t('　',' · ')+title(stage);
  const label=welcome?t('読んでいたところに戻ったよ','You’re back where you left off'):where;
  const top=t('先頭へ ↑','Top ↑');
  if(marker.firstElementChild.textContent!==label)marker.firstElementChild.textContent=label;
  if(marker.lastElementChild.textContent!==top)marker.lastElementChild.textContent=top;
  marker.classList.toggle('withGuide',welcome);
  marker.hidden=false;
}
function queueMarker(){
  if(!markerFrame)markerFrame=requestAnimationFrame(updateMarker);
}
window.addEventListener('scroll',queueMarker,{passive:true});
window.addEventListener('resize',queueMarker);
marker.onclick=()=>{
  scrollToStart();
  document.querySelector('body>header').focus({preventScroll:true});
  marker.hidden=true;
};
// Navigation is for pages on the desk. A slider move or animation frame is not a page.
// Keep the reading position in memory. Revisiting a page never grants a new solve.
const past=[],future=[];
let rejected=false;
function currentTranslation(){
  if(phase==='key'&&!lesson&&keyState?.scene==='done')return $('lesson').querySelector('.translation');
  if(phase==='done')return $('conclusion').querySelector('.translation');
}
function snapshot(){
  return {phase,stage,caseView,folds:[...folds],postState:phase==='post'?PostDesk.copy(postState):null,keyState:phase==='key'&&keyState?KeyDesk.copy(keyState):null,showPath,seenSigns:[...seenSigns],retryMode,lesson,keyShown,revealed,eeLines,foundRuns:[...foundRuns],p,prior,trial,attempted,rejected,blind,round:[...round],opened:[...opened],
    hint,focus,step,original,retrace,translated:currentTranslation()?.open,
    hunted:phase==='read'?[...hunted]:[],
    straight:!!$('straight')?.open,ledger:!!document.querySelector('#ledger .trials[open]'),
    records:[...document.querySelectorAll('#memory .trials[open]')].map(el=>el.dataset.forLetter),
    reviews:[...document.querySelectorAll((phase==='recap'?'#memory':'#after')+' .sceneReview[open]')].map(el=>el.dataset.review),
    fromReview:past.at(-1)?.phase==='recap',
    reviewTarget:document.activeElement.closest('.sceneReview')?.dataset.review,
    sceneTarget:document.activeElement.dataset.scene};
}
function restorePanels(v){
  const translation=currentTranslation(),list=$('ledger').querySelector('.trials');
  if(translation&&v.translated!==undefined)translation.open=v.translated;
  if(phase==='fold')$('straight').open=v.straight;
  if(phase==='find'&&!lesson&&list)list.open=v.ledger;
  if(phase==='recap')$('memory').querySelectorAll('.trials').forEach(el=>el.open=v.records.includes(el.dataset.forLetter));
  if(phase==='recap'||phase==='done'){
    const panel=phase==='recap'?$('memory'):$('after');
    panel.querySelectorAll('.sceneReview').forEach(el=>{
      el.open=v.reviews.includes(el.dataset.review);
      if(el.open&&el.dataset.review===v.reviewTarget&&v.sceneTarget){
        const origin=el.querySelector('[data-scene="'+v.sceneTarget+'"]');
        origin?.focus({preventScroll:true});
        origin?.scrollIntoView({block:'center',behavior:'instant'});
      }
    });
  }
}
// The name of a page on the desk, for the history buttons. The other letters are named as on the record (別の手紙).
// A practice page is its chapter and its step: the sender's note in every practice, the steps of Practice 1 (lessons),
// the key desk's own steps in Practices 2 and 3 (KeyDesk.stepName), and the pages of the desk with gaps.
function pageName(v){
  if(v.phase==='case')return CaseNight.name(v.caseView.at,t);
  if(v.phase==='post')return t('別の手紙','Other letters');
  if(v.phase==='recap')return t('振り返り','Your record');
  return chapter(v.stage)+t(' ',' · ')+(v.lesson==='memo'?t('差出人のメモ','Sender’s note'):v.phase==='key'?KeyDesk.stepName(v.keyState,t):
    v.lesson===2?(v.revealed?t('EEの数え方','Counting EE'):t('EEEの問い','EEE question')):v.lesson?t('手順','Lesson')+' '+v.lesson:
    v.phase==='fold'?t('折り返し','Wrap point'):v.phase==='done'?t('解読した手紙','Solved letter'):v.phase==='read'?t(v.step+'文字目','Letter '+v.step):t('間隔','Gap ')+v.p);
}
function updateNav(){
  $('historyNav').hidden=phase==='cover'||phase==='enter';
  $('historyNav').setAttribute('role','group');
  $('historyNav').setAttribute('aria-label',t('見たページを移動','Previously viewed pages'));
  for(const [id,stack,back] of [['pageBack',past,true],['pageForward',future,false]]){
    const button=$(id),view=stack.at(-1);
    const action=back?t('戻る','Back'):t('進む','Forward');
    button.disabled=!view;
    const empty=back?t('最初の画面です','This is the first page'):t('戻った後に使えます','Available after going back');
    // One string for the tooltip and for speech (rB-R1: a title that differs from the name is read out after it). Commas,
    // not the middle dot, which a screen reader may read out as a symbol.
    const label=(action+t('、',', ')+(view?pageName(view):empty)).replaceAll(' · ',', ');
    button.title=label;
    button.setAttribute('aria-label',label);
    const text='<span>'+action+'</span>';
    button.innerHTML=back?icon('next')+text:text+icon('next');
  }
}
function remember(){
  if(phase==='enter'||phase==='cover')return;
  past.push(snapshot());
  if(past.length>64)past.shift();
  future.length=0;updateNav();
}
function revisit(from,to){
  if(!from.length)return;
  to.push(snapshot());
  const v=from.pop();
  stop();
  ({phase,stage,caseView,folds,postState,keyState,showPath,seenSigns,retryMode,lesson,keyShown,revealed,eeLines,foundRuns,p,prior,trial,attempted,rejected,blind,round,hint,focus,step,original}=v);
  opened=v.opened||[];retrace=!!v.retrace;
  // Only restore marks that belong to this replay, even when returning to a different step.
  hunted=phase==='read'&&pairHunts[stage]?huntPairs(pairHunts[stage]).map(x=>x.k).filter(k=>v.hunted.includes(k)):[];
  paused=phase==='read';
  // These views have no saved resume point of their own. Keep the one on the cover.
  if(phase==='recap'){recap();restorePanels(v);return}
  if(phase==='post'){renderPost(true);return}
  if((phase==='read'||phase==='done')&&past.at(-1)?.phase==='recap'&&v.fromReview){
    toggleDay(phase==='done'&&stage===6);renderDesk();
    if(phase==='done'){$('beat').tabIndex=-1;$('beat').focus();return}
    $('jump').focus({preventScroll:true});
    $('scenes').scrollIntoView({block:'center',behavior:'instant'});return;
  }
  saved.stage=stage;
  if(phase==='case'){renderCase(true);return}
  saved.resumeCase=false;save();
  if(phase==='find'&&!lesson){
    if(blind)saved.hiddenRuns[stage]=[...round];
    else delete saved.hiddenRuns[stage];
  }
  counts=Array.from({length:30},(_,i)=>Ink.count(paper().sheet,i+1).total);
  toggleDay(phase==='done'&&stage===6);
  if(stage===4&&phase==='find'&&!lesson)saved.taught=true;
  if(phase==='done')delete saved.hiddenRuns[stage];
  save();renderDesk();waitForHint();
  restorePanels(v);
  if(phase==='done'&&document.activeElement.closest('#after .sceneReview'))return;
  // The key desk's step heading is #teachTitle, as in the lessons of Practice 1.
  const heading=lesson==='memo'?$('paperTitle'):lesson||phase==='key'?$('teachTitle')||$('paperTitle'):phase==='find'?$('question'):phase==='fold'?$('foldTitle'):$('beat');
  heading.tabIndex=-1;heading.focus({preventScroll:true});
  scrollToStart();
  if(innerWidth<770&&lesson!==1&&lesson!=='memo'){
    if(phase==='read')$('deck').scrollIntoView();
    else if(phase==='fold')$('foldTitle').scrollIntoView({block:'start'});
    else if(phase==='done')$('beat').scrollIntoView({block:'start'});
    else if(lesson)alignLesson();
    else if(!hint&&focus===null)$('deck').querySelector('.notebook').scrollIntoView();
  }
  play('paper',.5);
}
$('pageBack').onclick=()=>revisit(past,future);
$('pageForward').onclick=()=>revisit(future,past);
function controls(){
  optionalDesk('chapter',()=>deskChapter?.configure(chapterSettings()));
  updateNav();
  for(const id of ['archive','motion','lang'])$(id).disabled=phase==='enter';
  const isCover=phase==='cover'||phase==='enter';
  document.documentElement.lang=saved.lang;
  $('repos').textContent=t('GitHub · ゾディアック暗号解読机 ↗','GitHub · Zodiac Cipher Solver’s Desk ↗');
  document.querySelector('.outbound a:first-child').href=t('https://hackinglab.online/','https://hackinglab.online/?lang=en');
  document.querySelectorAll('.outbound a').forEach(a=>{
    a.title=t('新しいタブで開く','Opens in a new tab');
    a.setAttribute('aria-label',a.textContent.replace(' ↗','').replaceAll(' · ',', ')+t('、',', ')+a.title);
  });
  document.title=t(titleJa,'Zodiac Cipher Solver’s Desk');
  $('gameName').textContent=document.title;
  $('titleHome').hidden=isCover;
  $('homeLabel').textContent=t('表紙へ','Title page');
  body.classList.toggle('calm',calm());
  if(calm()){
    document.querySelectorAll('.slidingPacket,.firstLight').forEach(el=>el.remove());
    document.querySelectorAll('.keyShelf .arriving').forEach(el=>el.classList.remove('arriving'));
    KeyDesk.dryInk();
  }
  body.classList.toggle('opening',isCover);
  if(isCover){marker.hidden=true;backAt=-1}
  else queueMarker();
  body.classList.toggle('reading',phase==='read');
  body.classList.toggle('finale',phase==='recap');
  $('sound').hidden=isCover;
  $('topSettings').disabled=phase==='enter';
  $('topSettings').textContent=isCover?t('記録','Progress'):t('設定','Settings');
  $('topSettings').title=isCover?t('記録の保存先と消去','Where progress is saved and how to erase it'):t('設定と記録','Settings & progress');
  for(const [id,label,symbol,active] of [
    ['sound',t('音','Sound'),Foley.enabled?'audio':'silent',Foley.enabled],
    ['motion',t('動き','Motion'),calm()?'still':'motion',!calm()]
  ]){
    const button=$(id);
    button.innerHTML=icon(symbol)+'<span>'+label+'</span><span class="onOff" aria-hidden="true">'+(active?'ON':'OFF')+'</span>';
    button.setAttribute('aria-pressed',String(active));
  }
  $('lang').textContent=t('EN','JA');
  $('lang').setAttribute('aria-label',t('EN, Switch to English','JA、日本語に切り替える'));
  $('archive').innerHTML=icon('box')+t('資料箱','Archive');
  $('game').hidden=isCover||phase==='recap'||phase==='post';
  $('story').hidden=phase!=='case';
  $('deck').hidden=phase==='case';
  $('post').hidden=phase!=='post';
  body.dataset.hour=isCover?'cover':phase==='case'?CaseNight.night(caseView.at):deskHour()||CHAPTERS[stage].hour;
  $('cover').hidden=!isCover;$('memory').hidden=phase!=='recap';
  syncPreferences();
  storageNotice();
  scheduleDesk();
}
function sound(on) {
  const ok=Foley.enable(on);
  audioUnavailable=on&&!ok;
  saved.silent=!Foley.enabled;
  save();
  controls();
}
function cover(){
  announce('');
  past.length=future.length=0;
  stop();audioUnavailable=false;phase='cover';toggleDay(false);controls();
  const glyphs=[...PAPERS[6].sheet.slice(0,170)].map(Ink.icon).join('');
  const destination=saved.resumeCase?CaseNight.name(saved.caseView.at,t):saved.intro?chapter(saved.stage):'';
  const restartStep=!saved.resumeCase&&keyLetter(saved.stage)&&saved.memoRead.includes(saved.stage)&&!hasDone(saved.stage);
  const resumeLabel=restartStep?t('この練習の手順1から','Restart this practice at step 1'):t('前回の続き','Pick up where you left off');
  const resume=destination?'<div id="resumePlace"><span>'+resumeLabel+'</span><strong>'+safe(destination)+'</strong></div>':'';
  const startSound=resume?t('音ありで再開','Resume with sound'):t('音ありで始める','Start with sound');
  const startQuiet=resume?t('音なしで再開','Resume in silence'):t('音なしで始める','Start in silence');
  $('cover').innerHTML='<div class="packet"><div class="underlay"></div><div class="cipherpeek">'+glyphs+'</div>'+
  '<article class="paper invitation"><div class="border"><div class="rubber">SAN FRANCISCO<br><em>NOV 8</em><br>1969</div>'+
  '<div class="wax">'+logo+'</div>'+
  '<div class="eyebrow">THE ZODIAC CIPHERS &nbsp; / &nbsp; 1969 – 2020</div>'+
  '<h1 lang="en">Zodiac Cipher<span>Solver’s Desk</span></h1>'+
  '<p class="subtitle">'+safe(t(titleJa,'A night at the desk'))+'</p>'+
  '<div class="divider"><i></i>✦<i></i></div>'+
  (resume||'<p class="hook">'+t('新聞社に届いた4通の暗号文。<br>その1通は51年間、謎のままでした。','Four ciphers sent to the press.<br>One took 51 years to read.')+'</p>')+
  '<div class="start"><button id="light">'+icon('lamp')+startSound+'</button><button id="quiet">'+icon('silent')+startQuiet+'</button></div>'+
  // Z408 is not named yet on the cover: the case files explain the numbers after Z. "要旨" stays on one line
  // where word-break:auto-phrase is not supported (Firefox, WebKit).
  '<p class="disclaimer">'+t('練習の手紙は創作で、事件の4通とは別のものです。実際の手紙には死や暴力の記述があります。事件編の1通目と最終章は、<span class="unbroken">要旨だけ</span>に切り替えて読めます。','The practice letters are fictional and are not among the four real letters. The real letters mention death and violence. You can switch to a summary for the first case letter and for the finale.')+'</p>'+
  '<small class="edition">'+(resume?(restartStep?t('この練習は手順の途中では保存されません','Individual steps aren’t saved for this practice'):t('音を選ぶと、前回の続きが開きます','Choose a sound option to resume')):t('次に、練習か事件編を選びます','Next, choose practice or case files'))+
  '</small></div></article></div>';
  $(saved.silent?'quiet':'light').classList.add('primary');
  const caption=$('cover').querySelector('.edition');
  caption.id='coverNext';
  for(const id of ['light','quiet'])$(id).setAttribute('aria-describedby',resume?'resumePlace':'coverNext');
  $('light').onclick=()=>enter(true);$('quiet').onclick=()=>enter(false);
}
function returnToCover(){
  // Only keep a position in this tab, for the same case scene and layout.
  coverPlace=phase==='case'&&scrollY>0?{at:caseView.at,lang:saved.lang,width:innerWidth,top:scrollY}:null;
  cover();scrollToStart();
  const choice=$(saved.silent?'quiet':'light');
  choice.focus({preventScroll:true});
  const rect=choice.getBoundingClientRect();
  if(rect.top<6||rect.bottom>innerHeight-6)choice.scrollIntoView({block:'center'});
}
$('titleHome').onclick=returnToCover;
function enter(on){
  if(phase!=='cover')return;
  // Dismissing the welcome card must not start a chapter.
  if(!saved.intro&&!saved.resumeCase){dialog('first',$(on?'light':'quiet'));return}
  lightDesk(on);
}
function lightDesk(on,caseFirst=false){
  phase='enter';sound(on);play('light');
  body.classList.add('ignite');
  $('light').disabled=$('quiet').disabled=true;
  clearTimeout(timer);
  timer=setTimeout(()=>{
    body.classList.remove('ignite');
    saved.intro=true;
    if(caseFirst){openCase({at:'intro',parts:0});return}
    if(saved.resumeCase){
      const place=coverPlace;
      coverPlace=null;
      openCase(saved.caseView,true);
      if(place&&place.at===caseView.at&&place.lang===saved.lang&&place.width===innerWidth){
        window.scrollTo(0,place.top);
        backAt=scrollY;
        clearTimeout(bookmarkTimer);
        bookmarkTimer=setTimeout(()=>{backAt=-1;queueMarker()},4200);
        updateMarker();
        if(!marker.hidden){
          marker.focus({preventScroll:true});
          announce(marker.firstElementChild.textContent);
        }
      }
      return;
    }
    openStage(saved.stage,true);play('seal',.74);
  },calm()?0:870);
}
function chapter(n){
  const k=PRACTICES.indexOf(n)+1;
  return n===6?t('最終章','Finale'):t('練習'+k,'Practice '+k);
}
// The chapter after a solved practice. After the case files, before the finale: Practices 1 and 4, which the finale
// uses, then the finale (the case files suggest only those two, story.js). Otherwise the next practice not yet solved,
// in play order, then the case files. Practices 2 and 3 stay open from their envelopes at any time.
function nextAfter(n){
  if(saved.caseProgress>=8&&!hasDone(6))return [4,5].find(s=>!hasDone(s))??6;
  return PRACTICES.slice(PRACTICES.indexOf(n)+1).find(s=>!hasDone(s))??'case';
}
// The button that leads there, and what it opens.
function nextLabel(target){
  return target===6?t('最終章へ　Z340をもう一度開く','Continue to the Z340 finale'):target==='case'?t('事件編　4通の暗号文へ','Case files · Four ciphers'):
    chapter(target)+t('　',' · ')+title(target);
}
function openNext(target){
  if(target==='case')openCase({at:'intro',parts:0});
  else openStage(target);
}
// On the way from the case files to the finale, a line above that button says Practices 2 and 3 are still there.
function nextNote(){
  return saved.caseProgress>=8&&!hasDone(6)&&!(hasDone(1)&&hasDone(2))?
    t('練習2・3（記号を英字に戻す練習）は、封筒からいつでも開けます。','You can open Practices 2 and 3 (turning symbols back into letters) from the envelopes at any time.'):'';
}
// The desk clock never runs backward. The practice letters keep 18:30, 18:45, 19:00 and 19:15, before the case files
// (19:30 to 03:00). Practice opened after the case files have gone past their first page shows the time of the furthest
// case scene reached instead (story.js keeps one clock per scene, and the scenes' steps only grow), and the window
// follows that time. '' means the letter's own time.
const caseScenes=['intro','papers','crib','hardens','hold','name','nameNote','letter','map','return'];
function deskHour(){
  if(stage===6||saved.caseProgress<1)return '';
  return CaseNight.night(caseScenes.filter(at=>CaseNight.step(at)<=saved.caseProgress).at(-1));
}
const finaleComplete=()=>hasDone(6);
function caseLog(){return CaseNight.register(t,saved.caseProgress,finaleComplete())}
function markFile(i){
  const painted=deskBefore('stamp');
  saved.stamps|=1<<i;
  save();
  play('stamp');
  if(phase==='case')trayCount();
  announce(['Z408','Z340','Z13','Z32'][i]+t('を調査済みにしました。',' marked as reviewed.'));
  return painted;
}
function trayCount(){
  const tag=$('fileCount');
  if(!tag)return;
  const n=[1,2,4,8].filter(bit=>saved.stamps&bit).length;
  tag.hidden=n===0&&caseView.at==='intro';
  tag.textContent=t('調査済 ','Reviewed ')+n+' / 4';
  tag.dataset.complete=String(n===4);
}
function letterTray(){
  const inCase=phase==='case';
  const parked=inCase&&['name','nameNote','letter','map'].includes(caseView.at);
  const finalReady=saved.caseProgress>=8||stage===6||hasDone(6)||tried(6).length>0;
  function envelope(id,kicker,name,current,done){
    return '<button class="letter" '+id+(current?' aria-current="step"':'')+'><span class="mail"><i>'+(done?icon('check'):'')+
      '</i></span><span><small>'+kicker+'</small> <span class="envTitle">'+name+'</span>'+(done?'<span class="sr">'+t(' 完了',' Complete')+'</span>':'')+'</span></button>';
  }
  // A Japanese title may wrap only between phrases, after its last の (table.css keeps the words whole).
  const phrase=s=>saved.lang==='ja'?s.replace(/の(?=[^の]+$)/,'の<wbr>'):s;
  const practice=n=>envelope('data-doc="'+n+'"',chapter(n),phrase(title(n)),!inCase&&stage===n,hasDone(n));
  $('letters').setAttribute('aria-label',t('封筒を選ぶ','Choose a letter'));
  // Four practice letters, the case files, then the finale once it can be opened, in the case files too (H17), unless
  // Z340 is set aside there for a while (parked: the envelope the scan returns from). Narrower screens put them in two
  // rows (table.css).
  $('letters').innerHTML=PRACTICES.map(practice).join('')+
    // 4通 stays whole in the envelope's name (a narrow envelope broke it in Firefox at 320).
    envelope('id="dossiers"',t('事件編','Case'),phrase(t('<span class="unbroken">4通</span>の暗号文','Four ciphers')),inCase,saved.stamps===15)+
    (parked?envelope('id="parked"',t('保留・資料を見る','Set aside · View scan'),'Z340 '+icon('loupe'),false,false):
      finalReady?envelope('data-doc="6"',chapter(6),'Z340',!inCase&&stage===6,hasDone(6)):'');
  $('letters').dataset.count=$('letters').children.length;
  if(inCase||saved.stamps){
    const tag=document.createElement('span');
    tag.id='fileCount';
    $('dossiers').append(tag);trayCount();
  }
  $('jumpEnd')?.remove();
  if(phase==='done'&&stage===6){
    const btn=document.createElement('button');
    btn.id='jumpEnd';btn.textContent=brief()?t('夜明け　要旨を読む ↓','Dawn · Read the summary ↓'):t('夜明け　全文を読む ↓','Dawn · Read the letter ↓');
    $('letters').before(btn);
    btn.onclick=()=>{$('beat').tabIndex=-1;$('beat').focus({preventScroll:true});$('beat').scrollIntoView({block:'start'})};
  }
  $('letters').querySelectorAll('[data-doc]').forEach(btn=>btn.onclick=()=>{
    if(!inCase&&+btn.dataset.doc===stage)return;
    openStage(+btn.dataset.doc);
  });
  $('dossiers').onclick=()=>{
    if(inCase){dialog('intro',$('dossiers'));return}
    openCase(saved.caseProgress>=8||hasDone(6)?{at:'intro',parts:0}:saved.caseView);
  };
  if(parked){
    $('parked').title=t('資料箱でZ340を見る','View Z340 in the archive');
    $('parked').setAttribute('aria-label',$('parked').title);
    $('parked').onclick=()=>inspectCase(1,0,$('parked'));
  }
}
function inspectCase(i,part,btn){
  btn.focus({preventScroll:true});
  dialog('archive',btn,[i,part]);
}
// The keys of the solved letters in the archive (D1-D6; CaseArchive): 0 Z408, once its message is read (caseProgress 2,
// as the record's "main text solved"), 1 Z340, once the finale is done. A key goes in from its letter's page (#caseKey,
// #finaleKey) or from its scan's card in the box (an older record, D3), never by itself.
const keyReady=i=>i===0?saved.caseProgress>=2:hasDone(6);
// While the dawn's first light is on (finish): the key arrives without its motion and its sound (R07).
const dawning=()=>!!document.querySelector('.firstLight');
// The record first (DESK 3.2): the key's bit, saved. True when the key went in now. The letter's button on the page under
// the window says from now on where the key is (D6).
function fileKey(i){
  const bit=1<<i;
  if(!keyReady(i)||saved.filedKeys&bit)return false;
  saved.filedKeys|=bit;save();
  const button=$(['caseKey','finaleKey'][i]);
  if(button)button.querySelector('span').textContent=CaseArchive.keyLabel(t,i,true);
  return true;
}
// The letter's button: the archive opens at the key's Key tab, the first time with the key arriving on its shelf, after
// that at once. Closing the window brings the focus back to the button (dialog, by its id).
function openKey(i,btn){
  if(!keyReady(i))return;
  dialog('archive',btn,[6+i,0,fileKey(i)?'arrive':'key']);
}
// The Solution tab of a key (3.4): Z408's from the case files (CaseNight.result), Z340's in the words of the dawn. The
// summary setting is read as the case files read it (saved.brief; brief() is for the finale's own pages). For Z340 the
// summary is as at dawn: no English at all, only how much of each section read as English, all of it (G3, R19). No ids
// here: the dawn's own counts may be on the page under the window (R06), so the counts are named by aria-label.
function keyResult(i){
  const short=saved.brief===true;
  if(i===0)return CaseNight.result(t,short);
  const {text,order,cols}=PAPERS[6],size=[0,0,0];
  order.forEach(cell=>{const row=Math.floor(cell/cols);size[row<9?0:row<18?1:2]++});
  const counts=t('英語として読めた文字（区画ごと）','Letters read as English, by section');
  if(short)return '<section class="bookResult"><h3 class="bookHead" tabindex="-1">'+t('手紙の要旨','Summary')+'</h3><p>'+finaleGist()+'</p>'+
    '<p>'+t('要旨だけ読む設定なので、英文の代わりに、英語として読めた文字の数を区画ごとに出します。','Because the summary setting is on, the number of letters read as English in each section is shown instead of the English text.')+'</p>'+
    '<div class="briefTally bookTally"><div class="tally" role="group" aria-label="'+counts+'"><span class="tallyHead" aria-hidden="true">'+counts+'</span>'+tallyItems(size,size)+'</div></div>'+
    '<button type="button" class="textLink" data-brief="off">'+t('死や暴力に触れる全文を表示する','Show the full text about death and violence')+'</button></section>';
  return '<section class="bookResult"><h3 class="bookHead" tabindex="-1">'+t('Z340の全文','The full Z340 message')+'</h3>'+
    '<p class="caseWarning">'+t('死や暴力に触れる文です。語の区切りは補い、つづりは書き手のとおりに残しています。','It mentions death and violence. Spaces between words were added, and the spelling is kept as written.')+'</p>'+
    '<button type="button" class="textLink" data-brief="on">'+t('要旨だけにする','Show summary only')+'</button>'+
    '<p class="bookText" lang="en">'+safe(text)+'</p>'+
    // The dawn's note under the text, in words that hold in the window: LIFE IS is read where the desk reads it.
    '<p class="bookSpell">'+t('FAN や BECAASE などは、書き手が書いたとおりのつづりです。LIFE IS は、この机の読み順どおり、最後の2行の前で読んでいます。',
      'FAN, BECAASE and other misspellings are kept as the writer wrote them. LIFE IS is read where this desk’s reading order puts it, before the last two rows.')+'</p>'+
    translation(6)+'<p>'+finaleNote()+'</p></section>';
}
function setSummary(on){
  // Retire the previous reading mode's live message before rendering or issuing any new status.
  announce('');saved.brief=on;save();
}
// The page under Settings or the archive follows the summary setting at once: the case scene, the finale's pages (drawn
// again, so nothing past letter 91 stays on screen in the summary setting), or the boxes on the finale's pages.
function applyBrief(){
  if(phase==='case')renderCase(false);
  else if(stage===6&&(phase==='read'||phase==='done'))renderDesk();
  else{
    for(const id of ['brief','briefFold'])if($(id))$(id).checked=brief();
    toTableLabel();
    if(phase==='recap'){
      const old=$('memory').querySelector('[data-review="6"]');
      if(old){
        const open=old.open;
        old.outerHTML=reviewList(6);
        const fresh=$('memory').querySelector('[data-review="6"]');
        fresh.open=open;bindReview(fresh.parentElement);
      }
    }
  }
}
function deskFoot(){
  $('foot').innerHTML='<button id="backCover">'+t('表紙に戻る','Title page')+'</button><button id="how">'+t('事件の背景と遊び方','Background & guide')+'</button><button id="settings">'+t('設定と記録','Settings & progress')+'</button>';
  $('settings').setAttribute('aria-haspopup','dialog');
  if(phase==='case'){
    const link=document.createElement('button');
    link.type='button';link.id='caseArchive';link.textContent=t('資料箱','Archive');
    link.setAttribute('aria-haspopup','dialog');
    link.onclick=()=>dialog('archive',link);
    const timeline=link.cloneNode(false);
    timeline.id='caseTimeline';timeline.textContent=t('事件年表','Case timeline');
    timeline.onclick=()=>dialog('timeline',timeline);
    $('how').after(link,timeline);
  }
  $('backCover').onclick=returnToCover;
  $('how').onclick=()=>dialog('intro');$('settings').onclick=()=>dialog('options');
}
function openCase(state,resume=false){
  if(!state?.at){openStage(6);return}
  const prev=phase==='case'?caseView.at:'';
  // The preface and the introduction share a scene name, but they are two pages.
  const same=prev===state.at&&!(state.at==='intro'&&caseView.parts!==(state.parts||0));
  const move=prev==='hold'&&state.at==='name'||prev==='map'&&state.at==='return';
  const from=move&&document.querySelector(prev==='hold'?'.caseObject .caseScan':'#parked')?.getBoundingClientRect();
  remember();stop();phase='case';
  caseView=CaseNight.restore(state);
  const painted=deskBefore(resume?'sync':'open');
  renderCase(true,same);
  if(move&&!calm()&&from){
    const dock=prev==='hold'?$('parked'):document.querySelector('.returnPacket .mail');
    const box=dock.getBoundingClientRect();
    const startX=from.left+from.width/2-box.left-box.width/2;
    const y=prev==='hold'?Math.min(innerHeight*.5,Math.max(165,from.top+from.height/2)):Math.max(42,from.top+from.height/2);
    const startY=y-box.top-box.height/2;
    const slip=document.createElement('span');
    slip.className='mail slidingPacket';
    slip.setAttribute('aria-hidden','true');
    slip.innerHTML='<i></i><b>Z340</b>';
    document.body.append(slip);
    const x=box.left+(box.width-slip.offsetWidth)/2,top=box.top+(box.height-slip.offsetHeight)/2;
    const end=box.width/slip.offsetWidth;
    const scale=prev==='hold'?1.14:Math.max(from.width/slip.offsetWidth,.45);
    const place=(dx,dy,deg,z)=>'translate('+(x+dx)+'px,'+(top+dy)+'px) rotate('+deg+'deg) scale('+z+')';
    const fly=slip.animate([
      {transform:place(startX,startY,-8,scale),opacity:0},
      {transform:place(startX*.97,startY*.96,-6,scale),opacity:1,offset:.14},
      {transform:place(startX*.47,startY*.43-24,5,(scale+end)*.58),offset:.54},
      {transform:place(0,0,prev==='hold'?3:-4,end),opacity:1,offset:.94},
      {transform:place(0,0,0,end),opacity:0}
    ],{duration:1050,easing:'cubic-bezier(.24,.66,.34,1)'});
    fly.onfinish=fly.oncancel=()=>slip.remove();
    dock.animate([{opacity:.1},{opacity:.15,offset:.65},{opacity:1}],{duration:1030});
    document.querySelector('.lamp').animate([{opacity:1},{opacity:.48},{opacity:1}],{duration:800});
  }
  play(same?'seal':'page');
  if(move||state.at==='hold')play('watch',.8);
  painted();
}
function renderCase(moveFocus,same=false){
  saved.resumeCase=true;saved.caseView=caseView;
  saved.caseProgress=Math.max(saved.caseProgress,CaseNight.step(caseView.at));
  save();toggleDay(false);controls();letterTray();deskFoot();
  CaseNight.render($('story'),caseView,{
    t,progress:saved.caseProgress,finished:hasDone(6),seals:saved.stamps,stamp:markFile,guide:saved.showGuide,arrow:icon('next'),
    go:openCase,forward,inspect:inspectCase,list:()=>dialog('intro',$('caseIndex')),
    // Which practices are solved, in play order ([Practice 1, 2, 3, 4]), and the practice to open by that place. Before
    // the finale the story suggests the practice that is still open. It can still be skipped.
    lessons:PRACTICES.map(hasDone),practice:i=>openStage(PRACTICES[i]),
    // Z408's letter shares the finale's "summary only" setting.
    brief:saved.brief===true,setBrief:on=>{setSummary(on);renderCase(false)},
    // Z408's key (D1, D6): the button under the read message adds it to the archive and opens it there (openKey). Its
    // name follows whether it is in already; the box drawing is the top bar's Archive's.
    openKey:btn=>openKey(0,btn),keyFiled:!!(saved.filedKeys&1),boxIcon:icon('box'),
    // The guess's hints go to the record: move 'i', 'kill' or 'word', and the hint now open (1, 2, …).
    noteHint:(move,n)=>{
      const top=caseHintMoves[move]?.[0];
      if(!top||!Number.isInteger(n)||n<1||n>top||(saved.caseHints[move]||0)>=n)return;
      saved.caseHints[move]=n;save();
    }
  });
  if(!moveFocus)return;
  if(innerWidth<770&&['nameNote','hardens'].includes(caseView.at)){
    $('caseLead').focus({preventScroll:true});
    $('caseLead').scrollIntoView({block:'start'});
    return;
  }
  if(!same)scrollToStart();
  const next=same?$('story').querySelector('[data-paper]')||$('caseNext')||$('caseEnter'):$('caseTitle');
  next.focus({preventScroll:true});
  if(same){
    next.scrollIntoView({block:'nearest'});
    announce(($('story').querySelector('.caseChrono')?.textContent||'')+' '+next.textContent);
  }
}
function prepareStage(n,first,challenge,cards){
  // Practices 2 and 3 have no gaps to try: a fresh key desk, at the solved letter once it is solved.
  const key=keyLetter(n),desk=key?KeyDesk.fresh(n,!challenge&&hasDone(n)):null;
  if(!first){remember();stop()}
  rejected=false;
  phase=key?'key':'find';stage=n;p=1;step=0;focus=null;hint=0;prior=trial=0;attempted=paused=false;
  showPath=n===5&&!cards;seenSigns=[];folds=[];revealClick=null;peaksOpen=false;
  twin={p:0,last:-1,ask:null,guess:null,shown:false};twinReveal=null;
  retryMode=!key&&cards?1:0;
  // The telegram's letters show at once for a player who has met homophonic substitution: no ? to open (3.3).
  keyShown=n!==5||challenge||hasDone(n)||metHomophones();
  keyState=desk;
  if(key){
    // The sender's note comes first until it has been read once. The steps are not saved (as the guess on Z408), so a
    // reload starts again from the first step, or from the solved letter.
    lesson=saved.memoRead.includes(n)||hasDone(n)?0:'memo';
    blind=false;round=[];opened=[];revealed=false;foundRuns=[];eeLines=[];
  }else{
    // Older saves with a telegram in progress go straight back to the paper.
    const newTelegram=n===5&&!saved.telegramOpened&&!hasDone(5)&&!tried(5).length&&!saved.hiddenRuns[5]&&!challenge;
    lesson=((n===4&&!saved.taught)||newTelegram)?'memo':0;
    blind=challenge;round=[];opened=[];revealed=false;foundRuns=[];eeLines=[];
    if(challenge)saved.hiddenRuns[n]=[];
    if(!lesson&&saved.hiddenRuns[n]){
      blind=true;round=[...saved.hiddenRuns[n]];
      if(!challenge&&saved.cardModes[n]&&hasDone(n)){
        const {gaps}=excerpt();
        if(round.every(g=>gaps.includes(g))){
          retryMode=saved.cardModes[n]===2&&gaps.every(g=>round.includes(g))?2:1;
          showPath=false;
        }
      }
      if(round.length){trial=p=round.at(-1);prior=round.at(-2)||0;attempted=true}
    }else if(first&&!lesson&&tried(n).length){
      trial=p=tried(n).at(-1);round=tried(n).slice(-2);prior=tried(n).at(-2)||0;attempted=true;
    }
  }
  // The rest is shared, for the key desk too: the dawn sky goes, the chapter is saved (the cover's "pick up where you
  // left off"), the envelopes are drawn again, and the focus goes to the letter's title.
  counts=Array.from({length:30},(_,i)=>Ink.count(paper().sheet,i+1).total);
}
function openStage(n,first=false,challenge=false,cards=challenge){
  prepareStage(n,first,challenge,cards);
  saved.resumeCase=false;saved.stage=n;
  const painted=deskBefore(n===6&&!first?'open':'sync');
  toggleDay(false);save();renderDesk();
  if(!first){play('paper');play('seal',.4)}
  if(retryMode){
    const scraps=$('scraps');
    (scraps.querySelector('[aria-pressed=true]')||scraps.querySelector('.slip')).focus({preventScroll:true});
    if(innerWidth<770)$('experiment').scrollIntoView({block:'start'});else scrollToStart();
  }else{
    $('paperTitle').focus({preventScroll:true});scrollToStart();
  }
  // A narrow screen leaves out the tilt: the tilted deck would reach past the right edge for a moment.
  if(!retryMode&&!calm())$('deck').animate([{transform:'translateY(35px)'+(innerWidth<770?'':' rotate(-1.8deg)'),opacity:.22},{transform:'none',opacity:1}],{duration:610,easing:'cubic-bezier(.2,.7,.2,1)'});
  waitForHint();
  const fresh=PRACTICES.includes(n)&&!openedPractices.has(n)&&!hasDone(n)&&!challenge;
  openedPractices.add(n);
  painted(fresh);
}
function renderDesk(){
  $('senderMemo')?.remove();
  controls();letterTray();$('flipPaper')?.remove();$('gridBox').classList.remove('showCipher','briefPaper');
  const {rows,cols}=paper();
  body.dataset.stage=stage;
  $('issue').textContent=stage===6?t('最終章　・　1969.11.08 投函','Finale · Mailed Nov. 8, 1969'):chapter(stage)+'   ·   '+rows+' × '+cols;
  // Practice keeps the same desk clock as the case files, before 19:30. The first clock says it is story time.
  $('caseClock').textContent=stage===6&&phase==='done'?t('夜明け','Dawn'):t('机の時計　','Desk clock · ')+(deskHour()||CHAPTERS[stage].clock);
  if(stage===4&&lesson==='memo')$('caseClock').insertAdjacentHTML('beforeend','<span class="clockNote">'+t('物語の中の時刻で、制限時間はありません。','This is the time in the story. There is no time limit.')+'</span>');
  $('paperTitle').textContent=title(stage);
  $('prompt').hidden=phase!=='find';
  $('traceTypes').hidden=true;$('gridBox').classList.remove('readingPath');
  $('helper').hidden=phase!=='find';
  renderHelper();
  $('zoom').innerHTML=icon('loupe')+t('虫眼鏡','Magnify');
  $('inspect').innerHTML=icon('note')+(stage===4?t('数え方','Counting'):t('記号の一覧','View key'));
  deskFoot();
  board=Ink.create($('gridBox'),stage,tapCell);
  paperZoom();
  syncSections();
  if(focus!==null&&!lesson)board.selected(focus);
  $('gridBox').setAttribute('role','img');
  // The papers of Practices 2 and 3 fill in under their symbols (Ink.create draws an empty letter line in each cell).
  $('gridBox').setAttribute('aria-label',keyLetter(stage)?
    t(rows+'行'+cols+'列の紙面。わかった英字が記号の下に入ります。虫眼鏡で1つずつ確認できます。','The paper: '+rows+' rows by '+cols+' columns. Letters appear under the symbols as they are found. Use Magnify to check one cell at a time.'):
    t(rows+'行'+cols+'列の紙面。虫眼鏡で1つずつ確認できます。','The paper: '+rows+' rows by '+cols+' columns. Use Magnify to check one cell at a time.'));
  showHint();lens();
  $('deck').classList.toggle('tutorial',!!lesson);
  // The key desk works in the notebook (#lesson), with no gaps to try and no replay. Its CSS goes by data-key.
  $('lesson').hidden=!lesson&&phase!=='key';
  if(phase==='key')$('lesson').dataset.key=stage;else delete $('lesson').dataset.key;
  $('experiment').hidden=phase!=='find'||!!lesson;$('playback').hidden=phase==='find'||phase==='fold'||phase==='key';
  $('fold').hidden=phase!=='fold';
  $('deck').classList.toggle('seeking',searching());
  answerLayout();
  if(lesson)tutorial();else if(phase==='find')experiment();else if(phase==='fold')drawFold();else if(phase==='key')keyDesk();else {buildReader();showStep(true)}
}
// A letter read is a page of answers: its text, notes and the way on run long beside its paper. From 770px to 1023px the
// notebook's column is narrow (about 360-490px), so such a page takes one column, the paper above the notes (H14,
// table.css #deck.answer). The read letters of every practice and the finale's dawn, the same on each.
function answerLayout(){$('deck').classList.toggle('answer',phase==='done'||phase==='key'&&keyState?.scene==='done')}
// From 770px to 1023px a change into or out of a page of answers moves the notes below the paper or beside it: the
// page goes to where the reader was (the heading of the notes, or the desk).
const oneColumnAnswers=()=>innerWidth>=770&&innerWidth<1024;
// Practices 2 and 3, on the key desk (KeyDesk, post.js). It draws its steps in the notebook (#lesson) and writes the
// letters found onto the paper (board.letters, board.mark), anew each time the desk is drawn: a new language, Back and
// Forward all draw a new paper. What it reports is kept here: the hints opened, the solve, a step to come back to.
function keyDesk(){
  // On a narrow screen the bridge under the paper leads down to the notebook (its CSS goes by data-key): back to the
  // part the key desk marks (data-return: the slip, or the result that sent the page up to the paper), else the step.
  $('toGraph').textContent=t('つづき ↓','Continue ↓');
  $('toGraph').onclick=()=>{
    const back=$('lesson').querySelector('[data-return]')||$('teachTitle');
    if(!back)return;
    if(!back.matches('button,input,[tabindex]'))back.tabIndex=-1;
    back.focus({preventScroll:true});
    window.scrollBy(0,back.getBoundingClientRect().top-(innerHeight>=420?52:8));
  };
  KeyDesk.render($('lesson'),keyState,{
    t,board,play,announce,forward,leaveMessage,calm,keepUnits,guide:saved.showGuide,arrow:icon('next'),
    // The read letter is a page of answers (H14): drawn as one column from 770px to 1023px.
    layout:answerLayout,
    // The magnifier says the letter on its cell: redrawn, not read out again, when a move writes letters.
    lens:()=>{if(focus!==null)lens(true)},
    // The figure that names homophonic substitution in Practice 3 (the first half of the telegram's, as this letter's).
    example:()=>methodExample({
      name:t('同音換字','Homophonic substitution'),action:t('2つのEを別の記号に','Two symbols for E'),tag:t('この手紙','This letter'),
      label:t('SEEのSは丸。1つ目のEは三角、2つ目のEは四角。','S becomes a circle. The first E becomes a triangle and the second E a square.'),
      from:'SEE',to:'○△□'
    }),
    // Call before a step changes keyState, so that Back returns to the step as it was.
    remember,
    // Solved practices in play order: [Practice 1, 2, 3, 4].
    lessons:PRACTICES.map(hasDone),
    // A hint opened: move 'count', 'slip' or 'th' (keyHintMoves), and the step now open (1, 2, …).
    noteHint:(move,n)=>{
      const top=keyHintMoves[stage]?.[move]?.[0],log=saved.keyHints[stage]||{};
      if(!top||!Number.isInteger(n)||n<1||n>top||(log[move]||0)>=n)return;
      saved.keyHints[stage]={...log,[move]:n};save();
    },
    // The letter read: saved as solved (its date in the record) and ticked on its envelope. No dawn: that is the finale's.
    solve:()=>{
      const painted=deskBefore('solve');
      if(!hasDone(stage))saved.done.push({id:stage,date:date()});
      save();letterTray();play('solve');
      return painted;
    },
    // Where the solved letter leads, asked for when the button is drawn (after solve): target (nextAfter: a practice,
    // 6 for the finale, 'case'), the button's name, and the line that may go above it ('' for none). go() opens it.
    next:()=>{const target=nextAfter(stage);return {target,label:nextLabel(target),note:nextNote()}},
    go:()=>openNext(nextAfter(stage)),
    // The Japanese translation of the letter, as on the other solved letters (a closed details in English).
    translation,
    // "Start over": the same practice from its first step.
    again:()=>{
      remember();keyState=KeyDesk.fresh(stage,false);lesson=0;focus=null;hint=0;
      renderDesk();play('paper');
      ($('teachTitle')||$('paperTitle')).focus({preventScroll:true});scrollToStart();
    }
  });
}
// A narrow screen can enlarge the paper of symbols (H18): the cells at the drawing's own size (26 px, about 1.5 times
// at 320 px and nearly twice on the finale's 17 columns), scrolled sideways inside the paper's box. Presses on the cells
// work as before. Practice 1's letters are large enough. The choice lasts for this visit; table.css shows the switch
// below 770 px only.
let enlarged=false;
function paperZoom(){
  let btn=$('paperZoom');
  if(!btn){
    btn=document.createElement('button');
    btn.type='button';btn.id='paperZoom';
    $('inspect').after(btn);
    btn.onclick=()=>{
      enlarged=!enlarged;paperZoom();play('paper',.4);
      // Keep the cell being read in view inside the enlarged box.
      const at=$('gridBox').querySelector('.cell.active,.cell.selected');
      if(enlarged&&at){
        const box=$('gridBox'),a=at.getBoundingClientRect(),b=box.getBoundingClientRect();
        box.scrollLeft+=a.left-b.left-(b.width-a.width)/2;
      }
    };
  }
  const can=stage!==4;
  btn.hidden=!can;
  btn.textContent=t('拡大','Enlarge');
  btn.setAttribute('aria-label',t('紙面を拡大','Enlarge the paper'));
  btn.setAttribute('aria-pressed',String(enlarged&&can));
  const box=$('gridBox'),view=box.querySelector('svg')?.viewBox.baseVal;
  box.classList.toggle('enlarged',enlarged&&can);
  if(view)box.style.setProperty('--paperWidth',view.width+'px');
}
// The dotted lines between sections are this desk's aid, not marks on the original.
// On the first solve they stay hidden until the reading names the sections.
function syncSections(){
  const shown=stage===6&&(hasDone(6)||phase==='done'||(phase==='read'&&step>0));
  $('gridBox').classList.toggle('hideSections',stage===6&&!shown);
  let note=$('sectionNote');
  if(!note){
    $('gridBox').insertAdjacentHTML('afterend','<p id="sectionNote" class="sectionNote"></p>');
    note=$('sectionNote');
  }
  note.hidden=!shown;
  // Keep the aside about the original together when a narrow screen wraps the note.
  const html=t('点線は区画の境目です<span class="unbroken">（原紙にはありません）</span>。','Dotted lines mark the section borders. They are not on the original.');
  if(note.dataset.lang!==saved.lang){note.innerHTML=html;note.dataset.lang=saved.lang}
}
function renderHelper(){
  $('helper').innerHTML=(saved.showGuide?'<img src="art/guide.svg" alt="">':'')+t('ヒント','Hint');
}
function waitForHint(){
  clearTimeout(idle);$('helper').classList.remove('glimmer');
  if(phase==='find'&&lesson!=='memo'&&!hint&&!$('box').open&&saved.showGuide&&!document.hidden) {
    idle=setTimeout(()=>{if(phase==='find'&&!hint&&!document.hidden)$('helper').classList.add('glimmer')},60000);
  }
}
// Retry with cards: open both, read both parts, then the card that works, by its scrap.
function cardHints(){
  const {sheet,key,target}=paper(),{start}=excerpt();
  const middle=Array.from({length:6},(_,i)=>key[sheet[start+i*target]]).join('');
  return [
    t('2枚とも押して、下に出る「書き出し」も読もう。','Open both cards and read the opening that appears on each.'),
    t('文の途中だけなら、偶然英単語になることもあります。途中も書き出しも英語になるカードを選ぼう。','Letters from the middle can spell a word by chance. Choose the card where both the middle and the opening read as English.'),
    // The opening is the start of the reading: "…" on screen (ellipsis), no period after it in English.
    t('「'+middle+'」のカードです。書き出しは '+fragment(stage,target)+ellipsis+' と読めます。','It’s the '+middle+' card. Its opening reads '+fragment(stage,target)+ellipsis)
  ];
}
function showHint(){
  const {target,cols}=paper();
  const advice=retryMode&&!lesson?cardHints():lesson===3?[
    t('Tのすぐ右にHが来るところを探そう。','Look for a T with H just to its right.'),
    t('見本のすぐ下の行を見てみよう。','Look one row below the example.'),
    t('3行目の左端のTを押そう。','Press the first T in row 3.')
  ]:lesson?[
    t('紙の左上から横に見ます。','Read across from the top left.'),
    t('1行目と4行目に注目。','Look at rows 1 and 4.'),
    t('1行目の3文字目と4行目の先頭から、Eが続きます。','E’s sit side by side from letter 3 of row 1, and from the start of row 4.')
  ]:[
    blind?t('1行は'+cols+'マス。これより少し大きな間隔を試してみましょう。','There are '+cols+' cells per row. Try a gap just larger than that.'):t('方眼紙の上で、隣より高く伸びた棒を探してください。','Look for a bar rising above its neighbors.'),
    // Practice 1 holds letters, the others symbols (as in the magnifier).
    t('同じ'+(stage===4?'文字':'記号')+'の組が何度もそろう間隔を試しましょう。1行は'+cols+'マスです。','Try a gap where the same pair of '+(stage===4?'letters':'symbols')+' lines up again and again. Each row has '+cols+' cells.'),
    t('間隔'+target+'で'+counts[target-1]+'回くり返します。下へ1行、右へ'+(target-cols)+'列。','Gap '+target+' has '+counts[target-1]+' repeats: one row down and '+(['zero','one','two','three'][target-cols]||target-cols)+(target-cols===1?' column':' columns')+' to the right. ')+
      (blind?t('つまみを間隔'+target+'に合わせてみてください。','Set the slider to gap '+target+'.'):t('いちばん高い棒を押してみてください。','Press the tallest bar.'))
  ];
  if(!lesson&&attempted&&!retryMode){
    if(stage===5&&!keyShown){
      advice[0]=t('試し読みの記号の下にある「？」を見よう。','Look for the question marks below the symbols.');
      advice[1]=t('記号を1つ押すと、その下に英字が出ます。違う記号が同じ英字になることもあります。','Select a symbol to see its letter. Different symbols can stand for the same letter.');
      advice[2]=t('「試し読みに英字を重ねる」を押すと、残りの英字も見えます。','Press “Show all the letters” to fill the remaining boxes.');
    }else{
      const options=[p,prior].filter(Boolean);
      const one=round.length===1&&needsCompare();
      const rival=counts.reduce((best,c,i)=>i+1!==p&&(!best||c>counts[best-1])?i+1:best,0);
      if(one){
        advice[0]=t('今の棒は間隔'+p+'。もう1本、違う棒を探そう。','You tried gap '+p+'. Look for a different bar.');
        advice[1]=t('棒の高さも、英語が続くかどうかも比べます。','Compare the bar heights, and see which reading keeps the English going.');
        advice[2]=t('次は間隔'+rival+'の棒を押して、間隔'+p+'と読み比べよう。','Now select the bar for gap '+rival+' and compare it with gap '+p+'.');
      }else if(options.includes(target)){
        advice[0]=t('2つの書き出しの、最初の3文字に注目。','Look at the first three letters in each opening.');
        advice[1]=t('1語読めたら、続きも英語になるか確かめよう。','Once you find one word, check that what follows is English too.');
        advice[2]=t('間隔'+target+'は'+counts[target-1]+'回。「'+fragment(stage,target)+ellipsis+'」の続きを読んでみよう。','Gap '+target+' has '+counts[target-1]+' repeats. Read on from '+fragment(stage,target)+ellipsis);
      }
    }
  }
  $('helper').setAttribute('aria-expanded',!!hint);
  $('advice').hidden=!hint;
  syncPeaks();
  if(!hint)return;
  $('advice').classList.toggle('withGuide',saved.showGuide);
  $('advice').innerHTML='<div class="speech"><b>'+t('ヒント ','Hint ')+hint+' / 3</b> '+advice[hint-1]+' <button id="nextHint">'+(hint===3?t('閉じる','Close'):t('次のヒント','Next hint'))+'</button></div>';
  $('nextHint').onclick=()=>{setHint((hint+1)%4);$(hint?'nextHint':'helper').focus({preventScroll:true})};
}
function setHint(n){
  hint=n;saved.hits[stage]=Math.max(saved.hits[stage]||0,n);save();showHint();waitForHint();
  if(hint){play('hint');announce(spoken($('advice')))}
}

function searching(){
  return (lesson===1&&foundRuns.length<runs.length)||(lesson===3&&!revealed);
}
function tapCell(i,viaLens=false){
  // Practices 2 and 3: a symbol of row 1 moves the word slip while it can move (KeyDesk). Elsewhere, the magnifier.
  if(phase==='key'&&!lesson&&KeyDesk.tap(keyState,i))return;
  // While the reading waits for the dotted pairs, a press on one of their symbols counts it found (H20).
  if(huntPair(i))return;
  if(!lesson){pick(i);return}
  if(!searching()){
    if(focus!==null)pick(i);
    return;
  }
  const run=runs.find(r=>i>=r.index&&i<r.index+r[0].length);
  let note='';
  if(lesson===1){
    if(!run)note=paper().sheet[i]==='E'
      ?t('このEはひとり。隣にもEがあるところを探そう。','This E is alone. Find an E with another E beside it.')
      :t('横にEが続くところを探そう。迷ったら「ヒント」を押そう。','Find an E next to another E. Try Hint if you get stuck.');
    else if(foundRuns.includes(run.index))note=t('ここは見つけたよ。別の行でも探そう。','You found this one. Look in another row.');
  }else if(i!==th[1]&&i!==th[1]+1){
    note=i===th[0]||i===th[0]+1?t('ここは見本。別の場所でもTHを見つけよう。','This is the example. Find TH somewhere else.'):
      t('Tのすぐ右にHがあるところを探そう。','Find a T followed immediately by H.');
  }
  if(note){
    $('prompt').textContent=note;announce(note);play('tick',.45);return;
  }
  remember();
  if(lesson===1)foundRuns.push(run.index);
  else revealed=true;
  const fromLens=focus!==null;
  // Keep the magnifier on the reader's cell while another selection is needed.
  const keepLens=viaLens===true&&searching();
  focus=keepLens?i:null;
  if(!searching())hint=0;
  lens(true);showHint();tutorial();
  play(searching()?'mark':'pair');
  // Once TH is found, the guess comes before the next step, so the focus goes there first (guessBox moves it on).
  const guess=lesson===3&&!thGuess?$('lesson').querySelector('[data-guess]'):null;
  if(keepLens)$('lens').querySelector('[aria-pressed=true]').focus({preventScroll:true});
  else if(fromLens||!searching())(searching()?$('zoom'):guess||$('teach')).focus({preventScroll:true});
  announce($('prompt').textContent);
  if(!searching()&&innerWidth<770)alignLesson();
}
function pick(i){
  if(phase==='read'&&!paused)pause();
  if(i===focus)i=null;
  focus=i;board.selected(lesson?null:i);lens();play(i===null?'click':'mark',.6);
}
// quiet: redrawn after the key desk wrote letters, without reading the cell out again.
function lens(quiet=false){
  $('lens').hidden=focus===null;
  $('zoom').setAttribute('aria-expanded',focus!==null);
  if(focus===null)return;
  const {sheet,cols}=paper(),col=focus%cols,row=Math.floor(focus/cols),ch=sheet[focus];
  const a=Math.max(0,Math.min(col-2,cols-5))+row*cols;
  // Practice 1 holds letters, the others symbols. Name the count in plain words, not by transcription ID.
  const letters=stage===4,same=[...sheet].filter(x=>x===ch).length;
  const place=lesson?t((row+1)+'行'+(col+1)+'列　'+ch,'Row '+(row+1)+', column '+(col+1)+' · '+ch):t((focus+1)+'番（'+(row+1)+'行'+(col+1)+'列）','Cell '+(focus+1)+' · row '+(row+1)+', column '+(col+1));
  const thing=letters?'letter':'symbol';
  const count=lesson?'':letters?t('同じ文字は紙面に'+same+'個',same===1?'This letter appears once on the paper':'This letter appears '+same+' times on the paper'):
    t('同じ記号は紙面に'+same+'個',same===1?'This '+thing+' appears once on the paper':'This '+thing+' appears '+same+' times on the paper');
  // The picture names the letter or symbol on screen. Speech names a letter, but never a symbol's transcription ID
  // (4, @, 9 …): the drawn shapes do not match them. A symbol is told by its place and its count instead. Spoken
  // parts are joined with commas, not the middle dot of the screen.
  // Practices 2 and 3 also name the letter found on the cell, and say when it has none yet (KeyDesk). No letter the
  // player has not found is named.
  const keyed=phase==='key'&&!lesson;
  const found=k=>{const v=KeyDesk.letterAt(keyState,k);return v?(v.pencil?t('鉛筆の英字 '+v.letter,'pencil letter '+v.letter):t('英字 '+v.letter,'letter '+v.letter)):t('英字はまだ','no letter yet')};
  const where=place.replace(' · ',', ')+(!lesson&&letters?t('　'+ch,', '+ch):'')+(keyed?t('、',', ')+found(focus):'');
  const spoken=where+(count?t('　','. ')+count:'');
  $('lens').innerHTML='<div class="flex"><strong>'+Ink.icon(ch,letters)+safe(place)+(keyed?'<span class="lensLetter">'+safe(found(focus))+'</span>':'')+(count?'<span class="lensCount">'+safe(count)+'</span>':'')+'</strong><button id="unmark">'+t('印を消す','Clear')+'</button></div><div class="loupe">'+
    [...sheet.slice(a,a+5)].map((s,k)=>'<button data-i="'+(a+k)+'" aria-pressed="'+(a+k===focus)+'" aria-label="'+safe(letters?t((a+k+1)+'番、文字 ','Cell '+(a+k+1)+', letter ')+s:t((a+k+1)+'番','Cell '+(a+k+1))+(keyed?t('、',', ')+found(a+k):''))+'">'+Ink.icon(s,letters)+'</button>').join('')+
    '</div>'+(searching()?'<p class="lensNote">'+t('矢印で移動し、見つけた文字を押そう。','Move with arrows. Press the letter you found.')+'</p>':
      lesson?'':'<p class="lensNote">'+(letters?t('矢印で1マスずつ動かして、マスの番号と、同じ文字の数を確かめられます。','Move one cell at a time with the arrows to check each cell’s number and how often its letter appears.'):
      keyed?t('矢印で1マスずつ動かして、マスの番号、同じ記号の数、わかった英字を確かめられます。','Move one cell at a time with the arrows to check each cell’s number, how often its symbol appears, and its letter once found.'):
      t('矢印で1マスずつ動かして、マスの番号と、同じ記号の数を確かめられます。','Move one cell at a time with the arrows to check each cell’s number and how often its symbol appears.'))+'</p>')+
    '<div class="moves">'+[-cols,-1,1,cols].map((v,i)=>'<button data-move="'+v+'" aria-label="'+[t('上','Up'),t('前','Previous'),t('次','Next'),t('下','Down')][i]+'" '+((focus+v<0||focus+v>=sheet.length)?'disabled':'')+'>'+['↑','←','→','↓'][i]+'</button>').join('')+'</div>';
  $('unmark').onclick=()=>{pick(null);$('zoom').focus({preventScroll:true})};
  // The magnifier's cells reach what a press on the paper does: the lesson's finds and, while the reading waits for them,
  // the dotted pairs (huntPair), so a keyboard can count them too.
  $('lens').querySelectorAll('button[data-i]').forEach(b=>b.onclick=()=>{if(searching()){tapCell(+b.dataset.i,true);return}if(huntPair(+b.dataset.i))return;if(+b.dataset.i!==focus)pick(+b.dataset.i);$('lens').querySelector('[aria-pressed=true]').focus({preventScroll:true})});
  $('lens').querySelectorAll('button[data-move]').forEach(b=>b.onclick=()=>{
    const m=+b.dataset.move;pick(focus+m);
    const next=$('lens').querySelector('[data-move="'+m+'"]');
    (next.disabled?$('lens').querySelector('[aria-pressed=true]'):next).focus({preventScroll:true});
  });
  if(!quiet)announce(spoken);
}
// A tap discovers a whole run, but not a second run elsewhere on the page.
const practice=PAPERS[4].sheet;
const runs=[...practice.matchAll(/EE+/g)];
const ee=[...practice.matchAll(/(?=EE)/g)].map(m=>m.index);
const th=[...practice.matchAll(/TH/g)].map(m=>m.index);
const rowOf=i=>t(Math.floor(i/PAPERS[4].cols+1)+'行目','Row '+Math.floor(i/PAPERS[4].cols+1));
function alignLesson(){
  const target=searching()?$('deck'):$('lesson');
  if(searching())target.scrollIntoView({block:'start'});
  else if(lesson===1||lesson===3){
    const top=$('gridBox').getBoundingClientRect().top;
    const end=$('teach').getBoundingClientRect().bottom;
    window.scrollBy(0,Math.max(top-10,Math.min(target.getBoundingClientRect().top-10,end-innerHeight+14)));
  }else target.scrollIntoView({block:'start'});
}
function nextLesson(n,show=false){
  const wasMemo=lesson==='memo';
  remember();hint=0;focus=null;lesson=n;revealed=show;
  if(n==='memo'||n<=1)foundRuns=[];
  eeLines=[];
  if(wasMemo&&stage===5&&!n){saved.telegramOpened=true;save()}
  // Practices 2 and 3: once the note is read, the key desk opens at its first step, and does so after a reload too.
  // The focus goes to that step's heading, not to the gap question the key desk does not have.
  if(wasMemo&&phase==='key'&&!n){
    if(!saved.memoRead.includes(stage))saved.memoRead.push(stage);
    save();renderDesk();play('paper');
    const heading=$('teachTitle')||$('paperTitle');
    heading.tabIndex=-1;heading.focus({preventScroll:true});
    if(innerWidth<770)$('deck').scrollIntoView({block:'start'});
    else scrollToStart();
    return;
  }
  if(n==='memo'||(wasMemo&&(n===1||stage===5))){
    renderDesk();play('paper');waitForHint();
    $('paperTitle').focus({preventScroll:true});
    if(innerWidth<770)$('deck').scrollIntoView({block:'start'});
    else scrollToStart();
    return;
  }
  showHint();lens();board.selected(null);
  $('lesson').hidden=!n;$('experiment').hidden=!!n;
  if(n){
    tutorial();play(show?'pair':'mark');$('teachTitle').focus({preventScroll:true});
    if(innerWidth<770)alignLesson();
    else{
      // The new step's heading comes first, below the bookmark bar. Then reach down for its button.
      const top=$('teachTitle').getBoundingClientRect().top,room=innerHeight>=420?52:8;
      if(top<room)window.scrollBy(0,top-room);
      else if($('teach')||lesson===2){
        const end=($('teach')||$('eeNote')).getBoundingClientRect().bottom;
        if(end>innerHeight-12)window.scrollBy(0,Math.min(end-innerHeight+16,top-room));
      }
    }
  }else{
    if(stage===4)saved.taught=true;
    save();renderDesk();play('paper');
    $('question').tabIndex=-1;$('question').focus({preventScroll:true});
    if(innerWidth<770)$('experiment').scrollIntoView({block:'start'});
  }
  waitForHint();
}
function advanceLesson(){
  if(searching()||(lesson===2&&!revealed))return;
  if(lesson===5&&!revealed){nextLesson(lesson,true);return}
  if(lesson<5){nextLesson(lesson+1);return}
  // Demonstration gaps are not the player's trials. A review preserves the round.
  const fresh=!attempted&&!blind&&!trial;
  nextLesson(0);
  if(fresh){prior=trial=2;preview(2)}
}
function tutorialTally(gap,{groups,total}){
  // Classify the same overlapping pairs as the graph, including pairs across rows.
  const buckets=new Map();
  for(const starts of groups){
    const n=starts.length,pair=practice[starts[0]]+practice[starts[0]+gap];
    if(!buckets.has(n))buckets.set(n,[]);
    const pairs=buckets.get(n);
    if(gap===1&&(pair==='EE'||pair==='TH'))pairs.unshift(pair);
    else pairs.push(pair);
  }
  const sums=[];
  const rows=[...buckets].sort(([a],[b])=>b-a).map(([n,pairs])=>{
    const each=n-1,subtotal=pairs.length*each;
    sums.push(subtotal);
    const marks=pairs.map(pair=>'<span><b>'+pair+'</b> <small>+'+each+'</small></span>').join('');
    // A number keeps its unit on its line (Firefox would split 1｜回).
    return '<div class="tallyGroup"><div class="tallyHead"><b>'+t(n+'回出た組','Seen '+n+' times')+'</b><span>'+
      t('<span class="unbroken">'+pairs.length+'種類</span> × <span class="unbroken">'+each+'回</span> ＝ <strong class="unbroken">'+subtotal+'回</strong>',pairs.length+' kinds × '+each+(each===1?' repeat':' repeats')+' = <strong>'+subtotal+'</strong>')+
      '</span></div><div class="tallyMarks">'+marks+'</div></div>';
  }).join('');
  // The sums and the total keep their unit on their line too, as in the rows above (16｜回 split in a screenshot).
  const sum=n=>t('<span class="unbroken">'+n+'回</span>',String(n));
  return '<div class="tally">'+rows+'<div class="tallyTotal">'+t('くり返しの合計','Total repeats')+
    '<b>'+sums.map(sum).join(t(' ＋ ',' + '))+t(' ＝ ',' = ')+'<strong class="unbroken">'+t(total+'回',total)+'</strong></b></div></div>';
}
// Each bar of lesson 5 names what it counts (the owner, 12/19 and 12/21): the pairs at its gap, the first five from
// the top left, then "…", as every pair of the letter is counted (a reading such as TNEENSI was taken for one string).
// Gap 2 shows its pairs from the start too (no "?"). A line breaks only after a pair's comma, and "…" stays with the
// last pair (no-break space). Read aloud, the letters of each pair are spelled out and "…" is said in words.
const barPairs=n=>Array.from({length:5},(_,i)=>practice[i]+practice[i+n]);
function lessonBars(){
  const bar=n=>{
    const pairs=barPairs(n),spelled=pairs.map(([a,b])=>a+' '+b);
    return '<button type="button" data-lesson-gap="'+n+'" aria-controls="gridBox"><span><i style="--fill:'+100*counts[n-1]/counts[0]+'%"></i><b>'+t('間隔'+n,'Gap '+n)+'</b>'+
      '<code aria-hidden="true">'+pairs.join(', ')+',\u00a0…</code><span class="sr">'+t('、組は'+spelled.join('、')+'など、',', pairs '+spelled.join(', ')+', and so on, ')+'</span>'+
      '</span><strong>'+t(counts[n-1]+'回',counts[n-1]+' repeats')+'</strong></button>';
  };
  const row=[...practice.slice(0,PAPERS[4].cols)].map(c=>'<span>'+c+'</span>').join('');
  return '<div class="twoBars"><div class="barRow" aria-hidden="true">'+row+'</div>'+bar(1)+bar(2)+'</div>';
}
// Preview only the example shown on the notebook. Never change the trial or the selected pair.
function linkLessonBars(page){
  const bars=page.querySelectorAll('[data-lesson-gap]'),strip=page.querySelectorAll('.barRow span');
  const reading=revealed;
  let hovered=null,focused=null,shown=null;
  const start=()=>Number(page.querySelector('[data-start][aria-pressed="true"]')?.dataset.start||0);
  const echo=ids=>strip.forEach((el,i)=>el.classList.toggle('lit',ids.includes(i)));
  const resetRow=()=>echo(reading?[0,2,4]:[start(),start()+2]);
  resetRow();
  let restingPrompt=$('prompt').textContent;
  // The line above the paper keeps a number with its unit, whichever text it shows (2マス split there in Firefox).
  const say=text=>{$('prompt').textContent=text;keepUnits($('prompt'))};
  function show(bar){
    if(lesson!==5||page.hidden||!bars[0].isConnected||shown===bar)return;
    shown=bar;
    bars.forEach(b=>b.classList.toggle('previewing',b===bar));
    if(!bar){
      resetRow();
      board.markPairs(reading?[0,2]:[start()],2);
      say(restingPrompt);
      return;
    }
    const gap=Number(bar.dataset.lessonGap);
    // Reading (once "Read from the start" is pressed): the first seven letters read at the bar's gap, as the guide
    // above says. Before it: the pair chosen above, its first letter with its partner at the bar's gap.
    const ids=reading?Array.from({length:fragment(4,gap).length},(_,i)=>i*gap):[start(),start()+gap];
    // Circles only. A connecting line across skipped letters would look like a strikeout.
    board.markPairs(ids.slice(0,-1),gap,false);
    echo(ids);
    const numbers=ids.map(i=>i+1).join(' → '),letters=ids.map(i=>practice[i]).join('');
    say(t('間隔'+gap+'　「'+letters+'」　左から'+ids.map(i=>i+1).join('、')+'番目の文字です。',
      'Gap '+gap+' · '+letters+' · Cells '+numbers+'.'));
  }
  for(const bar of bars){
    bar.onpointerenter=e=>{if(e.pointerType!=='touch'){hovered=bar;show(bar)}};
    bar.onpointerleave=bar.onpointercancel=()=>{hovered=null;show(focused)};
    bar.onfocus=()=>{focused=bar;show(bar);announce($('prompt').textContent)};
    bar.onblur=()=>{focused=null;show(hovered)};
    bar.onclick=()=>bar.focus({preventScroll:true});
  }
  page.querySelectorAll('[data-start]').forEach(btn=>btn.onclick=()=>{
    tracePair(Number(btn.dataset.start));
    restingPrompt=$('prompt').textContent;
    resetRow();
  });
}
function pathStrip(reading){
  const starts=reading?[0,2]:[0,1,2,3];
  const arcs=starts.map((i,n)=>{
    const x=24+48*i;
    return '<g transform="translate('+x+' 0)" class="'+(!reading&&i?'rest':'')+'"><path pathLength="1" d="M0 32 Q48 -22 96 31" style="--n:'+(reading?n:0)+'"/><polyline points="86,30 96,31 95,21"/></g>';
  }).join('');
  const tiles=[...practice.slice(0,6)].map((c,i)=>'<div class="'+(i===0||i===2?'chosen':'')+'"><b>'+c+'</b><small>'+(i+1)+'</small></div>').join('');
  const tokens=starts.map(i=>'<button data-start="'+i+'" aria-pressed="'+(i===0)+'"><small>'+(i+1)+' → '+(i+3)+'</small><b>'+practice[i]+practice[i+2]+'</b></button>').join('');
  return '<div class="paths '+(reading?'chain':'scan')+'"><svg viewBox="0 0 288 34" aria-hidden="true">'+arcs+'</svg>'+
    '<div class="tiles">'+tiles+'</div><div class="hops">'+(reading?
      '<div><small>1 → 3 → 5</small><b>'+fragment(4,2).slice(0,3)+'</b></div>':tokens)+'</div></div>';
}
function tracePair(i){
  const chart=$('lesson').querySelector('.paths.scan');
  if(!chart)return;
  chart.querySelectorAll('g').forEach((el,k)=>el.classList.toggle('rest',k!==i));
  chart.querySelectorAll('.tiles>div').forEach((el,k)=>el.classList.toggle('chosen',k===i||k===i+2));
  chart.querySelectorAll('[data-start]').forEach((el,k)=>el.setAttribute('aria-pressed',k===i));
  board.markPairs([i],2);
  const pair=practice[i]+practice[i+2];
  const label=t((i+1)+'番の'+practice[i]+'から2マス先は、'+(i+3)+'番の'+practice[i+2]+'。この組は'+pair+'です。','From '+practice[i]+' in cell '+(i+1)+', go two cells to '+practice[i+2]+' in cell '+(i+3)+'. The pair is '+pair+'.');
  $('prompt').textContent=label;keepUnits($('prompt'));announce(label);play('mark',.6);
}
// The two enclosures use fictional illustrations, independent of the letters on the desk.
// other: the tag names another letter (Practice 1 beside Practice 2), so the example is not drawn as this letter's.
function methodExample({name,action,label,tag,from,to,moved,other=false}){
  const shapes={'○':'<circle cx="12" cy="12" r="9"/>','△':'<path d="M12 3L22 21H2Z"/>','□':'<rect x="3" y="3" width="18" height="18"/>'};
  const tiles=letters=>'<div class="memoTiles">'+[...letters].map(c=>{
    const face=shapes[c]?'<svg aria-hidden="true" viewBox="0 0 24 24">'+shapes[c]+'</svg>':c;
    return '<span data-tile="'+c+'">'+face+'</span>';
  }).join('')+'</div>';
  // Each curve ends on a short straight stem, so the head (a filled triangle) points the way the line arrives.
  const arrows=moved?['M24 4 C24 24 72 16 72 32V38','M72 4 C72 24 120 16 120 32V38','M120 4 C120 24 24 16 24 32V38']:
    ['M24 4V38','M72 4V38','M120 4V38'];
  return '<div class="methodExample'+(tag?(other?' otherLetter':' thisLetter'):'')+'">'+(tag?'<span class="thisTag">'+tag+'</span>':'')+'<h3>'+name+'</h3><div>'+action+'</div>'+
    '<div class="tileDiagram" role="img" aria-label="'+label+'">'+tiles(from)+
    '<svg viewBox="0 0 144 52" aria-hidden="true">'+arrows.map((d,i)=>{
      const x=(moved?[72,120,24]:[24,72,120])[i];
      return '<g><path class="halo" d="'+d+'"/><path d="'+d+'"/><path class="head" d="M'+(x-4.5)+' 38L'+x+' 45L'+(x+4.5)+' 38Z"/></g>';
    }).join('')+'</svg>'+tiles(to)+'</div></div>';
}
// Practice 2 (substitution) shows the same pair: its tag "This letter" moves to substitution, and transposition is
// tagged as Practice 1's.
function seaComparison(kind='order'){
  const sub=kind==='sub';
  return methodExample({
    name:t('転置式','Transposition'),action:t('順番を変える','Reorder the letters'),tag:sub?t('練習1','Practice 1'):t('この手紙','This letter'),other:sub,
    label:t('S、E、Aの順番を変えて、A、S、E。','S, E, A move to read A, S, E.'),from:'SEA',to:'ASE',moved:true
  })+methodExample({
    name:t('換字式','Substitution'),action:t('文字を置き換える','Replace the letters'),tag:sub?t('この手紙','This letter'):'',
    label:t('Sを丸、Eを三角、Aを四角に置き換えます。','S becomes a circle, E a triangle and A a square.'),from:'SEA',to:'○△□'
  });
}
function telegramExample(){
  return methodExample({
    name:t('同音換字','Homophonic substitution'),action:t('2つのEを別の記号に','Two symbols for E'),tag:t('まず','First'),
    label:t('SEEのSは丸。1つ目のEは三角、2つ目のEは四角。','S becomes a circle. The first E becomes a triangle and the second E a square.'),
    from:'SEE',to:'○△□'
  })+methodExample({
    name:t('転置','Transposition'),action:t('記号の順番を変える','Reorder the symbols'),tag:t('次に','Next'),
    label:t('丸、三角、四角の順番を変えて、四角、丸、三角。','Circle, triangle, square become square, circle, triangle.'),
    from:'○△□',to:'□○△',moved:true
  });
}
function senderNote(){
  const telegram=stage===5,kind=KIND[stage],key=keyLetter(stage);
  $('issue').textContent=chapter(stage)+t('　・　封筒の中',' · ENCLOSURE');
  const slip=document.createElement('section');
  slip.id='senderMemo';
  // Practices 2 and 3, from the lighthouse keeper. Practice 3's note says nothing of its twist (several symbols for one
  // letter): that is the answer of its guesses (K7). The sentence about one symbol per letter stays with Practice 2.
  const message=kind==='sub'?
    t('英語で手紙を書いてから、英字を<strong>記号に置き換えました</strong>。同じ英字には、いつも同じ記号を使っています。','I wrote this message in English, then <strong>replaced each letter with a symbol</strong>. The same letter always gets the same symbol.')+'</p><p>'+
    t('文字の順番は入れ替えていません。','I didn’t change the order of the letters.'):
    kind==='homo'?t('英語で手紙を書いてから、英字を<strong>記号に置き換えました</strong>。','I wrote this message in English, then <strong>replaced the letters with symbols</strong>.')+'</p><p>'+
    t('文字の順番は入れ替えていません。','I didn’t change the order of the letters.'):
    // Practice 4 (3.3, H7): the note says neither that one letter has several symbols nor that the symbols were
    // rearranged. Those are the answers of the guesses that follow (the second P, and whether it reads across). The key
    // is the one of Practice 3's letter for a player who built it there ("my last letter": Practices 2 and 3 are both
    // the keeper's, so no "the letter from the lighthouse").
    telegram?(fromP3()?t('前の手紙と同じ対応表で、英字を<strong>記号に置き換えました</strong>。','I <strong>replaced the letters with symbols</strong>, using the same key as my last letter.'):
      t('英字を<strong>記号に置き換えました</strong>。','I <strong>replaced the letters with symbols</strong>.')):
    t('英語で手紙を書いてから、<strong>文字の順番だけ</strong>を入れ替えました。','I wrote this message in English, then changed <strong>only the order of the letters</strong>.')+'</p><p>'+
    t('別の文字や記号には置き換えていません。','I didn’t replace any letters with other letters or symbols.');
  // Practice 3: whoever has read the telegram (Practice 4) has seen its key already, so the guide says so first.
  // Practice 4: where its key comes from, in one bubble. The name of the method comes where the second P is opened,
  // and its purpose in the solved letter's note (H7), so the guide names neither here.
  const speech=kind==='sub'?t('なるほど、文字を記号に置き換えて、順番はそのままなんだね。これを<strong>換字式暗号</strong>と呼ぶよ。','I see. The letters became symbols, but their order stayed the same. That’s a <strong>substitution cipher</strong>.'):
    kind==='homo'?(hasDone(5)?t('電信と同じ記号の手紙だね。練習4の対応表を思い出しながら、読んでいこう。','These are the same symbols as in the telegram. Keep Practice 4’s key in mind as you read.'):
      hasDone(1)?t('また記号の手紙だね。練習2と同じように、まずは記号を数えてみよう。','Symbols again. Let’s start by counting them, as in Practice 2.'):
      t('記号ばかりの手紙だね。まずは、どの記号がいちばん多いかを数えてみよう。','It’s all symbols. Let’s start by counting which symbol appears most often.')):
    telegram?(fromP3()?t('<span class="unbroken">練習3</span>の『灯台の夜』と同じ対応表だね。<span class="unbroken">練習3</span>で作った対応表が、そのまま使えるよ。','It’s the same key as in Practice 3, “Night at the lighthouse.” The key you built there works here too.'):
      t('この電信の対応表は、机が用意してくれたよ。作り方は、<span class="unbroken">練習2</span>と<span class="unbroken">練習3</span>で体験できるんだ。','The desk has the key for this telegram ready. You can try making a key in Practices 2 and 3.')):
    t('なるほど、文字はそのままで、順番だけが変わったんだね。これを<strong>転置式暗号</strong>と呼ぶよ。','Aha! Same letters, different order. That’s a <strong>transposition cipher</strong>.');
  // A ship for the sea, a lighthouse for its keeper, lightning for the telegraph.
  const stamp=telegram?'M88 12L70 34h13l-4 17 19-24H85Z':key?'M79 50L81.5 25H86.5L89 50ZM80.5 25V19H87.5V25M79.5 19L84 13.5L88.5 19M76.5 21.5L69.5 18M91.5 21.5L98.5 18M74 50H94':'M67 39h34l-6 6H73zM83 13v23H69zM87 19v17h11z';
  slip.innerHTML='<div class="seaSlip"><h2>'+t('差出人のメモ','Sender’s note')+'</h2><p>'+message+'</p>'+
    '<svg class="seaPostmark" aria-hidden="true" viewBox="0 0 116 64" fill="none" stroke="currentColor" stroke-width="1.6">'+
    '<circle cx="84" cy="32" r="29"/><circle cx="84" cy="32" r="25"/><path d="'+stamp+'"/>'+
    '<path d="M1 25q8-6 16 0t16 0t16 0t16 0M1 32q8-6 16 0t16 0t16 0t16 0M1 39q8-6 16 0t16 0t16 0t16 0"/></svg></div>'+
    // Practice 3's and Practice 4's bubbles name no term: without the guide they have no label (plainGuide).
    '<div class="memoGuide'+(kind==='homo'||telegram?' plainGuide':'')+'"><div class="speeches"><div class="speech"><b></b>'+speech+'</div></div></div>';
  $('prompt').before(slip);
  memoGuide();
  // Practices 2 and 3: the notebook names the way the letter was made, and says what the practice is for (the shape
  // note: symbols that look like letters say nothing about their letters). Its button opens the first step.
  if(key){
    $('lesson').innerHTML=(kind==='sub'?'<div class="fine">'+t('2つのしくみ','TWO WAYS TO CHANGE A WORD')+'</div>'+
      '<h2 id="teachTitle" tabindex="-1">'+t('SEA（海）で比べよう','Compare the word SEA')+'</h2><div class="methodPair">'+seaComparison('sub')+'</div>'+
      '<p class="noteTask noteGoal">'+t('この練習では、記号ごとの回数と、よく使われる語を手がかりに、記号を英字に戻します。','In this practice, you use how often each symbol appears, and a common word, to turn the symbols back into letters.')+'</p>'+
      '<p class="noteTask shapeNote">'+t('記号の中には英字に似た形もありますが、形と読みは関係ありません。','Some symbols look like letters, but a symbol’s shape tells you nothing about the letter it stands for.')+'</p>':
      '<div class="fine">'+t('記号の手紙','A LETTER IN SYMBOLS')+'</div><h2 id="teachTitle" tabindex="-1">'+t('数えて、語を当てはめる','Count, then place words')+'</h2>'+
      '<p class="noteTask noteGoal">'+t('この練習でも、記号を数えたり語を当てはめたりして、記号を英字に戻します。','In this practice too, you count symbols and place words to turn the symbols back into letters.')+'</p>'+
      '<p class="noteTask shapeNote">'+t('この手紙には、英字に似た形の記号が多くあります。形と読みは関係ありません。','Many symbols in this message look like letters of the alphabet. Their shapes tell you nothing about the letters they stand for.')+'</p>')+
      '<button class="primary" id="teach">'+t('手紙を広げる','Open the letter')+icon('next')+'</button>';
    $('lesson').querySelectorAll('p').forEach(keepUnits);
    $('teach').onclick=()=>nextLesson(0);
    return;
  }
  // Practice 4: one guess before the telegram opens, whether it reads across with the key (3.3). The figure of the two
  // steps moved to the solved letter, where the method is named.
  if(telegram){
    const previous=past.at(-1);
    const review=previous?.stage===5&&previous.phase==='find'&&!previous.lesson;
    $('lesson').innerHTML='<div class="fine">'+t('電信を開く前に','BEFORE YOU OPEN THE TELEGRAM')+'</div>'+
      '<h2 id="teachTitle" tabindex="-1">'+t('横に読めると思う？','Will it read across?')+'</h2>'+acrossBox()+
      '<button class="primary" id="teach">'+(review?t('電信に戻る','Back to the telegram'):t('電信を開く','Open the telegram'))+icon('next')+'</button>';
    $('lesson').querySelectorAll('p').forEach(keepUnits);
    $('lesson').querySelectorAll('[data-across]').forEach(btn=>btn.onclick=()=>{
      const first=!acrossGuess;
      acrossGuess=btn.dataset.across;
      $('lesson').querySelectorAll('[data-across]').forEach(b=>b.setAttribute('aria-pressed',b===btn));
      $('acrossNote').innerHTML=acrossReply();
      if(first)$('acrossNote').insertAdjacentHTML('afterend',acrossStrip());
      play('mark',.6);
      // As after the TH guess: the next step is the button below, and the status line reads the reply.
      $('teach').focus({preventScroll:true});
      if($('teach').getBoundingClientRect().bottom>innerHeight)$('teach').scrollIntoView({block:'nearest'});
    });
    $('teach').onclick=()=>review?revisit(past,future):nextLesson(0);
    return;
  }
  // The purpose first, in one sentence, before the EE hunt. Then why one distance works at all: the copying repeats
  // one move, so old neighbors land the same distance apart. This letter has no EE at the right gap, so the
  // examples are TH and HE. "Gap" is named only in 5 / 5, so the memo says "distance" (離し方).
  $('lesson').innerHTML='<div class="fine">'+t('2つのしくみ','TWO WAYS TO CHANGE A WORD')+'</div>'+
    '<h2 id="teachTitle" tabindex="-1">'+t('SEA（海）で比べよう','Compare the word SEA')+'</h2>'+
    '<div class="methodPair">'+seaComparison()+'</div>'+
    // English says "message" for the text, so "letter" is left for the letters of the alphabet.
    '<p class="noteTask noteGoal">'+t('この練習では、同じ<span class="unbroken">2文字</span>の組がいちばん多くそろう離し方を探して、手紙を読める順に戻します。','In this practice, you look for the distance at which the same pairs of letters line up most often, and use it to put the message back in reading order.')+'</p>'+
    // Most, not all: at gap 14, 72 of the 77 pairs were neighbors in reading order (the pairs that wrap at an edge were not).
    // Two sentences (H12, "結論1": the paragraph was skipped as too long). That the same pairs line up most at that
    // distance is the goal line above; why, letter 81 of the replay says where it happens.
    '<p class="noteTask">'+t('差出人は、紙の上で同じ動きをくり返しながら、1文字ずつ書き写しました。そのため、もとの英文で隣どうしだった<span class="unbroken">2文字</span>（THEのTHやHEなど）の多くは、紙の上では同じマス数だけ離れています。',
      'The sender wrote out this message one letter at a time, repeating the same move across the paper. So most pairs of letters that were neighbors in the original English, like TH and HE in THE, end up the same distance apart on the paper.')+'</p>'+
    // "手順", not "練習": Practices 1 to 4 are chapters now, so 練習を飛ばす would read as leaving the chapter (4.4).
    '<button class="primary" id="teach">'+t('手紙を広げる','Open the letter')+icon('next')+'</button>'+
    '<button class="textLink" id="bypass">'+t('手順を飛ばしてグラフへ進む','Skip the walkthrough and go to the graph')+'</button>';
  $('teach').onclick=()=>nextLesson(1);
  $('bypass').onclick=()=>nextLesson(0);
}
function memoGuide(){
  const guide=document.querySelector('#senderMemo .memoGuide, #lesson .eeGuide');
  if(!guide)return;
  guide.classList.toggle('withGuide',saved.showGuide);
  guide.querySelector('b').textContent=saved.showGuide?t('ミジンコ','Daphnia'):guide.classList.contains('eeGuide')?t('発見','Discovery'):
    guide.classList.contains('plainGuide')?'':t('用語','Term');
}
// The three tiles in lesson 2 are a fixed enlargement of the strip on the letter.
function eePad(){
  const labels=[t('左のE','Left E'),t('真ん中のE','Middle E'),t('右のE','Right E')];
  const strokes=['M40 90 Q40 105 57 104 L103 104 Q120 105 120 90','M120 22 Q120 7 137 8 L183 8 Q200 7 200 22'];
  return '<div class="eeCard"><strong>'+rowOf(ee[1])+'</strong>'+
    '<div id="eePad" role="group" aria-labelledby="teachTitle" aria-describedby="eeNote">'+
    '<svg viewBox="0 0 240 112" aria-hidden="true">'+strokes.map((d,k)=>
      '<path d="'+d+'" pathLength="1" class="'+(eeLines.includes(k)?'drawn':'')+'"/>').join('')+'</svg>'+
    labels.map((label,k)=>'<button type="button" data-e="'+k+'" aria-label="'+label+'" '+
      (revealed?'disabled':'aria-pressed="false"')+'>E</button>').join('')+'</div></div>'+
    (revealed?'<div id="eeNote" class="memoGuide eeGuide"><div class="speech"><b></b>'+
      t('<strong>そう、2組だね！</strong> 真ん中のEは、左のEとも右のEとも組になるよ。','<strong>Yes, two pairs!</strong> The middle E belongs to both the left and right pairs.')+'</div></div>':
      '<p id="eeNote"></p>');
}
let eeEvents,skipEEClick=false;
function connectTiles(){
  eeEvents=new AbortController();
  const opts={signal:eeEvents.signal};
  const pad=$('eePad'),tiles=[...pad.querySelectorAll('button')],lines=pad.querySelectorAll('path');
  const cells=tiles.map((_,k)=>board.cell(ee[1]+k));
  cells.forEach(c=>c.classList.add('eePlace'));
  const instruction=eeLines.length?t('1組発見！　ほかにも結べるところはあるかな？','One pair found! Can you draw another line?'):
    t('隣り合うEをドラッグで結ぼう。2文字を順に押してもいいよ。','Drag from one E to a neighbor, or select the two letters in turn.');
  let start=null,drag=null;
  function select(k,note){
    start=k;
    tiles.forEach((tile,i)=>{
      tile.setAttribute('aria-pressed',i===k);
      cells[i].classList.toggle('eeStart',i===k);
    });
    $('eeNote').textContent=note;
    announce(note);
  }
  function join(a,b){
    const side=Math.min(a,b);
    if(Math.abs(a-b)!==1){
      select(null,t('両端のEは隣り合っていないよ。隣のEと結んでみよう。','The two ends aren’t neighbors. Try two E’s side by side.'));
      return;
    }
    if(eeLines.includes(side)){
      select(null,t('そこはもう結んだよ。別の組を探そう。','Already joined. Try a different pair.'));
      return;
    }
    remember();
    eeLines=eeLines.concat(side);
    revealed=eeLines.length===2;
    tutorial();
    const stroke=$('eePad').querySelectorAll('path')[side];
    stroke.classList.add(a<b?'inkForward':'inkBack');
    play('mark');
    if(revealed)play('pair',.75);
    const msg=side?t('真ん中と右を結びました。','Middle and right joined. '):t('左と真ん中を結びました。','Left and middle joined. ');
    announce(msg+spoken($('eeNote')));
    const target=revealed?$('teach'):$('eePad').querySelectorAll('button')[b];
    target.focus({preventScroll:true});
    if(revealed&&$('eeNote').getBoundingClientRect().bottom>innerHeight)$('eePad').scrollIntoView({block:'start'});
  }
  function chooseTile(k){
    if(start===k)select(null,instruction);
    else if(start===null)select(k,t('隣のEを押して線を引こう。同じEを押すと取り消せるよ。','Press a neighbor to draw. Press the same E again to cancel.'));
    else join(start,k);
  }
  function preview(e){
    const item=document.elementFromPoint(e.clientX,e.clientY)?.closest('[data-e],.eePlace');
    const k=drag.nodes.indexOf(item);
    const side=k>=0&&Math.abs(k-drag.from)===1?Math.min(k,drag.from):null;
    lines.forEach((line,i)=>line.classList.toggle('pencil',side===i&&!eeLines.includes(i)));
    return k;
  }
  function release(){
    lines.forEach(line=>line.classList.remove('pencil'));
    drag=null;
  }
  $('eeNote').textContent=instruction;
  // SVG cells survive a redraw, so suppress the click following a drag on either surface.
  for(const nodes of [tiles,cells])nodes.forEach((tile,k)=>{
    tile.addEventListener('click',e=>{
      e.stopPropagation();
      if(!skipEEClick||!e.detail)chooseTile(k);
    },opts);
    tile.addEventListener('keydown',e=>{
      if(e.key==='Escape'){select(null,instruction);return}
      if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
        e.preventDefault();
        tiles[k+(e.key==='ArrowLeft'?-1:1)]?.focus();
      }
    },opts);
    tile.addEventListener('pointerdown',e=>{
      if(!e.isPrimary||e.button!==0)return;
      skipEEClick=false;
      drag={nodes,from:k,id:e.pointerId,x:e.clientX,y:e.clientY};
      tile.setPointerCapture(e.pointerId);
    },opts);
    tile.addEventListener('pointermove',e=>{if(drag?.id===e.pointerId)preview(e)},opts);
    tile.addEventListener('pointerup',e=>{
      if(drag?.id!==e.pointerId)return;
      const end=preview(e);
      skipEEClick=(end>=0&&end!==k)||Math.hypot(e.clientX-drag.x,e.clientY-drag.y)>10;
      release();
      if(end>=0&&end!==k)join(k,end);
    },opts);
    tile.addEventListener('lostpointercapture',e=>{if(drag?.id===e.pointerId)release()},opts);
  });
}
// A one-tap prediction without a verdict. It is not saved. The replay answers it at the second THE.
// Both guesses in practice carry the same tag, the first step of the path in the record (pathMethod: 予想する).
let thGuess=null;
const guessNote=()=>t('答えは、読む順番を見つけたときにわかります。','You’ll see when you discover the reading order.');
// answer: the tag on an answer (H12) is for the eyes; heard there, it would sound like a new question (V1-8). The answer
// itself says "予想どおり" or "予想とは違って".
const guessCall=(answer=false)=>'<span class="guessCall"'+(answer?' aria-hidden="true"':'')+'>'+t('予想しよう','Make a guess')+'</span>';
function guessBox(){
  const options=[['more',t('増えると思う','Yes, I think so')],['same',t('増えないと思う','No, I don’t think so')]];
  return '<div class="guess" role="group" aria-labelledby="guessAsk"><p id="guessAsk">'+guessCall()+
    t('読める順に並べ直したら、THの組は今の'+th.length+'組より増えると思いますか？','If the letters go back into reading order, will there be more TH pairs than these '+(['zero','one','two','three'][th.length]||th.length)+'?')+'</p>'+
    '<div class="turnOptions">'+options.map(([k,label])=>'<button type="button" data-guess="'+k+'" aria-pressed="'+(thGuess===k)+'">'+label+'</button>').join('')+'</div>'+
    '<p id="guessNote" role="status">'+(thGuess?guessNote():'')+'</p></div>';
}
// Lesson 4's question (H28 (a)): were the neighbors on this paper neighbors in the original English? A choice only, as
// the TH guess. Lesson 1 already said so (D1, H12: the pairs side by side met by chance, and their count is kept as a
// level): so not a guess but a question to think back on, with its own tag, and a reply that says where it was said,
// with no verdict on the other choice. Its answer is the note that used to stand there: the pairs met by chance, so the
// total at gap 1 is the level of chance. Not saved, not required to go on.
let pairGuess=null;
const recallCall=()=>'<span class="guessCall">'+t('思い出そう','Think back')+'</span>';
function pairAnswer(){
  const chance=pairGuess==='chance';
  return t((chance?'そのとおり、':'手順1で見たとおり、')+'今の紙で隣どうしの<span class="unbroken">2文字</span>は、並べ替えでたまたま隣に来た組です。だから、下の合計<span class="unbroken">'+counts[0]+'回</span>は、偶然だけでもそろう回数の目安になります。',
    (chance?'That’s right. Letters':'As lesson 1 said, letters')+' side by side on this paper got there by chance when the letters were rearranged. So the total of '+counts[0]+' below shows roughly how many pairs line up by chance alone.');
}
function pairBox(){
  const options=[['near',t('隣だったと思う','I think they were')],['chance',t('たまたま隣に来たと思う','I think they met by chance')]];
  return '<div class="guess" role="group" aria-labelledby="pairAsk"><p id="pairAsk">'+recallCall()+
    t('今の紙で隣どうしの組は、もとの英文でも隣だったと思う？','Do you think the pairs side by side on this paper were neighbors in the original English too?')+'</p>'+
    '<div class="turnOptions">'+options.map(([k,label])=>'<button type="button" data-pairs="'+k+'" aria-pressed="'+(pairGuess===k)+'">'+label+'</button>').join('')+'</div>'+
    '<p id="pairNote" role="status">'+(pairGuess?pairAnswer():'')+'</p></div>';
}
// Practice 4, before the telegram opens (3.3): with the key, will the telegram read across? The rehearsal of the
// finale's first question. A choice only; either way the reply shows row 1 in letters beside its symbols (PEABNCFL…,
// not English) and says the symbols were rearranged too. Not saved. Once it is answered, the graph page does not say
// the same again (experiment, E22).
let acrossGuess=null;
function acrossReply(){
  const lead=acrossGuess==='no'?t('予想どおり、','Just as you guessed, '):t('予想とは違って、','Unlike your guess, ');
  const first=fragment(5,1);
  return t(lead+'1行目を英字にすると<b class="type">'+first+'</b>…となり、英語になりません。記号の順番も、入れ替えてあるようです。',
    lead+'row 1 becomes <b class="type">'+first+'</b>…, which isn’t English. The symbols seem to have been rearranged too.');
}
// Row 1 in letters beside its symbols: the telegram (5) before it opens, and the finale (6) after its first question.
// The row goes on past the symbols shown: "…" at its end (ellipsis), and "the first n" in what is read aloud.
function acrossStrip(n=5){
  const {sheet,key}=PAPERS[n],first=fragment(n,1);
  return '<div class="signalRow acrossStrip" role="img" aria-label="'+safe(t('1行目の最初の'+first.length+'個の記号 → '+first,'The first '+first.length+' symbols of row 1 → '+first))+'">'+
    [...sheet.slice(0,first.length)].map(s=>'<div>'+Ink.icon(s)+'<b>'+key[s]+'</b></div>').join('')+ellipsis+'</div>';
}
// The finale's first question (H28 (b)): read across with the borrowed key, as Z408 was, will it be English? A choice
// only, as the telegram's rehearsal of it; asked again here whatever was answered there. The reply is what the page used
// to say before it (IRONCAOOI…, and what an unchanged order would give), with the guess's lead and row 1 beside its
// symbols. Not saved, not required: the bars work all the same. Then the old assumption (D6), which used to open the
// chapter: said before the question, "for a long time, many people thought…" gave its answer away (V1-9). Moved, not
// added: no new sentence.
let rowGuess=null;
function rowReply(){
  const lead=rowGuess==='no'?t('予想どおり、','Just as you guessed, '):t('予想とは違って、','Unlike your guess, ');
  return t(lead+'解読チームから借りた対応表で英字に戻して横に読むと、<b class="type">'+fragment(6,1)+'</b>…となり、英語の文になりません。Z408のように順番がそのままなら、横に読めば<span class="unbroken">英語</span>になるはずです。'+
      '長いあいだ、多くの人は、Z340もZ408と同じく、順番の入れ替えはないと考えていました。',
    lead+'with the key borrowed from the solvers, the rows read <b class="type">'+fragment(6,1)+'</b>…, which isn’t an English sentence. If the order were unchanged, as in Z408, reading across would give English. '+
      'For a long time, many people assumed that Z340, like Z408, had not been rearranged.');
}
function rowBox(){
  return '<div class="guess" role="group" aria-labelledby="rowAsk"><p id="rowAsk">'+guessCall()+
    t('Z408と同じく、横に読むと英語になると思う？','As with Z408, do you think reading across will give English?')+'</p>'+
    '<div class="turnOptions">'+[['yes',t('なると思う','I think it will')],['no',t('ならないと思う','I don’t think so')]].map(([k,label])=>
      '<button type="button" data-row="'+k+'" aria-pressed="'+(rowGuess===k)+'">'+label+'</button>').join('')+'</div>'+
    '<p id="rowNote" role="status">'+(rowGuess?rowReply():'')+'</p>'+(rowGuess?acrossStrip(6):'')+'</div>';
}
function acrossBox(){
  const question=fromP3()?t('<span class="unbroken">練習3</span>の対応表で英字にすると、この電信も横に読めると思う？','With the key from Practice 3, do you think this telegram will read across?'):
    t('対応表で英字にすると、この電信は横に読めると思う？','With the key, do you think this telegram will read across?');
  return '<div class="guess" role="group" aria-labelledby="acrossAsk"><p id="acrossAsk">'+guessCall()+question+'</p>'+
    '<div class="turnOptions">'+[['yes',t('読めると思う','I think it will')],['no',t('読めないと思う','I don’t think so')]].map(([k,label])=>
      '<button type="button" data-across="'+k+'" aria-pressed="'+(acrossGuess===k)+'">'+label+'</button>').join('')+'</div>'+
    '<p id="acrossNote" role="status">'+(acrossGuess?acrossReply():'')+'</p>'+(acrossGuess?acrossStrip():'')+'</div>';
}
// What is counted of the pairs, and how (the owner, 12/21: "OK", "出た数＝登場数"): only how often the same pair repeats,
// so for each pair its appearances minus the first one. Lesson 4 and the Counting window say it in these same two
// sentences (bold: lesson 4's rule stands out in the notes). It replaces the reason given before (H12, G20), that the
// appearances added up as they are give the same total however the letters are arranged: plain arithmetic, and out of
// place before the bars of lesson 5.
function repeatRule(bold=false){
  const mark=s=>bold?'<b>'+s+'</b>':s;
  return t('ここでは、同じ組がくり返した回数だけを数えることにします。このとき、組ごとに出た回数から'+mark('最初の1回を引いた数')+'が、くり返しの回数になります。',
    'Here, we count only how many times the same pair repeats. For each pair, the number of times it appears, '+mark('minus the first one')+', gives its repeats.');
}
function tutorial(){
  eeEvents?.abort();
  $('gridBox').querySelectorAll('.eePlace').forEach(c=>c.classList.remove('eePlace','eeStart'));
  $('traceTypes').hidden=true;$('gridBox').classList.remove('readingPath');
  const page=$('lesson'),active=searching();
  let prompt,title,content,next;
  $('helper').hidden=!active;
  $('deck').classList.add('tutorial');
  $('deck').classList.toggle('seeking',active);
  if(lesson==='memo'){senderNote();return}
  // A mouse or keyboard reaches the cells through the magnifier (the cells take no Tab): say so while the paper is
  // searched (H16). A touch screen taps the cells.
  const keyWay=coarse()?'':t('キーボードでは「虫眼鏡」で1マスずつ動かして選べます。',' With a keyboard, open Magnify to move one cell at a time and select one.');
  if(lesson===1){
    const seen=foundRuns.map(index=>runs.find(r=>r.index===index));
    board.markPairs(ee.filter(i=>seen.some(r=>i>=r.index&&i<r.index+r[0].length-1)),1,false);
    prompt=active?(seen.length?t('1か所発見！　もう1行、Eが続くところを押そう。','One found! Look for another run of E in a different row.'):
      t('横にEが続く行を2行探そう。見つけたら、その並びのどれか1つを押そう。','Find two rows where E’s sit side by side. Select any E in each run.'))+keyWay:
      // No direction: two columns put the button beside the paper, one column below it.
      t('2か所発見！　「EEEの中のEEを数える」を押そう。','Both found! Now choose “Count the pairs in EEE.”');
    title=t('英語の手紙を読める順に戻そう','Put the message back in reading order');
    const stamps=Array.from({length:2},(_,k)=>seen[k]?'<div class="found"><small>✓ '+rowOf(seen[k].index)+'</small><span>'+seen[k][0]+'</span></div>':
      '<div class="missing"><small>'+t((k+1)+'か所目','Run '+(k+1))+'</small><span>?</span></div>').join('');
    // The chance pairs are counted for a reason that comes in lesson 4: they set the level of chance (H12).
    content=(!active?'<p>'+t('2か所発見！　ひと続きのEEEから、2文字ずつ取り出すと、EEは何組できるでしょう？','Both found! How many pairs of EE can you find in a single run of EEE?')+'</p>':'<p>'+t('左上から横に読むと、<b class="type">TNEENSI</b>…。何マスずつ進むと英語になるでしょう？','The top row starts <b class="type">TNEENSI</b>… How far should you move each time to read English?')+'</p>'+
      '<p>'+t('まずは、2文字の組の数え方を覚えます。今の紙で隣どうしになっているEEやTHは、並べ替えでたまたま隣に来た組です。こうした組の数を、あとで目安に使います。目につきやすいEEから探そう。','First, learn how to count pairs of letters. Any EE or TH side by side on this paper got there by chance when the letters were rearranged. Later, the number of these chance pairs serves as a baseline. Start with EE, which is easy to spot.')+'</p>')+
      '<div class="pairCard stamps">'+stamps+'</div>';
    next=t('EEEの中のEEを数える','Count the pairs in EEE');
  }else if(lesson===2){
    prompt=revealed?t('1行目に1組、4行目に2組。手紙全体では3組です。','One pair in row 1 and two in row 4 make three pairs on the paper.'):
      t('4行目のEEEを拡大しました。隣り合うEを結んでみよう。','Here is a close-up of EEE in row 4. Connect neighboring E’s.');
    title=t('EEEの中に、EEは何組？','How many EE pairs in EEE?');
    board.markPairs(revealed?ee:eeLines.map(side=>ee[1]+side));
    if(eeLines.includes(1))$('gridBox').querySelector('.traces .sample:last-child')?.classList.add('eeRight');
    content=eePad();
    if(revealed){
      // Name what is counted before the rule: a repeat is the same pair appearing again, so the first one is not
      // counted. Two sentences say it all here (the owner, 12/21): the reason that the appearances alone would add up
      // the same however the letters are arranged was plain arithmetic, and out of place before lesson 5's bars.
      content+='<p class="eeTotal">'+t('数えるのは、同じ組が<b>もう一度</b>出た<span class="unbroken">回数（くり返し）</span>です。3組のうち1組目は初めて出ただけなので、2組目から数えて<b>2回</b>です。',
        'What we count is how often the same pair appears <b>again</b>: its repeats. Of the three pairs, the first is only its first appearance, so counting from the second gives <b>two repeats</b>.')+'</p>';
      next=t('今度はTHを探す','Now look for TH');
    }
  }else if(lesson===3){
    board.markPairs(revealed?th:th.slice(0,1));
    prompt=revealed?t('見つけた！　2行目と3行目でTHが2組です。','Found it! TH appears in rows 2 and 3.'):
      t('2行目のTHが見本です。もう1か所、THを見つけてTかHを押そう。','TH in row 2 is the example. Find another TH and select its T or H.')+keyWay;
    title=t('違う文字も、2つで1組','Two different letters can form a pair');
    content='<p>'+t('英語のTHE（その）を思い浮かべてください。最初の2文字は、Tのすぐ右にHが並んでいます。','Think of THE. Its first two letters are T and H, in that order.')+'</p>'+
      '<div class="pairCard stamps"><div class="found"><small>'+rowOf(th[0])+'</small><span>TH</span>'+t('初回','First')+'</div>'+
      (revealed?'<div class="found"><small>'+rowOf(th[1])+'</small><span>TH</span>'+t('＋1回','+1')+'</div>':'<div class="missing"><span>?</span></div>')+'</div>'+
      (revealed?'<p>'+t('THは2組。最初の1組を除くと、くり返しは<b>1回</b>です。','TH appears twice. Ignore the first pair to get <b>one repeat</b>.')+'</p>'+guessBox():'');
    // The player counted EE and TH. The desk counts the rest the same way (the spec: tedious work is the desk's).
    next=t('残りの組は机に数えてもらう','Let the desk count the other pairs');
  }else if(lesson===4){
    board.markPairs(ee.concat(th));
    prompt=t('丸で囲んだ文字が、見つけたEEとTHです。行の最後の文字は、次の行の先頭と組にします。','The circled letters are the EE and TH pairs you found. The last letter of each row also pairs with the first letter of the next row.');
    title=t('くり返しは、どう数えた？','How did we count the repeats?');
    // The player counted EE and TH; the desk counted the rest the same way, every pair alike (a person picking
    // the English-looking ones would change the count). Then how many pairs there are, and what is counted of them:
    // only how often the same pair repeats, so each pair's first appearance comes off its count (repeatRule, the
    // owner's wording of 12/21, the same in the Counting window). And why the total is the level of chance: the
    // neighbors on this page met by chance (1 / 5). That is the answer of a one-tap question right above the total
    // (pairBox, H28 (a)), given once a choice is made, so the notes keep eight sentences and add none; the examples are
    // left to the tally and the pair walk. "まですべて" ties the reason that follows to counting every pair (rA-R5).
    // "Gap" is named only in 5 / 5.
    const all=practice.length-1;
    content='<p>'+t('EEとTHは、自分で数えました。残りの組は、DTのような英語らしくない組まですべて、同じやり方で机がまとめて数えました。英語らしいかどうかを人が選ぶと、選ぶ人によって数が変わってしまうからです。1組ずつの計算は、下の「組ごとの計算を見る」で確かめられます。',
        'You counted EE and TH yourself. The desk counted all the other pairs the same way, all at once, including pairs that don’t look like English, such as DT. If people chose which pairs look like English, the count would depend on who was choosing. You can check each pair with “See the math for each pair” below.')+'</p>'+
      '<p>'+t('<span class="unbroken">'+practice.length+'文字</span>の紙には、隣どうしの組が<span class="unbroken">'+all+'組</span>あります。',
        'A paper with '+practice.length+' letters has '+all+' pairs of neighbors. ')+repeatRule(true)+'</p>'+
      pairBox()+
      tutorialTally(1,Ink.count(practice,1))+
      '<p>'+t('1回だけ出た組のくり返しは0回です。','Pairs seen just once add zero repeats.')+'</p>'+
      '<button id="lessonDetail" class="textLink" aria-haspopup="dialog">'+t('組ごとの計算を見る','See the math for each pair')+'</button>';
    // Name the step by its gap, as the graph does: one letter skipped is gap 2.
    // One span for the whole label: in the flex button, a bare text and a span would be two separate items.
    next='<span>'+t('次は2マス先と組にする<span class="unbroken">（間隔2）</span>','Next, pair letters two apart <span class="unbroken">(gap 2)</span>')+'</span>';
  }else{
    // TEN reads as a word, but the letters after it do not.
    const opening=fragment(4,2),word=opening.slice(0,3),after=opening.slice(3);
    board.markPairs(revealed?[0,2]:[0],2);
    // A touch screen has no pointer to hover with: name only the touch there.
    prompt=revealed?t('左上のTから2マスずつ進むと、T、E、Nです。','Start with the T at the top left and move two cells at a time: T, E, N. ')+
      (coarse()?t('棒にふれてみよう。','Tap a bar.'):t('棒にマウスを重ねるか、タップしてみよう。','Hover over a bar or tap it.')):
      t('左上の6文字に注目。1番から3番へ。次は2番から4番へ。どちらも2マス先です。','Look at the first six letters. Go from 1 to 3, then from 2 to 4. Both are two cells ahead.');
    title=revealed?t('同じ間隔で、今度は読む','Now read with the same gap'):t('出発点を1つずつずらす','Move the start one cell at a time');
    content='<p>'+ (revealed?t('この手紙は、文字の順番だけを変えた「転置式」です。読むときは、着いたマスから次へ進みます。','This message uses transposition. Only the order of the letters changed. To read, keep going from where you land.'):
      t('隣どうしが<b>間隔1</b>。1文字飛ばして2マス先と組にすると<b>間隔2</b>です。下の組を押して、矢印を確かめよう。','Side-by-side letters are at <b>gap 1</b>. Skip one letter and pair with the letter two cells ahead: that is <b>gap 2</b>. Select a pair below to see its arrow.'))+
      '</p>'+pathStrip(revealed)+
      (revealed?'<div class="scanNote">'+t('<b class="countRoute">組を数える</b>　1→3、2→4、3→5、4→6<br><b>文を読む</b>　1→3→5 で TEN','<b class="countRoute">Count pairs:</b> 1→3, 2→4, 3→5, 4→6<br><b>Read:</b> 1→3→5 gives TEN.')+'</div>':
      '<p>'+t('紙の最後まで、2マス先の文字と組にします。さっきと同じように組ごとに最初の1回を引くと、くり返しは全部で<b>'+counts[1]+'回</b>です。','Pair each letter with the one two cells ahead, all the way to the end of the paper. As before, leave out the first appearance of each pair. That leaves <b>'+counts[1]+' repeats</b>.')+'</p>')+
      // The bar is touched as on the prompt above and in the guide window: ふれる, in kana (触れる is kept for "mention").
      // What the bars compare, by name (K13): where the first letter of the pair chosen above goes at each gap. Once
      // reading, which seven letters are circled: the bars show their pairs, not a reading (lessonBars), and say so in
      // words first (V1-6), so the pairs on a bar and the seven letters circled are told apart.
      '<p class="barGuide">'+(revealed?t('棒の文字はその間隔の組で、右の回数は手紙全体で数えたくり返しです。棒にふれると、その間隔で左上から読んだ7文字に丸が付きます。',
          'The letters on a bar are pairs at its gap, and the number on the right counts the repeats in the whole message. '+(coarse()?'Tap a bar':'Hover over or tap a bar')+' to circle the first seven letters read at its gap, from the top left.'):
        t('棒にふれると、紙面に丸が付きます。上で選んだ組の最初の文字が、間隔1と間隔2でそれぞれどの文字と組になるか、比べよう。',(coarse()?'Tap a bar':'Hover over or tap a bar')+' to circle letters on the paper. For the first letter of the pair you chose above, compare its partner at gap 1 with its partner at gap 2.'))+'</p>'+
      lessonBars()+
      '<button id="lessonDetail" class="textLink" aria-haspopup="dialog">'+t('間隔2の計算を見る（'+counts[1]+'回）','See how gap 2 gives '+counts[1]+' repeats')+'</button>'+
      // The letters after TEN are only the start of what follows: "…" (ellipsis).
      '<p>'+ (revealed?t('「'+word+'」は英単語ですが、次の「'+after+ellipsis+'」は英語になりません。1語だけ読めても、偶然かもしれません。',word+' is a word, but the letters after it ('+after+ellipsis+') are not English. One word alone could be chance.'):
      // Compare with the level of chance from 4 / 5, the 16 at gap 1, right under the two bars.
      t(counts[1]+'回は、間隔1の'+counts[0]+'回（偶然だけでもそろう目安）を超えていません。英文が読める見込みが高いのは、くり返しが目安より飛び抜けて多い間隔です。それでも、間隔2で先頭から読むとどうなるでしょう？',
        'These '+counts[1]+' repeats are fewer than the '+counts[0]+' at gap 1, which is about what chance alone gives. A gap is likely to read as English when its repeats stand well above that level. Still, what happens if you read from the start at gap 2?'))+'</p>';
    if(revealed)content+='<details class="pairNote"><summary>'+t('THやHEがないと、英語ではない？','Does English need TH or HE?')+'</summary><p>'+
      t('「I LIKE IT」（気に入った）も英字は7文字で、THもHEもありません。','I LIKE IT has seven letters and contains neither TH nor HE.')+'</p><p>'+
      t('<b>転置式</b>で変わるのは文字の順番です。<b>換字式</b>では文字を別の文字や記号に置き換えるので、元のTHやHEがそのまま見えるとは限りません。','This letter uses <b>transposition</b>, which changes only the order of the letters. <b>Substitution</b> replaces letters with other letters or symbols, so an original TH or HE can look different.')+'</p></details>';
    next=revealed?t('ほかの間隔も試す','Try other gaps'):t('先頭から2マスずつ読む','Read from the start, two cells at a time');
  }
  $('prompt').textContent=prompt;keepUnits($('prompt'));
  // "手順", not "練習": the chapter beside it is already called 練習1 (練習1 · 7 × 13 above the paper).
  page.innerHTML='<div class="fine">'+t('手順　','LESSON ')+lesson+' / 5</div><h2 id="teachTitle" tabindex="-1">'+title+'</h2>'+content+
    (active?'<p class="findCall"><span>'+t('紙面で探そう　','Find it on the paper · ')+(lesson===1?foundRuns.length+' / 2':'TH')+'</span>'+
      '<button id="letterUp" type="button" class="textLink" aria-controls="deck">'+t('手紙に戻る ↑','Back to the letter ↑')+'</button></p>':
      next?'<button class="primary" id="teach">'+next+icon('next')+'</button>':'')+
    '<button class="textLink" id="bypass">'+(lesson===1?t('手順を飛ばしてグラフへ進む','Skip the walkthrough and go to the graph'):t('1つ戻る','Previous'))+'</button>';
  if(active)$('letterUp').onclick=()=>{
    $('paperTitle').focus({preventScroll:true});
    $('deck').scrollIntoView({block:'start'});
  };
  // The notes only: the stamps and tiles keep their own short labels.
  page.querySelectorAll('p').forEach(keepUnits);
  if(lesson===2){
    if(revealed)memoGuide();else connectTiles();
  }
  page.querySelectorAll('[data-guess]').forEach(btn=>btn.onclick=()=>{
    thGuess=btn.dataset.guess;
    page.querySelectorAll('[data-guess]').forEach(b=>b.setAttribute('aria-pressed',b===btn));
    $('guessNote').textContent=guessNote();
    play('mark',.6);
    // The guess made, the next step is the button below (the status line says when the answer comes).
    const next=$('teach');
    if(next){
      next.focus({preventScroll:true});
      if(next.getBoundingClientRect().bottom>innerHeight)next.scrollIntoView({block:'nearest'});
    }
  });
  // Lesson 4: the answer comes in the status line under the two choices; the focus stays on the choice made.
  page.querySelectorAll('[data-pairs]').forEach(btn=>btn.onclick=()=>{
    pairGuess=btn.dataset.pairs;
    page.querySelectorAll('[data-pairs]').forEach(b=>b.setAttribute('aria-pressed',b===btn));
    $('pairNote').innerHTML=pairAnswer();
    play('mark',.6);
    if($('pairNote').getBoundingClientRect().bottom>innerHeight)$('pairNote').scrollIntoView({block:'nearest'});
  });
  if(lesson===5)linkLessonBars(page);
  if($('lessonDetail'))$('lessonDetail').onclick=()=>dialog('breakdown');
  if($('teach'))$('teach').onclick=advanceLesson;
  $('bypass').onclick=()=>{
    if(lesson===1){nextLesson(0);return}
    if(past.at(-1)?.lesson)revisit(past,future);
    else nextLesson(lesson-1);
  };
}
// In a replay, look for evidence in the middle of the same letter.
function excerpt(){
  const {order,target}=paper();
  const offset={4:78,5:39,6:28}[stage];
  return {start:order[offset],gaps:stage===5?[target,27]:[stage===4?5:27,target]};
}
function retryEvidence(){
  $('scraps')?.remove();$('manual')?.remove();
  $('experiment').classList.toggle('retrying',!!retryMode);
  if(!retryMode)return;
  const {sheet,key,cols}=paper(),{start,gaps}=excerpt();
  const textAt=g=>Array.from({length:6},(_,i)=>key[sheet[start+i*g]]).join('');
  $('question').textContent=t('途中も書き出しも読めるのは？','Which reads as English in both places?');
  const briefOption=$('premise').querySelector('.briefOption');
  $('premise').replaceChildren(...(briefOption?[briefOption]:[]));
  // Where the cell is, on the paper and by row and column (H18, K19: a narrow screen shows the cards far below the
  // paper and the line above it). The button goes up to its green ring and back (seePaper; narrow screens only).
  // The six letters of the middle, like the opening shown later, are only part of a reading: "…" (ellipsis).
  const row=Math.floor(start/cols)+1,col=start%cols+1;
  $('premise').insertAdjacentHTML('afterend','<section id="scraps"><p>'+t('紙の'+(start+1)+'番（'+row+'行'+col+'列、紙面の緑の丸）から違う間隔で拾った6文字です。','Six letters picked up from cell '+(start+1)+' (row '+row+', column '+col+', the green ring on the paper) at two different gaps.')+'</p>'+
    '<button type="button" class="textLink seePaper" id="scrapSee">'+t('紙面を見る ↑','See the paper ↑')+'</button>'+
    '<p id="retryTask" role="status"></p><div class="slips">'+gaps.map(g=>'<button class="slip" type="button"><small>'+t('文の途中','Middle')+'</small><code>'+textAt(g)+ellipsis+'</code><span></span></button>').join('')+'</div>'+
    '<p class="type" id="scrapPath"></p><button id="manual" class="textLink">'+t('山を隠したグラフで試す','Try the graph with the peaks hidden')+'</button></section>');
  keepUnits($('scraps').querySelector('p'));
  $('scrapSee').onclick=()=>seePaper($('scrapSee'),'.cell.point',()=>{
    const bar=(marker.offsetHeight||44)+8;
    scrollBy({top:$('scraps').getBoundingClientRect().top-bar,behavior:calm()?'instant':'smooth'});
  },t('カードに戻る ↓','Back to the cards ↓'));
  $('response').after($('manual'));
  $('manual').onclick=()=>{
    remember();retryMode=0;save();board.selected(focus);$('helper').hidden=false;experiment();focusGraph();
  };
  $('scraps').querySelectorAll('.slip').forEach((el,k)=>{
    el.onclick=()=>{
      // Inspecting a second card must not silently select it as the answer.
      if(gaps.every(g=>round.includes(g)))retryMode=2;
      choose(gaps[k]);
      if($('commit'))$('commit').scrollIntoView({block:'nearest'});
    };
  });
}
function updateEvidence(){
  if(!retryMode||!$('scraps'))return;
  const {start,gaps}=excerpt();
  const seen=gaps.filter(g=>round.includes(g));
  const note=retryMode===2?t('選んだカードの間隔で、続きも英語になるか確かめよう。','At the gap on your chosen card, check that what follows is English too.'):
    seen.length===2?t('書き出しも読めそうなカードをもう一度押そう。','Press the card with a readable opening again to select it.'):
    seen.length===1?t('もう1枚を押して、書き出しも見よう。','Press the other card to see its opening.'):
      t('2枚とも押して、同じ間隔で書き出しを読もう。','Open both cards and read the opening of the letter at each card’s gap.');
  $('retryTask').textContent=note;
  const tracing=retryMode===2&&seen.includes(p);
  // The six letters as read (a reading path: straight from letter to letter, as Trace reading).
  board.markPairs(tracing?Array.from({length:5},(_,i)=>start+i*p):[],p,true,true);
  const row=Math.floor(start/paper().cols)+1,col=start%paper().cols+1;
  board.cell(start).classList.add('point');
  $('prompt').textContent=t('緑の丸は'+(start+1)+'番（'+row+'行'+col+'列）。','The green ring marks cell '+(start+1)+' (row '+row+', column '+col+'). ')+(tracing?t('赤い線をたどると、文の途中の6文字になります。','Follow the red path for six letters.'):note);
  $('scraps').querySelectorAll('.slip').forEach((el,k)=>{
    const g=gaps[k],open=seen.includes(g);
    el.setAttribute('aria-pressed',retryMode===2&&p===g);
    el.classList.toggle('unfolded',open);
    el.querySelector('span').innerHTML=open?'<small>'+t('書き出し','Opening')+'</small><code>'+fragment(stage,g)+ellipsis+'</code><small>'+
      (retryMode===2?t('間隔'+g+'・'+counts[g-1]+'回','Gap '+g+' · '+counts[g-1]+repeatWord(counts[g-1])):seen.length===2?t('これを選ぶ →','Choose this →'):t('開封済み','Opened'))+'</small>':
      '<small>'+t('押して開く','Open')+'</small><code>?</code>';
  });
  const trail=Array.from({length:6},(_,i)=>start+1+i*p).join(' → ');
  $('scrapPath').textContent=retryMode===2?t('文の途中　','Middle · ')+trail:'';
}
function experiment(){
  const {sheet,key}=paper();
  // Picking a tall bar is the first step of the path in the record (pathMethod: 予想する), so the question wears the
  // same tag as the guesses in practice.
  $('question').innerHTML=guessCall()+t('どの間隔で読んでみる？','Which gap will you try?');
  $('toGraph').textContent=retryMode?t('カード ↓','Cards ↓'):t('グラフ ↓','Graph ↓');
  $('toGraph').onclick=focusGraph;
  $('toPaper').textContent=t('紙面 ↑','Paper ↑');
  $('toPaper').onclick=()=>{
    $('toGraph').focus({preventScroll:true});$('gridBox').scrollIntoView({block:'center'});
  };
  const first=fragment(stage,1);
  // The peaks come from the symbols themselves. The borrowed key only checks a reading.
  // Practice 1 names the peak. A player who skipped it gets the meaning once, in brackets.
  const peak=hasDone(4)?t('山','the peaks'):t('まわりより高い棒（山）','the peaks (bars taller than their neighbors)');
  // The finale adds how the solvers came by the key they lend (the blog research: over 650,000 orders, 655,088, run
  // through AZdecrypt). The program is described, not named (H9: the name meant nothing to a reader). A player who read
  // Practice 4 with its key hears first that the solvers had none at the start ("はじめは": the key lent above is the one
  // they found, E10). Candidate orders say that the order was changed: the answer of the first question (H28 (b)), so
  // these sentences wait until it is answered or a bar is tried (showSolvers).
  const solvers=stage===6?(hasDone(5)?t('練習4と違って、解読チームには、はじめは対応表がありませんでした。',' Unlike in Practice 4, the solvers had no key to start with. They'):t('',' The solvers'))+
      t('解読チームは、記号の並べ方の候補を65万通り以上作りました。そして、記号と英字の対応を割り出すコンピューターのプログラムで、英語になる対応表を探しました。',
      ' made over 650,000 candidate orders for the symbols. Then, with a computer program that works out which symbol stands for which letter, they looked for a key that gives English.'):'';
  const keyRole='<p class="keyRole">'+t('棒は記号のまま数えるので、'+peak+'は対応表なしでも見つかります。対応表は、英語になるかを確かめるときに使います。','The bars are counted from the symbols as they are, so you can find '+peak+' without the key. The key is only for checking whether a reading turns into English.')+
    (solvers?'<span class="solvers"'+(rowGuess||attempted?'':' hidden')+'>'+solvers+'</span>':'')+'</p>';
  // The finale for a player who skipped Practice 1: what a bar counts, once, before the bars are used.
  const barRole=stage===6&&!hasDone(4)?'<p>'+t('棒の高さは、何マスか離れた記号の組が、紙面で何回くり返し出たかです（数え方は<span class="unbroken">練習1</span>で学べます）。',
    'Each bar shows how many times pairs of symbols that many cells apart repeat on the paper (Practice 1 shows how to count them).')+'</p>':'';
  const intro={
    4:'',
    // A player who answered the guess before the telegram has just read PEABNCFL… there: only the question here (E22).
    5:(acrossGuess?t('<span class="unbroken">読む順番は？</span>','So what is the reading order?'):t('対応表で英字に戻しても、横に読むと','Even with the key, reading across gives ')+
        '<b class="type">'+first+'</b>'+t('…。<span class="unbroken">読む順番は？</span>','… So what is the reading order?'))+keyRole,
    // The finale asks first (H28 (b)): read across as Z408 was, will it be English? The row reading is the answer
    // (rowReply), with what an unchanged order would give, in the present, and then the old assumption (D6; "many, not
    // all": the FBI tried transpositions in 1969, and researchers suggested them from 2009 on). Said before the question,
    // the assumption gave its answer away (V1-9).
    6:rowBox()+barRole+keyRole
  }[stage];
  // The note on letter-like symbols, said once, on the first page of symbols a player meets: Practice 4 shows it to a
  // player who has not read it in the notes of Practices 2 and 3 (3.3); the finale, to a player who has done none of
  // Practices 2, 3 and 4 (4.2).
  $('premise').innerHTML=DeskClues.start(stage,t,stage===5?!hasDone(1)&&!hasDone(2):stage===6&&!hasDone(1)&&!hasDone(2)&&!hasDone(5))+intro;
  if(stage===6){
    $('premise').insertAdjacentHTML('beforeend','<label class="briefOption"><input id="brief" type="checkbox"> '+t('死や暴力に触れる全文を省き、要旨だけ読む','Read a summary instead of the full text about death and violence')+'</label>');
    $('brief').checked=brief();
    $('brief').onchange=()=>{setSummary($('brief').checked)};
    // The answer comes in the status line under the two choices, with row 1 beside its symbols; the focus stays on the
    // choice made (as at lesson 4 of Practice 1). The graph below is the next step either way.
    $('premise').querySelectorAll('[data-row]').forEach(btn=>btn.onclick=()=>{
      const first=!rowGuess;
      rowGuess=btn.dataset.row;
      $('premise').querySelectorAll('[data-row]').forEach(b=>b.setAttribute('aria-pressed',b===btn));
      $('rowNote').innerHTML=rowReply();
      if(first){$('rowNote').insertAdjacentHTML('afterend',acrossStrip(6));if(p===1&&!attempted)preview(p)}
      showSolvers();
      play('mark',.6);
      const last=$('premise').querySelector('.acrossStrip')||$('rowNote');
      if(last.getBoundingClientRect().bottom>innerHeight)last.scrollIntoView({block:'nearest'});
    });
  }
  const max=Math.max(...counts);
  $('graph').innerHTML='<div class="legend">'+t('くり返しの回数','Repeated pairs')+'<span>'+t('間隔 1 ＝ 隣どうし','Gap 1 = neighbors')+'</span></div><div class="bars">'+
    counts.map((c,i)=>'<button class="bar" tabindex="-1" data-p="'+(i+1)+'" aria-label="'+t('間隔'+(i+1)+'、'+c+'回','Gap '+(i+1)+', '+c+repeatWord(c))+'" style="--h:'+Math.max(1,c/max*94)+'%"><i></i><small>'+(!i||(i+1)%5===0?i+1:'')+'</small></button>').join('')+'</div>';
  $('graph').querySelectorAll('button').forEach(b=>b.onclick=()=>chooseInPlace(+b.dataset.p,b));
  $('less').setAttribute('aria-label',t('間隔を1減らす','Decrease gap'));
  $('more').setAttribute('aria-label',t('間隔を1増やす','Increase gap'));
  $('range').setAttribute('aria-label',t('読み取る間隔を選ぶ','Select a gap to read'));
  $('graph').classList.toggle('masked',blind);
  $('graph').classList.toggle('review',blind&&hasDone(stage));
  const peaks=$('peaks');
  peaks.replaceChildren();
  if(!blind&&!retryMode){
    const high=counts.map((_,i)=>i+1).sort((a,b)=>counts[b-1]-counts[a-1]).slice(0,3).sort((a,b)=>a-b);
    peaks.innerHTML=high.map(n=>'<button data-peak="'+n+'">'+t('間隔'+n,'Gap '+n)+' <small>'+counts[n-1]+t('回','×')+'</small></button>').join('');
    peaks.querySelectorAll('button').forEach(b=>b.onclick=()=>choose(+b.dataset.peak));
  }
  syncPeaks();
  if(!$('hunt'))$('ledger').insertAdjacentHTML('afterend','<div class="actions"><button class="textLink" id="hunt"></button><button class="textLink" id="againLesson"></button></div>');
  $('hunt').setAttribute('aria-pressed',blind);
  $('hunt').textContent=blind?t('山の高さを見せる','Reveal the peaks'):t('山を隠して挑戦','Hide the peaks');
  if(blind)announce(t('山を隠しています。','Peaks hidden.'));
  $('hunt').onclick=()=>{
    remember();rejected=false;blind=!blind;opened=[];
    if(blind){round=[];p=1;prior=trial=0;attempted=false;hint=0;showHint()}
    if(blind)saved.hiddenRuns[stage]=[];else delete saved.hiddenRuns[stage];
    save();experiment();play('paper');$('range').focus();
  };
  // English names no device here ("Select", as 押す does): a mouse, a finger and a key all work.
  if(!blind&&phase==='find'&&!lesson)$('prompt').textContent={
    4:t('まわりより高い棒を、この机では「山」と呼びます。山を押して左上のTから試し読みし、続きも英語になるか確かめよう。','A bar taller than its neighbors is called a peak at this desk. Select a peak to read from the T at the top left, and check that what follows is English too.'),
    5:t('棒を1本押すと、その間隔で拾った記号がグラフの下に並びます。','Select a bar. The symbols picked up at that gap line up below the graph.'),
    // Several bars after the tallest stand almost level (30, 26, 26, 25, …), so the second is not asked for by rank.
    6:t('いちばん高い棒と、ほかに高めの棒を1本選んで試し読みし、続きも英語になるか確かめよう。','Try the tallest bar and one other fairly tall bar, and check that what follows is English too.')}[stage];
  if(blind)$('prompt').textContent=hasDone(stage)?
    t('山を隠して復習します。覚えている間隔と別の1本を押し、書き出しを比べよう。','Review without the peaks. Try the gap you remember and one other. Compare the openings.'):
    t('今回は山を隠しました。棒を押すと、その間隔だけ高さがわかります。','The peaks are hidden. Try a gap to uncover its height.');
  $('againLesson').hidden=stage!==4&&stage!==5;
  $('againLesson').textContent=stage===5?t('差出人のメモを読む','Read the sender’s note'):t('メモから練習を始める','Review from the note');
  $('againLesson').onclick=()=>nextLesson('memo');
  retryEvidence();
  preview(p);
}
// The buttons for the three tallest bars help where the bars are hard to tap (touch and narrow screens,
// post.css). They appear once a bar has been tried or a hint opened, in practice and in the finale alike,
// so the first peak is the player's own find, and then stay for this visit: the slider sits right below
// them and must not jump while it is dragged.
let peaksOpen=false;
// A review with the peaks hidden (a solved letter) compares openings, not heights: a gap's count, its bar and its
// breakdown stay back until its "Read on" has been pressed. The first try with hidden peaks uncovers each bar
// tried, as its prompt says, and holds nothing back.
const withheld=g=>blind&&hasDone(stage)&&phase==='find'&&!opened.includes(g);
const plainLegend=()=>t('くり返しの回数','Repeated pairs')+'<span>'+t('間隔 1 ＝ 隣どうし','Gap 1 = neighbors')+'</span>';
function syncPeaks(){
  const peaks=$('peaks');
  if(phase==='find'&&!lesson&&(round.length||hint))peaksOpen=true;
  peaks.hidden=blind||!!retryMode||!peaks.childElementCount||!peaksOpen;
}
function fragment(n,g){
  const {sheet,key}=PAPERS[n];
  // Limit the preview to straight jumps before the first wrap in the intended route.
  const len=Math.min(n===4?7:n===5?8:9,Math.ceil(sheet.length/g));
  return Array.from({length:len},(_,i)=>key[sheet[i*g]]).join('');
}
// A reading shown only in part ends in "…" on screen, so it is not taken for the whole (the owner, 12/19 and 12/21:
// TNEENSI is only an example of what is read). Never twice where a note already has its own "…". Speech leaves it out
// (aria-hidden): words around it say what it is (書き出し, 続き), or a label says "the first n". An i, as the "…" of the
// skipped letters in the pair cards: the boxes it goes in style their spans (.some, #scraps .slip, .readChoice).
const ellipsis='<i class="more" aria-hidden="true">…</i>';
function tried(n){return saved.trials[n]||[]}
function jot(g){
  round=[...round.filter(i=>i!==g),g];
  if(blind)saved.hiddenRuns[stage]=round;
  saved.trials[stage]=[...tried(stage).filter(i=>i!==g),g];
  save();
}
// wrap marks each gap for the page, so a narrow screen keeps "gap 9 (18 repeats)" on one line.
function trail(n,wrap=s=>s){
  const a=saved.latest[n]||[];
  if(!a.length)return '';
  const label=g=>wrap(t('間隔'+g+'で'+Ink.count(PAPERS[n].sheet,g).total+'回','gap '+g+' ('+Ink.count(PAPERS[n].sheet,g).total+repeatWord(Ink.count(PAPERS[n].sheet,g).total)+')'));
  const other=a.slice(0,-1);
  return t('採用　','Used ')+label(a.at(-1))+(other.length?t('　比較　','; compared ')+other.map(label).join(t(' / ',', ')):'');
}
function ledgerHTML(n){
  const items=blind&&phase==='find'?round:tried(n);
  const sealed=n===5&&stage===5&&phase==='find'&&!keyShown;
  if(!items.length)return '';
  return '<details class="trials" data-for-letter="'+n+'"><summary>'+(blind&&phase==='find'?t('今回試した間隔','This round'):t('これまでに試した間隔','All gaps tried'))+t('（'+items.length+'）',' ('+items.length+')')+'</summary>'+
    items.map(g=>'<button data-letter="'+n+'" data-gap="'+g+'"><span>'+t('間隔 ','Gap ')+g+'</span><span>'+(n===stage&&withheld(g)?'':Ink.count(PAPERS[n].sheet,g).total+t('回',repeatWord(Ink.count(PAPERS[n].sheet,g).total)))+'</span><code>'+(sealed?t('照合前','Not read yet'):fragment(n,g)+ellipsis)+'</code></button>').join('')+'</details>';
}
function inspectTrials(pane){
  pane.querySelectorAll('button[data-gap]').forEach(btn=>btn.onclick=()=>{
    const n=+btn.dataset.letter,g=+btn.dataset.gap;
    if(phase!=='find'||stage!==n||lesson){
      if(n===4)saved.taught=true;
      openStage(n);
    }
    if(retryMode){retryMode=0;$('helper').hidden=false;experiment()}
    choose(g);$('range').focus();
  });
}
// Show actual occurrences in reading order. Only later occurrences add to the bar.
function explainRepeats(group,total){
  const {sheet}=paper(),pair=sheet[group[0]]+sheet[group[0]+p];
  const repeats=group.length-1,other=total-repeats;
  const cards=group.map((i,k)=>{
    const skip=p===1?'':p===2?'<s>'+sheet[i+1]+'</s>':'<i>…</i>';
    const label=k===0?t('初回','First'):t('＋1回','+1');
    return '<div><b>'+sheet[i]+skip+sheet[i+p]+'</b><small>'+label+'</small></div>';
  }).join('');
  const rule=t(pair+'は'+group.length+'組。最初の1組を除くと、くり返しは<strong>'+repeats+'回</strong>。',
    pair+' appears '+(group.length===2?'twice':group.length+' times')+'. Ignore the first. That leaves <strong>'+repeats+(repeats===1?' repeat':' repeats')+'</strong>.');
  const step=p===2?t('真ん中を飛ばすと、どれも'+pair+'。','Skip the middle letter to get '+pair+'.'):
    t(p===1?'隣り合う2文字を読む。':(p-1)+'文字飛ばすと、'+pair[0]+' → '+pair[1]+'。',
      p===1?'Read adjacent letters.':'Skip '+(p-1)+' letters to get '+pair+'.');
  const examples=p===2?'<span class="sr">'+group.map(i=>sheet[i]+sheet[i+1]+sheet[i+2]).join(t('、',', '))+t('。','. ')+'</span>':'';
  $('premise').innerHTML=examples+'<div class="pairRule">'+t('間隔'+p+'　','Gap '+p+' · ')+step+'</div>'+
    '<div class="pairRun" aria-hidden="true">'+cards+'</div><div class="pairSum">'+rule+'</div>';
  $('graph').querySelector('.legend').innerHTML=t('紙面全体','All pairs')+'<span>'+pair+' '+t(repeats+'回 ＋ ほかの組 '+other+'回 ＝ <b>'+total+'回</b>',
    repeats+' + other pairs '+other+' = <b>'+total+'</b>')+'</span>';
}
function repeatTable(gap=p){
  const {sheet}=paper(),{groups,total}=Ink.count(sheet,gap);
  const row=items=>{
    const pair=sheet[items[0]]+sheet[items[0]+gap];
    // Written as the note above the table writes it (stepPairs) and as the tallies do in Japanese.
    return '<tr><th scope="row">'+pair+'</th><td>'+items.length+'</td><td>'+t(items.length+' − 1 ＝ <b>'+(items.length-1)+'</b>',items.length+' − 1 = <b>'+(items.length-1)+'</b>')+'</td></tr>';
  };
  const summary=lesson===5?
    '<p>'+t('1文字飛ばして組にしたのが間隔2です。組ごとに最初の1回を引きます。','At gap 2, skip one letter to form each pair. Leave out the first appearance of each pair.')+'</p>'+
    tutorialTally(gap,{groups,total})+'<h3>'+t('組ごとの計算','Calculation for each pair')+'</h3>':
    '<p>'+t('同じ組がもう一度出たら、1回と数えます。どの組も最初の1回は数えません。1組しかないものは、くり返しが0回なので省きました。',
    'Count one repeat each time a pair appears again. Leave out the first appearance of each pair. Pairs seen only once add no repeats, so they are not listed.')+'</p>';
  // An optional walk through the table, one pair at a time with a running total (stepPairs).
  const walk=groups.length?'<div class="pairStep" role="group" aria-label="'+t('1組ずつ数える','Count one pair at a time')+'"><p id="pairStepNote" role="status"></p>'+
    '<div class="turnOptions"><button type="button" id="pairBack">'+t('← 前の組','← Previous pair')+'</button><button type="button" id="pairOn">'+t('次の組 →','Next pair →')+'</button></div></div>':'';
  return summary+walk+'<table class="repeatTable"><caption>'+(lesson===4?t('隣どうしの2文字','Neighboring letters'):t('間隔'+gap+'でのくり返し','Repeats at gap '+gap))+'</caption><thead><tr><th scope="col">'+t('2文字の組','Pair')+'</th><th scope="col">'+t('出た回数','Times seen')+'</th><th scope="col">'+t('くり返し','Repeats')+'</th></tr></thead>'+
    '<tbody>'+groups.map(row).join('')+'</tbody><tfoot><tr><th scope="row" colspan="2">'+t('紙面全体の合計','Total repeats')+'</th><td>'+t(total+'回',total)+'</td></tr></tfoot></table>';
}
// The breakdown shows the neighbors in lesson 4, gap 2 in lesson 5, and the chosen gap on the graph.
const breakdownGap=()=>lesson===5?2:lesson===4?1:p;
// Step through the pairs of the table above: where each pair appears, its repeats, and the running total
// that ends at the bar height. The current row is marked in the table.
function stepPairs(gap){
  const note=$('pairStepNote');
  if(!note)return;
  const {sheet}=paper(),{groups}=Ink.count(sheet,gap),rows=[...$('boxBody').querySelectorAll('.repeatTable tbody tr')];
  let k=0;
  const show=()=>{
    const g=groups[k],pair=sheet[g[0]]+sheet[g[0]+gap],n=g.length,last=k===groups.length-1;
    const sum=groups.slice(0,k+1).reduce((s,x)=>s+x.length-1,0);
    const cells=g.map(i=>(i+1)+'→'+(i+gap+1));
    note.innerHTML='<b>'+(k+1)+' / '+groups.length+'</b> '+t('<b class="type">'+pair+'</b>は'+n+'回出ました（'+cells.join('、')+'番）。くり返しは<span class="unbroken">'+n+' − 1 ＝ '+(n-1)+'回</span>、ここまでの合計は<span class="unbroken">'+sum+'回</span>です。'+(last?'これが棒の高さです。':''),
      '<b class="type">'+pair+'</b> appears '+(n===2?'twice':n+' times')+' (cells '+cells.join(', ')+'). That’s '+n+' − 1 = '+(n-1)+(n===2?' repeat':' repeats')+'; running total: '+sum+'.'+(last?' This is the height of the bar.':''));
    // The other numbers keep their units too (V2-02: 41→42｜番 in WebKit at 320).
    keepUnits(note);
    rows.forEach((r,i)=>r.classList.toggle('now',i===k));
    $('pairBack').disabled=k===0;$('pairOn').disabled=last;
  };
  // The buttons stay at the top of the sheet (CSS sticky, under its title bar). Scroll the sheet just enough to show
  // the marked row below them: on a small screen the table sits under the note.
  // The sheet is open by the time a button is pressed, so its title bar has its height then.
  const box=$('box'),panel=note.closest('.pairStep');
  // The panel sticks right under the sheet's title bar, whose height is known once the sheet is open: set it then,
  // so scrolling before the first press does not slide the panel under the bar, and again on each move.
  const stick=()=>{panel.style.top=box.querySelector('.dialog-title').offsetHeight+'px'};
  requestAnimationFrame(()=>{if(panel.isConnected&&box.open)stick()});
  const showRow=()=>{
    stick();
    const row=rows[k]?.getBoundingClientRect(),top=panel.getBoundingClientRect().bottom+4,bottom=box.getBoundingClientRect().bottom-4;
    if(!row)return;
    if(row.bottom>bottom)box.scrollTop+=row.bottom-bottom;
    else if(row.top<top)box.scrollTop-=top-row.top;
  };
  const move=(by,button)=>{
    k=Math.min(groups.length-1,Math.max(0,k+by));show();showRow();play('tick',.4);
    // Keep the focus on a button that still works at either end.
    if(button.disabled)(by<0?$('pairOn'):$('pairBack')).focus({preventScroll:true});
  };
  $('pairBack').onclick=()=>move(-1,$('pairBack'));
  $('pairOn').onclick=()=>move(1,$('pairOn'));
  show();
}
// Counting pairs each letter with the one p cells ahead, numbered across from the top left, while both are
// on the paper. Reading joins the top and bottom edges and the left and right edges. Counted that way too,
// practice 1's tallest bar stays at 14, 26 repeats becoming 31 (codex_checks/check.py). The hidden-peak
// review leaves the numbers out.
function edgeCount(p){
  const {sheet,rows,cols}=paper(),seen=new Set();
  for(let i=0;i<sheet.length;i++)seen.add(sheet[i]+sheet[((Math.floor(i/cols)+Math.floor(p/cols))%rows)*cols+(i%cols+p%cols)%cols]);
  return sheet.length-seen.size;
}
// The edges joined as in reading are told apart from the line just above it in the window (counting goes on from the
// left end of the next row): there, the right edge leads back to the left edge of the same row (V1-1, V2-06; edgeCount).
function edgeNote(){
  if(blind&&phase==='find')return t('左上から横に数えて、間隔の数だけ先の文字が紙からはみ出す組は数えていません。読むときと同じように、右の端の次を同じ行の左の端、下の端の次を上の端として数えても、いちばん高い棒の間隔は変わりません。',
    'A pair is not counted when the letter that many cells ahead, counting across from the top left, would fall off the paper. Counting the way the letters are read, where the right edge leads back to the left edge of the same row and the bottom edge leads back to the top, does not change which gap has the tallest bar.');
  const top=counts.indexOf(Math.max(...counts))+1;
  return t('左上から横に数えて、'+top+'マス先の文字が紙からはみ出す組は数えていません。読むときと同じように、右の端の次を同じ行の左の端、下の端の次を上の端として数え直すと、間隔'+top+'は'+counts[top-1]+'回から'+edgeCount(top)+'回に増えますが、いちばん高い棒であることは変わりません。',
    'A pair is not counted when the letter '+top+' cells ahead, counting across from the top left, would fall off the paper. If you count again the way the letters are read, where the right edge leads back to the left edge of the same row and the bottom edge leads back to the top, gap '+top+' goes from '+counts[top-1]+' to '+edgeCount(top)+' repeats, but it is still the tallest bar.');
}
function symbolTrail(g){
  const {sheet,key}=paper();
  const len=fragment(stage,g).length;
  const marks=Array.from({length:len},(_,i)=>sheet[g*i]);
  // Speech never reads a symbol's transcription ID (T, 5, @ …): the shapes drawn do not match them. A symbol is told
  // by its place in the reading.
  if(!keyShown){
    const buttons=marks.map((s,i)=>'<button type="button" data-decode="'+i+'" aria-label="'+safe(t((i+1)+'文字目の英字を見る','Show letter '+(i+1)))+'">'+Ink.icon(s)+'<b>?</b></button>');
    return '<div class="signalRow letterKeys" role="toolbar" aria-label="'+safe(t('記号の「？」（←→キーで移動）','Question marks under the symbols (arrow keys move)'))+'">'+buttons.join('')+ellipsis+'</div>';
  }
  // The reading goes on past these symbols: "…" at the end of the row (ellipsis), "the first n" read aloud.
  const cells=marks.map(s=>'<div>'+Ink.icon(s)+(keyShown?'<b>'+key[s]+'</b>':'')+'</div>').join('');
  return '<div class="signalRow" role="img" aria-label="'+safe(t('読む順で最初の'+marks.length+'個の記号 → '+fragment(stage,g),'The first '+marks.length+' symbols in reading order → '+fragment(stage,g)))+'">'+cells+ellipsis+'</div>';
}
function needsCompare(){return blind?hasDone(stage):!hasDone(stage)}
// Opening a ? names its letter. Until a pair of different symbols for one letter has been opened, the note
// asks for a one-tap guess about the second symbol, with no verdict, and the reveal answers it.
// The guess is not saved. A new gap starts again.
let twin={p:0,last:-1,ask:null,guess:null,shown:false};
function decodeNote(keys){
  const {sheet,key}=paper(),note=$('decodeNote'),box=$('twinGuess');
  const opened=i=>seenSigns.includes(sheet[i*p]);
  const k=twin.p===p?twin.last:-1;
  let ask=null,text=t('記号と「？」が並ぶ枠を1つ押してみよう。','Choose a tile with a symbol and a question mark.');
  if(k>=0&&opened(k)){
    const sign=sheet[k*p],letter=key[sign];
    const mate=keys.findIndex((_,i)=>sheet[i*p]!==sign&&key[sheet[i*p]]===letter);
    text=t((k+1)+'文字目は'+letter+'。','Letter '+(k+1)+' is '+letter+'. ');
    if(mate>=0&&opened(mate)){
      const guessed=twin.ask?.mate===k?twin.guess:null;
      text+=(guessed==='same'?t('予想どおり、','Just as you guessed, '):guessed?t('予想とは違って、','Unlike your guess, '):'')+
        t('形の違う記号が、同じ英字を表していました。これが同音換字です。',(guessed?'two':'Two')+' different symbols stand for the same letter. This is homophonic substitution.');
      twin.shown=true;
    }else if(mate>=0&&!twin.shown){
      if(twin.ask?.k!==k||twin.ask?.mate!==mate){twin.ask={k,mate};twin.guess=null}
      ask=twin.ask;
      text+=t((mate+1)+'文字目の記号は、'+(k+1)+'文字目と形が違います。'+(mate+1)+'文字目も同じ'+letter+'だと思いますか？',
        'The symbol for letter '+(mate+1)+' has a different shape from the one for letter '+(k+1)+'. Do you think letter '+(mate+1)+' is also '+letter+'?');
    }else text+=mate>=0?t((mate+1)+'文字目の記号も押してみよう。','Select the symbol for letter '+(mate+1)+' too.'):
      t('同じ記号はどこでも'+letter+'です。','This symbol always means '+letter+'.');
  }
  // Set only what changed, so the live regions do not read the same line twice. Numbers keep their units, and the name
  // of the method stays whole (rA-R2).
  if(note.textContent!==text){note.textContent=text;keepUnits(note,/同音換字/)}
  box.hidden=!ask;
  box.querySelectorAll('[data-twin]').forEach(b=>b.setAttribute('aria-pressed',String(!!ask&&twin.guess===b.dataset.twin)));
  const after=ask&&twin.guess?t((ask.mate+1)+'文字目の記号を押して、確かめよう。','Select the symbol for letter '+(ask.mate+1)+' to check.'):'';
  if($('twinNote').textContent!==after)$('twinNote').textContent=after;
}
// A framed symbol in running text, so a symbol shaped like a letter is not read as that letter.
// Speech never gets a transcription ID (the shapes drawn do not match them). Where the sentence needs the symbol
// itself, the caller passes the words to say for it (spoken); otherwise the chip is silent and the sentence
// around it, or a spoken copy of it, says what it is.
function signChip(signs,spoken=''){
  return '<span class="signChip">'+(spoken?'<span class="sr">'+safe(spoken)+'</span>':'')+[...signs].map(s=>Ink.icon(s)).join('')+'</span>';
}
// Keep a symbol's name, its picture and the next particle on one line.
// label: the words kept on one line with the chip. A long English name keeps only its last word there (V3-10: "the
// circle with its top half filled" ran past the window at 320).
function nameSign(label,sign,tail=''){
  return '<span class="chipWord">'+label+signChip(sign)+tail+'</span>';
}
// Pressing "Show all the letters" with the second symbol of a guessed pair still closed answers the guess there, and
// names homophonic substitution, which an opened pair would have named (decodeNote). p, the pair and the guess.
let twinReveal=null;
function twinSign(g){
  const {sheet,key}=paper(),s=Array.from(fragment(stage,g),(_,i)=>sheet[i*g]);
  const r=twinReveal?.p===g?twinReveal:null;
  for(let i=0;i<s.length;i++){
    const j=s.findIndex((ch,k)=>k>i&&ch!==s[i]&&key[ch]===key[s[i]]);
    if(j<0)continue;
    // The pair the guess asked about, if there was one; otherwise the first pair of the reading.
    const [a,b]=r?.pair||[i,j],letter=key[s[a]];
    const lead=r?.guess==='same'?t('予想どおり、','Just as you guessed, '):r?.guess==='diff'?t('予想とは違って、','Unlike your guess, '):'';
    // The places and the name stay whole on a line (rA-R2, rB-R3: 4｜文字目, 同音｜換字 split there before).
    const end=r?t('でした。これが<span class="unbroken">同音換字</span>です。','. This is homophonic substitution.'):'';
    // Read aloud, the places stand in for the symbols.
    const heard=lead+t((a+1)+'文字目と'+(b+1)+'文字目の違う記号は、どちらも'+letter+end,(lead?'the':'The')+' different symbols at letters '+(a+1)+' and '+(b+1)+' both give '+letter+(end||'.'));
    return '<div class="twoSigns"><span aria-hidden="true">'+lead+'<span class="chipWord">'+t('違う記号',(lead?'the different symbols ':'Different symbols '))+signChip(s[a])+t('と',' and ')+signChip(s[b])+t('は、','')+'</span>'+
      t('どちらも'+letter+'<span class="unbroken">（'+(a+1)+'文字目と'+(b+1)+'文字目）</span>'+end,' both give '+letter+' <span class="unbroken">(letters '+(a+1)+' and '+(b+1)+')</span>'+end)+'</span><span class="sr">'+heard+'</span></div>';
  }
  return '';
}
function pathSwitch(){
  const panel=$('traceTypes');
  panel.hidden=retryMode!==0||!attempted||phase!=='find'||!!lesson;
  $('gridBox').classList.remove('readingPath');
  if(panel.hidden)return;
  const run=Array.from(fragment(stage,p),(_,i)=>i*p);
  // Trace reading draws the reading as read, straight from letter to letter (slanting where it goes on to the next row);
  // Count pairs draws the pairs as counted (ink.js counted), where a pair going on to the next row is two lines. The note
  // says so only while such a pair is on the paper (the owner, 12/21). One column keeps the note's place meanwhile
  // (post.css), so the dial below stays put from gap to gap.
  const draw=()=>{
    $('gridBox').classList.toggle('readingPath',showPath);
    if(showPath)board.markPairs(run.slice(0,-1),p,true,true);else board.sample(p);
    panel.querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',showPath===(i===1)));
    const split=!showPath&&!!$('gridBox').querySelector('.traces .split'),note=panel.querySelector('small');
    note.innerHTML=showPath?
      t('緑の線　','Green · ')+run.map(i=>i+1).join(' → '):
      t('赤い線　同じ2文字の組を結びます。','Red · Lines join matching pairs.')+'<span class="splitNote'+(split?'':' off')+'">'+
        // "A row below", not "the next row": past a row's width, the line comes in two rows down (V1-7).
        t('右端から出る線と、下の行の左端から入る線で1組です。',' A line leaving the right edge and one entering at the left edge of a row below make one pair.')+'</span>';
    keepUnits(note);
  };
  panel.innerHTML='<div><button type="button">'+t('組を数える','Count pairs')+'</button><button type="button">'+t('文を読む','Trace reading')+'</button></div><small role="status"></small>';
  panel.querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{showPath=i===1;draw();play('mark')});
  draw();
}
function preview(value){
  if(p!==value){rejected=false;seenSigns=[];twin.p=0;twinReveal=null;if(stage===5&&!keyShown)board.selected(focus)}
  p=value;waitForHint();
  $('range').value=p;$('less').disabled=p===1;$('more').disabled=p===30;
  $('graph').querySelectorAll('button').forEach((b,i)=>{
    b.setAttribute('aria-pressed',i+1===p);
    b.classList.toggle('opened',opened.includes(i+1));
    if(blind)b.setAttribute('aria-label',t('間隔'+(i+1),'Gap '+(i+1))+(i+1===p&&!withheld(p)?t('、'+counts[i]+'回',', '+counts[i]+repeatWord(counts[i])):''));
  });
  $('peaks').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.peak===p));
  syncPeaks();
  const c=counts[p-1],r=withheld(p)?t('間隔 '+p,'Gap '+p):t('間隔 '+p+'、くり返し '+c+'回','Gap '+p+', '+c+repeatWord(c));
  $('range').setAttribute('aria-valuetext',r);
  const group=board.sample(p),a=group[0],{sheet,target}=paper();
  if(retryMode)updateEvidence();
  else if(stage===5&&!keyShown&&!blind&&attempted)$('prompt').textContent=t('グラフの下に並んだ記号の「？」を押すと、対応表の英字が出ます。','Select a ? under a symbol below the graph to see its letter from the key.');
  else if(stage===5&&keyShown&&!blind)$('prompt').textContent=t('英字が続きそうな順番を探そう。紙の下で、赤い組と緑の読み順を切り替えられます。','Look for words. Switch between red pairs and the green reading path below the paper.');
  pathSwitch();
  if(hint)showHint();
  // The cards hide the graph, so the breakdown of its bars would not match anything on screen.
  // A review with the peaks hidden shows no breakdown until the count is out.
  if(stage===4&&!retryMode){
    if(!withheld(p))explainRepeats(group,c);
    else{$('premise').replaceChildren();$('graph').querySelector('.legend').innerHTML=plainLegend()}
  }
  const uncover=stage===5&&attempted&&!keyShown;
  const symbols=stage===5&&attempted;
  const beforeKey=stage===5&&!keyShown;
  const paired=attempted&&!!prior&&prior!==p&&round.includes(prior);
  const compareFirst=retryMode===1||(attempted&&round.length===1&&needsCompare());
  // While the ? tiles are out, the note under them and the line above the paper say what to do: no third copy here.
  // The line under the reading also asks for a second bar (practice and finale alike), so the goal line waits for that too.
  $('goal').hidden=!!retryMode||uncover||compareFirst;
  $('goal').textContent=!attempted?t('棒を1本押すと、書き出しを試せます。','Pick a bar to try an opening.'):
    uncover?'':
    paired?t('読みたい書き出しの「続きを読む」を押そう。','Read on from the opening you prefer.'):
    needsCompare()?t('1本だけでは決められません。もう1本選んで比べよう。','One bar cannot settle it. Choose a second bar and compare.'):
    t('書き出しを読んで、続きも英語になるか確かめよう。','Read the opening, and check that what follows is English too.');
  const sample=sheet[a]+sheet[a+p];
  if(stage!==4){
    const repeats=group.length-1;
    $('graph').querySelector('.legend').innerHTML=attempted&&!withheld(p)?
      t('紙面全体','All pairs')+'<span>'+Ink.icon(sample[0])+Ink.icon(sample[1])+
      t(' '+repeats+'回 ＋ ほか '+(c-repeats)+'回 ＝ <b>'+c+'回</b>',
        ' '+repeats+' + other pairs '+(c-repeats)+' = <b>'+c+'</b>')+'</span>':plainLegend();
  }
  const sampleKey=keyShown?' <span class="keyTo">'+t('→ 英字では','→ letters ')+'<b class="type">'+paper().key[sample[0]]+paper().key[sample[1]]+'</b></span>':'';
  // Some practice symbols look like letters. Frame them as symbols, and mark where the letters begin.
  // The finale leaves out the letters: the pairs become IN only while the letter is read.
  const example=stage===4?(withheld(p)?'':'<button id="breakdown" class="textLink" aria-haspopup="dialog">'+t('くり返しの内訳','See all repeats')+'</button>'):
    // Speech names no symbol: "Symbol pair, seen n times" (the chips stay silent, the × is shown only).
    '<span class="pairSign">'+t('記号','Symbol pair ')+signChip(sample)+t('の組が'+group.length+'つ','<span class="pairCount" aria-hidden="true"> ×\u00a0'+group.length+'</span><span class="sr">, seen '+(group.length===2?'twice':group.length+' times')+'</span>')+(stage===5?sampleKey:'')+'</span>';
  // The finale's opening asks whether reading across gives English (rowBox): the reading at gap 1, which is reading
  // across, waits under the graph until the question is answered or a bar is chosen.
  const across=stage===6&&p===1&&!attempted&&!rowGuess&&!retryMode&&!blind;
  $('reading').innerHTML='<div class="numbers">'+t('間隔','Gap')+' <strong>'+p+'</strong>'+(withheld(p)?'':'<span>'+t('くり返し合計','Total repeats')+' <strong>'+c+'</strong>'+t('回','')+'</span>')+'</div>'+
    '<div class="some">'+example+'<span>'+(beforeKey?t(attempted?'左上から記号を拾う ↓':'棒を選んで記号を拾う',attempted?'Symbols from the top left ↓':'Choose a bar to pick up symbols'):
      across?t('棒を選んで試し読み','Choose a bar to try a reading'):t('左上から試し読み','Trial reading')+' <b class="type">'+fragment(stage,p)+ellipsis+'</b>')+'</span></div>'+
    (symbols?symbolTrail(p):'')+
    (symbols&&keyShown?twinSign(p):'');
  if($('breakdown'))$('breakdown').onclick=()=>dialog('breakdown');
  const alt=paired?prior:0;
  // Each card shows an opening, the start of its reading: "…" (ellipsis).
  const card=g=>'<button type="button" class="slip readChoice" data-choice="'+g+'"'+(g===p?' id="commit"':'')+'><small>'+(withheld(g)?t('間隔'+g,'Gap '+g):t('間隔'+g+' ・ '+counts[g-1]+'回','Gap '+g+' · '+counts[g-1]+repeatWord(counts[g-1])))+'</small><code>'+fragment(stage,g)+ellipsis+'</code><span>'+t('続きを読む','Read on')+' →</span></button>';
  let copy=t('棒を2本選んで読み比べよう。隣へは「−」「＋」で動けます。','Try two bars and compare. Use − and + to move to the next bar.');
  if(attempted){
    if(blind)copy=t('このまま英語が続きそうですか？　別の間隔も試せます。','Does the English seem to go on? You can also try another gap.');
    // The letters after IRON are only the start of what follows: "…" (ellipsis), as after TEN in Practice 1's lesson 5.
    else if(stage===6&&p===1)copy=t('IRON は英単語ですが、次の CAOOI'+ellipsis+' は？　1語だけでは偶然かもしれません。','IRON is a word, but what about the letters after it (CAOOI'+ellipsis+')? One word alone could be chance.');
    else if(stage===6&&p===5)copy=t('30回もくり返します。IAE の先まで読んで、別の山と比べてみよう。','That’s 30 repeats. Read on past IAE, and compare it with another peak.');
    else if(stage===4&&p===2)copy=t('間隔1の16回から14回に減りました。もっと高い棒では、英語が続くでしょうか。','The repeats dropped from 16 at gap 1 to 14. Would a taller bar keep the English going?');
    else copy=t('英単語が続きそうですか？　別の棒を押すと、2つの読み方を見比べられます。','Do English words seem to follow? Select a different bar to compare the two readings.');
  }
  if(uncover){
    $('response').innerHTML='<p class="observation" id="decodeNote" role="status"></p>'+
      '<div class="twinGuess" id="twinGuess" role="group" aria-labelledby="decodeNote" hidden>'+guessCall()+'<div class="turnOptions">'+
      [['same',t('同じ英字だと思う','Same letter')],['diff',t('違う英字だと思う','Different letter')]].map(([v,label])=>'<button type="button" data-twin="'+v+'" aria-pressed="false">'+label+'</button>').join('')+
      '</div><p id="twinNote" role="status"></p></div>'+
      '<button id="decodePair" class="primary">'+t('試し読みに英字を重ねる','Show all the letters')+icon('next')+'</button>';
    const keys=[...$('reading').querySelectorAll('[data-decode]')];
    // The ? tiles are one stop for Tab (a toolbar): the arrow keys move along them. So the guess below is one Tab
    // away from the tile just opened, and one Shift+Tab leads back to the tile it asks about.
    const rove=i=>keys.forEach((b,j)=>{b.tabIndex=j===i?0:-1});
    rove(twin.p===p&&twin.last>=0?twin.last:0);
    $('reading').querySelector('.letterKeys').onkeydown=e=>{
      const i=keys.indexOf(document.activeElement);
      const to=i<0?undefined:{ArrowLeft:i-1,ArrowRight:i+1,Home:0,End:keys.length-1}[e.key];
      if(to===undefined||to<0||to>=keys.length)return;
      e.preventDefault();rove(to);keys[to].focus();
    };
    const openKeys=()=>keys.forEach((el,i)=>{
      const sign=sheet[i*p];
      if(!seenSigns.includes(sign))return;
      el.classList.add('opened');el.querySelector('b').textContent=paper().key[sign];
      el.setAttribute('aria-label',t((i+1)+'文字目　','Letter '+(i+1)+' is ')+paper().key[sign]);
    });
    keys.forEach((btn,k)=>btn.onclick=()=>{
      const sign=sheet[k*p];
      if(!seenSigns.includes(sign))seenSigns.push(sign);
      if(twin.p!==p)twin={p,last:-1,ask:null,guess:null,shown:false};
      twin.last=k;rove(k);
      openKeys();decodeNote(keys);
      board.selected(k*p);play('mark',.6);
    });
    $('twinGuess').querySelectorAll('[data-twin]').forEach(btn=>btn.onclick=()=>{
      twin.guess=btn.dataset.twin;decodeNote(keys);play('mark',.6);
      // The note now asks to open that symbol: Shift+Tab from the guess lands on it.
      if(twin.ask)rove(twin.ask.mate);
    });
    openKeys();decodeNote(keys);
    $('decodePair').onclick=ev=>{
      revealClick=pointerSpot(ev);
      // A guess still open (its second symbol closed) is answered here, and the method named once (twinSign).
      if(!twin.shown){
        const ask=twin.p===p?twin.ask:null;
        twinReveal={p,guess:ask&&twin.guess||'',pair:ask?[Math.min(ask.k,ask.mate),Math.max(ask.k,ask.mate)]:null};
        twin.shown=true;
      }
      remember();keyShown=true;board.selected(focus);preview(p);play('pair');
      const next=$('commit')||$('compare')||$('range');
      next.focus({preventScroll:true});
      next.scrollIntoView({block:'nearest'});
      announce(spoken($('reading')));
    };
    $('ledger').innerHTML=ledgerHTML(stage);inspectTrials($('ledger'));
    return;
  }
  if(attempted&&alt&&!compareFirst&&!(stage===6&&[1,5].includes(p))&&!(stage===4&&p===2))copy=t('最初の1語だけでなく、続きも英語になるか確かめよう。','Look beyond the first word, and check that what follows is English too.');
  if(compareFirst)copy=blind?t('別の間隔も試し、書き出しを読み比べよう。','Try another gap. Compare the two openings.'):
    stage===5?t('別の棒をもう1本押して、読み比べよう。','Choose one more bar to compare.'):
    t('別の棒も押そう。2本の棒の書き出しを並べて、続きを読む方を選べます。','Try a different bar. Then you can compare the two openings and choose one to keep reading.');
  if(retryMode)copy=retryMode===1?'':t('文の途中でも書き出しでも、英語が続きそうですか？','Do both parts read like English?');
  $('response').innerHTML=(attempted&&alt&&!compareFirst&&!retryMode?'<div class="slips">'+[alt,p].sort((a,b)=>a-b).map(card).join('')+'</div>':'')+
    (attempted&&!compareFirst&&(!alt||retryMode)?'<button id="commit" class="primary">'+t('間隔'+p+'で続きを確かめる','Read on at gap '+p)+icon('next')+'</button>':'')+
    '<p class="observation">'+copy+'</p>'+
    '<div class="extraClues">'+(attempted&&!blind?'<button class="textLink" id="compare">'+t('グラフで別の棒を選ぶ ↑','Pick another bar ↑')+'</button>':'')+
    '<button class="textLink" id="wordHint" aria-expanded="false" aria-controls="wordNote">'+t('英単語のヒント','Word clue')+'</button></div>'+
    '<p class="tagNote" id="wordNote" hidden></p>';
  if(beforeKey)$('wordHint').hidden=true;
  if(retryMode)$('wordHint').textContent=t('文の途中の英単語ヒント','Word clues for the middle');
  $('wordHint').onclick=()=>{
    const el=$('wordNote');
    el.hidden=!el.hidden;
    $('wordHint').setAttribute('aria-expanded',!el.hidden);
    el.textContent=retryMode?{
      4:t('TIDE は「潮」、SKY は「空」。ほかの文字も合わせて読めるかな？','Both TIDE and SKY are words. What can you read around them?'),
      5:t('BY WIRE は「電信で」、BERATE は「しかる」。どちらも英語です。手紙の書き出しや題に合うのは？','BY WIRE means “by telegram,” and BERATE means “to scold.” Both are English. Which fits the opening and the title?'),
      6:t('TIE は「結ぶ」、TRY は「試す」。そのあとに続く3文字にも注目しよう。','TIE and TRY are both verbs. What about the three letters that follow?')
    }[stage]:alt?[alt,p].sort((a,b)=>a-b).map(g=>t('間隔'+g+'　','Gap '+g+' · ')+DeskClues.words(stage,g,t)).join('\n'):DeskClues.words(stage,p,t);
    if(!el.hidden){announce(el.textContent);el.scrollIntoView({block:'nearest'})}
  };
  if($('commit')){
    if(rejected)showContinuation();
    if(!$('commit').classList.contains('readChoice'))$('commit').onclick=ev=>{
      if(repeatedReveal(ev))return;
      if(rejected){focusGraph();return}
      if(p!==target){
        rejected=true;
        // A held-back count comes out with the continuation (the button is rebuilt, so the focus goes back to it).
        if(withheld(p)){opened.push(p);preview(p);$('commit').focus({preventScroll:true})}else showContinuation();
        play('tick');announce($('response').querySelector('p').textContent);return
      }
      jot(p);readChoice(ev);
    };
  }
  if($('compare'))$('compare').onclick=()=>{
    const note=t('今は間隔'+p+'です。比べたい棒をもう1本選んでください。','Gap '+p+' is selected. Choose a second bar to compare.');
    $('response').querySelector('p').textContent=note;
    focusGraph();announce(note);
  };
  $('response').querySelectorAll('.slip').forEach(btn=>btn.onclick=ev=>{
    if(repeatedReveal(ev))return;
    const gap=+btn.dataset.choice;
    if(gap!==p)choose(gap);
    if(gap===target){jot(gap);readChoice(ev);return}
    rejected=true;
    if(withheld(gap)){opened.push(gap);preview(p)}else showContinuation();
    play('tick');
    const msg=$('response').querySelector('.observation');
    $('commit').focus({preventScroll:true});announce(msg.textContent);
    msg.scrollIntoView({block:'nearest'});
  });
  $('ledger').innerHTML=ledgerHTML(stage);
  inspectTrials($('ledger'));
}
// Revealing the key replaces a button with the cards. Ignore only a second
// pointer click at that same spot. A keyboard choice is always intentional.
function pointerSpot(ev){
  return ev.detail>0?{time:ev.timeStamp,x:ev.clientX,y:ev.clientY}:null;
}
function repeatsSpot(ev,last){
  return last&&ev.detail>0&&ev.timeStamp-last.time<460&&
    Math.hypot(ev.clientX-last.x,ev.clientY-last.y)<16;
}
function repeatedReveal(ev){
  const last=revealClick;
  revealClick=null;
  return stage===5&&repeatsSpot(ev,last);
}
function focusGraph(){
  if(retryMode){$('scraps').querySelector('.slip').focus();return}
  $('range').focus({preventScroll:true});$('graph').scrollIntoView({block:'center'});
}
function showContinuation(){
  const {sheet,key}=paper(),first=fragment(stage,p);
  let more='';
  for(let i=first.length;i<first.length+5&&i*p<sheet.length;i++)more+=key[sheet[i*p]];
  // The second tallest bar of the finale: none of its repeats meet in the reading order.
  const chance=stage===6&&p===5?t('間隔'+p+'の'+counts[p-1]+'回は、偶然そろった組でした。高い棒でも偶然のことがあるので、こうして続きを読んで決めます。',
    'The '+counts[p-1]+' repeats at gap '+p+' were chance pairs. Even a tall bar can come from chance, so read on like this to decide.'):'';
  // The next letters are only part of the reading too, unless they reach the edge of the paper: "…" (ellipsis), with no
  // period after it in English. Letters and numbers only, so the note can take the mark as HTML.
  const goesOn=(first.length+more.length)*p<sheet.length,next=more+(goesOn?ellipsis:''),stop=goesOn?' ':'. ';
  $('response').querySelector('p').innerHTML=more
    ?(chance?t('同じ間隔で続きを読むと、'+first+' の次は '+next+'。','Continuing from '+first+' gives '+next+stop)+chance:
      t('同じ間隔で続きを読むと、'+first+' の次は '+next+'。別の間隔で、もっと長く読めるか試そう。','Continuing from '+first+' gives '+next+stop+'Try another gap and see if you can read further.'))
    :t(first+' で紙の端に着きます。別の間隔を試そう。',first+' reaches the edge of the paper. Try a different gap.');
  if($('commit').classList.contains('readChoice')){
    $('commit').classList.add('checkedGap');
    $('commit').querySelector('span').textContent=t('もう一度見る','Check again');
    return;
  }
  $('commit').textContent=retryMode?t('別のカードを選ぶ ↑','Try the other card ↑'):t('別の間隔を選ぶ ↑','Choose another gap ↑');
}
// The finale's sentences on the solvers' candidate orders, shown once the first question is answered or a bar tried.
function showSolvers(){$('premise').querySelector('.keyRole .solvers')?.removeAttribute('hidden')}
function choose(n){
  if(phase!=='find'||lesson||n<1||n>30)return;
  if(trial!==n)prior=trial;
  trial=n;attempted=true;rejected=false;jot(n);preview(n);showSolvers();
  if(!retryMode){
    const action=$('decodePair')||$('commit')||$('response').querySelector('.observation');
    if(stage===5&&!keyShown&&innerWidth<770&&$('reading').getBoundingClientRect().bottom>innerHeight-8)
      $('reading').scrollIntoView({block:'center'});
    else if(action&&action.getBoundingClientRect().bottom>innerHeight-10&&$('graph').getBoundingClientRect().top>50)
      action.scrollIntoView({block:'nearest'});
  }
  play('tick');
  if(retryMode===1)announce($('retryTask').textContent+' '+fragment(stage,p));
  else if(stage===5&&!keyShown)announce(spoken($('response')));
  else announce($('range').getAttribute('aria-valuetext')+' '+fragment(stage,p)+' '+spoken($('response')));
}
// On a first reading, let the player test both paths before the full reveal.
function readChoice(ev){
  if(stage!==6||hasDone(6)){
    startReading();
    readClick=pointerSpot(ev);
    return;
  }
  remember();stop();phase='fold';folds=[];focus=null;hint=0;
  renderDesk();play('paper');
  $('foldTitle').focus({preventScroll:true});
  $('fold').scrollIntoView({block:'nearest'});
}
function drawFold(){
  board.trace(9,true,false);
  const {sheet,key}=paper();
  const straight=Array.from({length:6},(_,i)=>key[sheet[(9+i)*19]]).join('');
  // A player who has done neither practice letter with a wrap (Practices 1 and 4) is not told "as in practice" (V1-9):
  // their way is then described, not recalled. One who has done one of them is reminded of that one only (4.2).
  const practiced=hasDone(4)||hasDone(5);
  const which=hasDone(4)&&hasDone(5)?t('練習1・4','Practices 1 and 4'):hasDone(4)?t('練習1','Practice 1'):t('練習4','Practice 4');
  $('fold').innerHTML='<div class="fine">'+t('Z340　間隔19 ・ 9文字目','Z340 · GAP 19 · LETTER 9')+'</div>'+
    '<h2 tabindex="-1" id="foldTitle">'+t('右端の A の次は？','What comes after the A at the right edge?')+'</h2>'+
    '<details id="straight"><summary>'+t('このまま横に19マスずつ進むと？','What if you keep moving 19 cells across?')+
      '<span class="type" lang="en">I HOPE YOU A<mark>'+straight+'</mark>…</span></summary>'+
      '<p>'+t('9行17列は153番。横に19マス進むと、次の行の17マスと、その下の2マスで11行2列（172番）です。','Row 9 ends at cell 153. Count all 17 cells of row 10 and two more. That lands at row 11, column 2 (cell 172).')+'</p>'+
      '<div class="foldKey">'+[8,9,10].map(i=>'<span>'+(1+i*19)+t('　',' ')+Ink.icon(sheet[i*19])+' → '+key[sheet[i*19]]+'</span>').join('')+'</div>'+
      '<p>'+(practiced?t('先まで読んでも言葉が続きません。間隔19の山は、練習と同じく、読む順番の手がかりです。','The letters stop making sense. As in the practice letters, the peak at gap 19 is a clue to the reading order.'):
        t('先まで読んでも言葉が続きません。間隔19の山は、読む順番の手がかりです。','The letters stop making sense. The peak at gap 19 is a clue to the reading order.'))+'</p></details>'+
    // Three times in a row the gap has been a row and one or two more (14, 17, 19): where 19 came from first (the
    // peak), then how it splits on this paper (H10, K10: no "not from the width of a row", which read as a riddle).
    '<p>'+t('19は、グラフの山で見つけた数です。この紙は横17マスなので、<span class="unbroken">19＝17＋2</span>。今度は<span class="unbroken">下へ1行</span>、<span class="unbroken">右へ2列</span>と分けて動かします。',
      'You found 19 at the peak in the graph. The paper is 17 cells across, so <span class="unbroken">19 = 17 + 2</span>. This time, move one row down and two columns right as separate steps.')+'</p>'+
    // Start from what the practice letters did. The section is named only after the comparison (D7).
    // The edges join differently from letter to letter (as the other letters say), so the English decides here.
    // The practice letters were not compared, so no "too" ("でも").
    '<p>'+(practiced?t(which+'では、紙の下の端まで下りてから上に戻りました。','In '+which+', the path went all the way down to the bottom edge before returning to the top. '):
      t('練習1・4の手紙は、紙の下の端まで下りてから上に戻る読み方でした。','The letters in Practices 1 and 4 are read all the way down to the bottom edge before going back to the top. '))+
      t('端のつなぎ方は手紙ごとに違うので、Z340では続きを読んで、英語が続くつなぎ方を探します。','Each message can join its edges in its own way, so for Z340, read on and look for the way that keeps the English going.')+'</p>'+
    // The step right, in words too (H10): past column 17, the path comes back to column 1 of the same row.
    '<div class="foldMap"><span>'+t('右へ2列','Right 2')+'</span><strong>'+t('17列 → 1列 → 2列','Col 17 → col 1 → col 2')+'</strong>'+
    '<small class="foldWrap">'+t('17列の右は、同じ行の1列に戻ります。','Past column 17, the path comes back to column 1 of the same row.')+'</small>'+
    '<span>'+t('下へ1行','Down 1')+'</span><strong data-dest="10">'+t('下へ進む → 10行2列','Go down → row 10, col 2')+'</strong>'+
    '<strong data-dest="9">'+t('上に戻る → 1行2列','Wrap → row 1, col 2')+'</strong></div>'+
    // Going down comes first. The way back up is offered once going down has broken the English after row 9 (G19).
    '<p id="foldTask" aria-live="polite"></p><div class="turnOptions">'+[10,9].map(n=>'<button data-fold="'+n+'"><b>'+
      (n===9?t('ここで上に戻る','Wrap to the top here'):practiced?t('練習と同じく下へ進む','Go down, as in '+which):t('下の端まで進む','Go down to the bottom edge'))+'</b>'+
      '<span class="type" lang="en"></span></button>').join('')+'</div>'+
    // With the way back up, where such a reading came from (H27, the blog research: on December 3, 2020, the phrases
    // first came from a candidate that split the 20 rows into blocks of 9, 9, 1 and 1). "Section" is named only later.
    '<p id="foldSource" class="foldSource" hidden>'+t('解読チームが試した並べ方の候補にも、紙を上下のかたまりに分け、かたまりの中で上に戻って読むものが入っていました。',
      'The orders the solvers tried included some that split the paper into blocks, one above another, and wrapped back to the top inside each block.')+'</p>'+
    '<div id="foldOutcome" aria-live="polite" aria-atomic="true"></div>'+
    '<div id="foldActions" hidden><p class="foldWarn">'+t('この先の手紙の全文には、<span class="unbroken">死や暴力</span>に触れる文があります。','The full letter ahead mentions death and violence.')+'</p>'+
    '<label class="briefOption"><input id="briefFold" type="checkbox"> '+t('死や暴力に触れる全文を省き、要旨だけ読む','Read a summary instead of the full text about death and violence')+'</label>'+
    '<b>'+t('どちらで続きを読む？','Which way will you read on?')+'</b>'+
    '<div class="turnOptions"><button id="readNine" class="primary">YOU ARE '+icon('next')+'</button>'+
    '<button id="readTen" class="primary">YOU AAU '+icon('next')+'</button></div></div>'+
    '<button id="backToGaps" class="textLink">'+t('← 間隔を選び直す','← Choose another gap')+'</button>';
  keepUnits($('fold'));
  const choices=$('fold').querySelectorAll('[data-fold]');
  // data-fold names the row after row 9: 10 goes on down the whole paper as in practice (it wraps only at
  // row 20), 9 wraps to row 1 inside the block. folds keeps these names.
  const limit=n=>n===9?9:paper().rows;
  function compare(){
    const row=folds.at(-1),both=folds.length===2,offered=folds.length>0;
    // Set as HTML so that 2文字 stays on one line in every browser. Only a changed line is set (a live region).
    const task=both?t('下へ進むか上に戻るかで、次の<span class="unbroken">2文字</span>が変わります。','Going down or wrapping here changes the next two letters.'):
      !row?t('まず、下へ進んで、次の<span class="unbroken">2文字</span>を読もう。','First, go down and read the next two letters.'):
      t('<span class="unbroken">9行目</span>の次で、英語が崩れました。<span class="unbroken">9行目</span>から上に戻る読み方も試して、次の<span class="unbroken">2文字</span>を読み比べよう。','The English broke after row 9. Also try wrapping to the top after row 9, and compare the next two letters.');
    if($('foldTask').innerHTML!==task)$('foldTask').innerHTML=task;
    choices.forEach(btn=>{
      const n=+btn.dataset.fold;
      btn.hidden=n===9&&!offered;
      btn.setAttribute('aria-pressed',n===row);
      btn.querySelector('span').innerHTML=folds.includes(n)?DeskClues.foldText(limit(n)):'I HOPE YOU A··';
    });
    $('fold').querySelectorAll('[data-dest]').forEach(el=>{el.hidden=+el.dataset.dest===9&&!offered;el.classList.toggle('active',+el.dataset.dest===row)});
    // The solvers' candidate that wrapped inside blocks only once both ways have been read: before the way back up is
    // tried, it would tell what the comparison is for (D7, V1-2).
    $('foldSource').hidden=!both;
    $('foldOutcome').innerHTML=row?DeskClues.turnReading(limit(row),t):'';
    if(both)$('foldOutcome').lastElementChild.remove();
    keepUnits($('foldOutcome'));
    $('foldActions').hidden=!both;
  }
  choices.forEach(btn=>btn.onclick=()=>{
    const n=+btn.dataset.fold;
    $('straight').open=false;
    folds=folds.filter(v=>v!==n).concat(n);
    compare();play('pair');
    const last=folds.length===2?$('foldActions'):$('foldOutcome');
    if(last.getBoundingClientRect().bottom>innerHeight&&last.getBoundingClientRect().bottom-$('foldTask').getBoundingClientRect().top<innerHeight-20)
      last.scrollIntoView({block:'nearest'});
  });
  $('readTen').onclick=()=>{
    folds=[9,10];compare();play('tick');
    // Its numbers keep their units before it goes into the live line, as the line above it (V2-02: 1行｜目).
    const tip=document.createElement('p');
    tip.className='foldTip';
    tip.textContent=t('YOU AAU の AAU は英語になりません。1行目に戻ると、次の2文字は RE。YOU ARE なら「あなたは〜です」と読めます。','AAU does not form a word here. Returning to the first row gives RE, completing YOU ARE.');
    keepUnits(tip);$('foldOutcome').append(tip);
    $('foldActions').scrollIntoView({block:'nearest'});
  };
  $('readNine').onclick=startReading;
  // The same choice as on the graph page, offered again just before the full letter appears.
  $('briefFold').checked=brief();
  $('briefFold').onchange=()=>{setSummary($('briefFold').checked)};
  $('backToGaps').onclick=()=>{revisit(past,future);focusGraph()};
  compare();
}
function startReading(){
  if(!hasDone(stage))saved.shownScenes[stage]??=[];
  const fromFold=stage===6&&phase==='fold',fromAnswers=$('deck').classList.contains('answer');
  remember();retrace=fromFold;
  $('jumpEnd')?.remove();$('flipPaper')?.remove();$('gridBox').classList.remove('showCipher');
  stop();$('fold').hidden=true;phase='read';step=0;paused=false;lifted=false;waitAt=-1;original=false;hint=0;focus=null;heights.open=false;hunted=[];board.selected(null);lens();showHint();
  $('helper').hidden=true;$('prompt').hidden=true;
  body.classList.add('reading');
  $('traceTypes').hidden=true;$('gridBox').classList.remove('readingPath');
  $('experiment').hidden=true;$('playback').hidden=false;answerLayout();buildReader();showStep(true);
  $('pause').focus({preventScroll:true});play('pair');
  // A replay from a read letter (one column from 770px to 1023px, H14) puts the paper beside the notes again.
  if(innerWidth<770||fromAnswers&&oneColumnAnswers()) $('deck').scrollIntoView({block:'start'});
  // The first replay a player meets waits at letter 0 for Play, with its frame and line (H1): its note can be read, and
  // Slow chosen, before the letters move. So does the finale's reading from the wrap page, whose note says that it
  // starts again from letter 1 (H5). A narrow screen brings that note up with Play, as at a held note (Play then
  // returns to the paper). Reduced motion waits there too.
  if(firstReplay()||retrace){pause();notesInView(true);return}
  if(calm()){pause();return}
  tickLater(2150);
}
let revealScenes=()=>{};
// Letter 306 in the summary setting, as its heading and its name in the scene list: where the six symbols of row 10
// are read, without the words LIFE IS (G3; the owner, 12/21). The full text names it LIFE IS in both places.
const sixPlace=()=>t('6字を読む位置','Where the six symbols are read');
// The button at dawn and the window it opens (one name, rA-R10). In the summary setting they keep G3 as letter 306 does:
// the six symbols, not the words LIFE IS (V1-3, V2-01; the window's text follows, clues.js notes).
const notesName=()=>brief()?t('2組の位置・例外と6字を読む位置','The two pairs, the exceptions, and where the six symbols go'):
  t('2組の位置・例外と LIFE IS の別の読み方','The two pairs, the exceptions, and where LIFE IS goes');
function sceneStops(id){
  return {
    4:[[1,'最初のT','The first T'],[7,'下端','Bottom edge'],[8,'上端に戻る','Wrap around'],[81,'もう1つの THE','Another THE',2]],
    // 18 is named as its heading asks (the two dotted pairs on the paper).
    5:[[10,'ONCE','ONCE',1],[14,'上端に戻る','Wrap around'],[18,'点線の2組を探す','Find the two dotted pairs'],[38,'もう1つの CE','A different CE',0],[132,'最初の SPACE','First SPACE',2],[169,'次の SPACE','Next SPACE',3]],
    // Each exception is named once its fix is found, or once the reading has gone past it: its name is the answer.
    // Until then the three keep numbered placeholders. Before letter 1 names the sections, 154 is just "from row 10".
    6:[[1,'区画と名づける','Naming the sections',[1,'名づける所','Naming']],[9,'9行目の端','End of row 9'],[10,'1行目へ','Back to row 1'],[17,'HAVING','HAVING',1],[84,'POINT','POINT',2],[154,'次の区画','Next section',[1,'10行目から','From row 10']],
      [249,'15行目の書き間違い','Slip in row 15',[249,'1つ目の立ち止まる所','Stop 1',true]],[301,'並べ替えなしの6字','Six symbols, not rearranged',[301,'2つ目の立ち止まる所','Stop 2',true]],[306,'LIFE IS','LIFE IS',-1],[307,'最後の2行','Last two rows',[307,'3つ目の立ち止まる所','Stop 3',true]]]
  }[id]||[];
}
function scenes(){
  const stops=sceneStops(stage);
  $('returnToRecord')?.remove();
  if(phase==='read'&&past.at(-1)?.phase==='recap'){
    const back=document.createElement('button');
    back.type='button';back.id='returnToRecord';back.className='textLink';
    back.textContent=t('← 振り返りに戻る','← Back to your record');
    back.onclick=()=>revisit(past,future);
    $('scenes').after(back);
  }
  $('scenes').innerHTML='<button id="prev">'+t('← 1字戻る','← Back 1')+'</button><select id="jump" aria-label="'+t('場面を選んで一時停止','Jump and pause')+'"><option value="">'+t('場面を選んで停止','Jump and pause')+'</option>'+
    stops.map(([n])=>'<option value="'+n+'"></option>').join('')+'</select>';
  const options=$('jump').options;
  revealScenes=()=>{
    for(const [i,[n,j,e,pair]] of stops.entries()){
      // A list gives its own placeholder and the letter that reveals the name. An exception waits for its fix.
      const [from,wj,we,fix]=Array.isArray(pair)?pair:[n];
      const waiting=wj?t(wj,we):pair===-1?t('6字の並び','Six symbols'):pair===0?t('記号の見比べ','Compare symbols'):t(pair+'組目','Pair '+pair);
      const named=pair===undefined||hasDone(stage)||(fix?fixes[n].found||step>n:step>=from);
      const name=stage===6&&n===306&&brief()?sixPlace():t(j,e);
      const label=n+t('　',' · ')+(named?name:waiting);
      if(options[i+1].textContent!==label)options[i+1].textContent=label;
    }
  };
  $('jump').onchange=e=>{if(e.target.value)seek(+e.target.value,'jump')};
  $('prev').onclick=()=>seek(step-1,'prev');
}
// The list shows the scene the reading stands on, or its placeholder between scenes. A closed list then moves
// to the next or previous scene with the arrow keys (Chromium and Firefox change it at once), and choosing any
// other scene still fires change.
function syncJump(){
  const list=$('jump');
  if(!list)return;
  const here=[...list.options].some(o=>o.value===String(step))?String(step):'';
  if(list.value!==here)list.value=here;
}
function seek(n,id){
  if(n<0||n>=paper().sheet.length)return;
  if(phase==='done'){toggleDay(false);startReading()}
  if(!paused)pause();
  focus=null;board.selected(null);lens();
  step=n;showStep(true);play('mark',.55);
  ($(id).disabled?$('step'):$(id)).focus({preventScroll:true});
  announce(step+' / '+paper().sheet.length+' '+said($('beat').textContent,proofText()));
}
// The finale's summary, at dawn and on the Solution tab of the archive's Z340 key: no words of killing or death (the
// owner's decision, A1).
const finaleGist=()=>t('書き手は、テレビ番組に出たのは自分ではないと否定しています。否定しているのは、手紙の17日前に、ゾディアックを名乗る人物が生放送のテレビ番組に電話をかけた件です。また、楽園へ行くことについての自分の考えを述べています。どちらも手紙の中での主張です。',
  'The writer denies being the one on the TV show. This refers to a call that someone claiming to be Zodiac made to a live TV program 17 days before this letter. The writer also describes beliefs about going to paradise. Both are the writer’s own claims.');
// Context for the full text, at dawn and in the archive: the TV call the writer denies, and what a gas chamber was.
const finaleNote=()=>t('書き手は、テレビ番組に出たのは自分ではないと否定しています。否定しているのは、手紙の17日前に、ゾディアックを名乗る人物が生放送のテレビ番組に電話をかけた件です。ガス室は、カリフォルニア州で死刑の執行に使われていた部屋です。',
  'The writer denies being the one on the TV show. This refers to a call that someone claiming to be Zodiac made to a live TV program 17 days before this letter. A gas chamber is a room that was used for executions in California.');
// n: the letter (the one on the desk unless the archive asks for the finale's, keyResult).
function translation(n=stage){
  const text={
    4:['船は海の向こうの港へ向かっています。朝の海は穏やかで、空は晴れわたっています。'],
    1:['船が岬の近くまで来ています。このあたりは霧が深いので、船には灯台の光が必要です。わたしはランプに火をともします。ゆっくりおやすみ、友よ。'],
    2:['灯台は岬に立っています。毎晩、わたしは階段をのぼって、ランプに火をともします。今夜は深い霧が波の上にかかっているので、日がのぼるまでランプのそばにいます。'],
    5:['かつて人々は、電線を通して遠くまで伝言を送りました。短い信号と長い信号は、音が違います。','電信技師は、決まったパターンでキーをたたいて1文字を送ります。文字と文字の間は、1文字の中の信号と信号の間よりも長く空けます。'],
    6:['私を捕まえようとして、ずいぶん楽しんでくれているといい。テレビ番組に出たのは私ではない。そこで、私について1つ言っておこう。','私はガス室を恐れていない。そうなれば、もっと早く楽園に行けるからだ。私にはもう、そこで私のために働く奴隷が十分にいる。ほかの人は楽園に着いても何も持っていない。だから死を恐れるのだ。','私は恐れていない。楽園での新しい暮らしは楽なものになるとわかっているからだ。生とは死だ。']
  }[n];
  return '<details class="translation"'+(n!==6&&saved.lang==='ja'?' open':'')+'><summary>'+t('日本語訳','Japanese translation')+(n===6?t('（死や暴力に言及）',' (mentions death and violence)'):'')+'</summary><div lang="ja">'+
    // Both places of LIFE IS read all 340 symbols as English. Why the screen and the translation differ is said here,
    // in one place (G16): the English on screen follows this desk's reading order, the translation the solvers' paper.
    (n===6?'<small>以下は手紙の書き手の主張です。誤記と思われるつづりは意味を補いました。'+
      'LIFE IS を読む位置には2つの案があり、どちらでも340個の記号がすべて英文になります。画面の英文は、この机の読み順どおり、最後の2行の前で読む案です。訳は、解読チームの論文と同じく最後の DEATH の直前に置く案で意訳したので、語順が画面の英文と異なります。</small>':'')+
    (n===6?'<div class="endings"><b>画面の英文（この机の読み順）</b><div>MY NEW <mark>LIFE IS</mark> LIFE WILL BE … PARADICE DEATH</div><b>訳の読み方（論文の案）</b><div>MY NEW LIFE WILL BE … PARADICE <mark>LIFE IS</mark> DEATH</div></div>':'')+
    text.map(s=>'<p>'+s+'</p>').join('')+'</div></details>';
}
// The summary setting reads letters 1–91 of the finale as the full text does: I HOPE YOU ARE HAVING … WHICH BRINGO UP
// A POINT ABOUT ME (z340.json pt[:91]) has no word of death or violence, and holds both IN pairs (letters 15–16 and
// 82–83). Letter 92 begins I AM NOT AFRAID OF THE GAS CHAMBER: from there no English is built into the page, shown,
// drawn on the paper or spoken, only how many letters of each section read as English (syncTally). The three
// exceptions keep their own short stretches (clues.js), as decided on 2026-12-20.
const briefLimit=91;
const veiled=k=>brief()&&k>=briefLimit;
function buildReader(){
  scenes();
  const {text,order,key,sheet}=paper();
  $('hideLetter')?.remove();$('spellNote')?.remove();
  // The paper keeps its symbols in the summary setting, but for the cells of letters 1–91 (open), which show their
  // letters when read, as in the full text.
  $('gridBox').classList.toggle('showCipher',brief());
  $('gridBox').classList.toggle('briefPaper',brief());
  if(stage===6)order.slice(0,briefLimit).forEach(c=>board.cell(c).classList.add('open'));
  if(!$('briefTally'))$('translated').insertAdjacentHTML('afterend','<div id="briefTally" class="briefTally" hidden></div>');
  lastTally='';
  $('progress').max=order.length;
  $('progress').setAttribute('aria-label',t('読み取った文字','Letters read'));
  $('step').innerHTML=icon('next')+t('1文字','Forward 1');
  $('reselect').textContent=t('間隔を選び直す','Choose another gap');
  $('reselect').onclick=()=>{
    if(past.at(-1)?.phase==='fold'&&past.at(-1).stage===stage)revisit(past,future);
    if(past.at(-1)?.phase==='find'&&past.at(-1).stage===stage)revisit(past,future);
    else {const g=p;openStage(stage);choose(g)}
    focusGraph();
  };
  $('skip').innerHTML=icon('skip')+t('最後へ','End');
  // Slow, beside Play (H1): the same setting as Settings & progress (saved.slow), a switch with aria-pressed.
  if(!$('slow')){
    const slow=document.createElement('button');
    slow.type='button';slow.id='slow';
    $('skip').after(slow);
    slow.onclick=()=>setPace(saved.slow?saved.basePace:'slow');
  }
  syncPreferences();
  // The line about waiting takes the place of the gap above the progress bar while it shows, so nothing moves.
  if(!$('playCue'))$('where').insertAdjacentHTML('afterend','<span id="playCue" class="playCue" hidden></span>');
  // A middle dot, not a slash: beside the letter counter (91 / 340), a slash would read as a fraction.
  $('where').textContent=t('間隔','GAP ')+p+'  ·  '+counts[p-1]+t('回',' REPEATS');
  const emphasis=new Set(Ink.evidence(stage).flatMap(({i,j})=>[i,j]));
  let i=0;
  lastProof='';
  if(!$('proofStrip'))$('translated').insertAdjacentHTML('beforebegin','<div id="proofStrip"></div>');
  // In the summary setting the running text is built up to letter 91 only (a word ends there), so nothing later is
  // on the page at all, even hidden.
  const words=[];
  for(const word of text.split(' ')){
    if(veiled(i))break;
    words.push('<span class="word">'+[...word].map(c=>{
      if(!/[a-z]/i.test(c))return '<span class="punct">'+safe(c)+'</span>';
      if(veiled(i))return '';
      const ch=key[sheet[order[i++]]];
      const hit=emphasis.has(i-1);
      return '<span class="character'+(hit?' target':'')+'">'+ch+'</span>';
    }).join('')+'</span>');
  }
  $('translated').innerHTML=words.join(' ');
  lines=[...$('translated').querySelectorAll('.character')];
  $('after').innerHTML='';$('conclusion').innerHTML='';$('translated').scrollTop=0;
}
// The finale shows the reading as it stands until each exception is fixed, so the running text and the paper never
// give the fix away: row 15 as written up to letter 249, the six row-10 symbols on the diagonal up to letter 301
// (an extra letter every nine), and the last two rows taken diagonally at letter 307. Once a fix is found, or the
// reading goes past its letter with Play (the way out), the solved reading takes over from there.
function rawFixes(){
  const live=stage===6&&phase==='read';
  const raw=n=>live&&!fixes[n].found&&step<=n;
  return {shift:raw(249),saved:raw(301),reversed:raw(307)};
}
// The cell read at step k as things stand: the last rows diagonally, row 15 as written, else the solved order.
function rawCellAt(k,raw){
  let c=raw.reversed?DeskClues.rawCell('reversed',k):null;
  if(c==null&&raw.shift)c=DeskClues.rawCell('shift',k);
  return c==null?paper().order[k]:c;
}
// The cells in the order shown on the paper, and how many of them a step has passed. With the six on the path,
// the second section has 153 cells for 147 steps, and an extra cell counts once the step before it is read.
// The same state returns the same arrays, so ink.js only redraws the path when the state changes.
let shownCache={key:'',path:null};
function shownPath(raw){
  const {order}=paper();
  if(stage!==6||!(raw.shift||raw.saved||raw.reversed))return {cells:order,count:s=>s};
  const key=[raw.shift,raw.saved,raw.reversed].join();
  if(shownCache.key===key)return shownCache.path;
  const cell=k=>rawCellAt(k,raw);
  let cells=order.map((_,k)=>cell(k)),count=s=>s;
  if(raw.saved){
    const walk=DeskClues.savedPath(),gates=walk.map(e=>e.k<0?e.after:e.k);
    cells=[...cells.slice(0,153),...walk.map(e=>e.k<0?e.cell:cell(e.k)),...cells.slice(306)];
    count=s=>s<=153?s:153+gates.filter(g=>g<s).length;
  }
  shownCache={key,path:{cells,count}};
  return shownCache.path;
}
// The running text follows the same state: the letters of those cells, and the six extra letters in their places
// (inside a word, or at the start of the next one when they follow its last letter). Letters 301-306 are those six,
// already read on the path, so they stay hidden. Without the extra letters the text is the solved reading.
function syncReader(raw){
  const {sheet,key}=paper(),box=$('translated');
  let extras=[...box.querySelectorAll('.extra')];
  // The extra letters come after letter 153, which the summary setting never builds.
  if(!raw.saved||brief()){extras.forEach(e=>e.remove());extras=[]}
  else if(!extras.length)for(const e of DeskClues.savedPath()){
    if(e.k>=0)continue;
    const x=document.createElement('span');
    x.className='character extra';x.dataset.after=e.after;x.textContent=e.letter;
    const node=lines[e.after];
    if(node.nextElementSibling)node.after(x);else node.parentElement.nextElementSibling.prepend(x);
    extras.push(x);
  }
  let last=null;
  for(let j=0;j<lines.length;j++){
    const node=lines[j];
    if(stage===6){
      const ch=key[sheet[rawCellAt(j,raw)]];
      if(node.textContent!==ch)node.textContent=ch;
    }
    const visible=j<step&&!(raw.saved&&j>=300&&j<=305);
    if(visible&&!node.classList.contains('shown'))node.classList.add('shown');
    if(!visible)node.classList.remove('shown');
    if(visible)last=node;
    if(node.nextElementSibling?.classList.contains('punct'))node.nextElementSibling.classList.toggle('shown',visible);
  }
  extras.forEach(x=>x.classList.toggle('shown',+x.dataset.after<step));
  return last;
}
// The summary setting's account of the reading, from letter 1 (where the sections are named) to the end: for each
// section, how many of its letters read so far are English. Sections hold 153, 153 and 34 cells (rows 1–9, 10–18,
// 19–20). The second counts the six row-10 symbols (LIFE IS) when they are read as such, at letters 301–306; a letter
// read wrong where an exception is still unfixed (rawFixes) does not count, as the full text shows it broken there.
// Past letter 91 a line says that no English is shown from here on. Numbers only: nothing to hide in the summary.
let lastTally='';
function syncTally(raw){
  const box=$('briefTally');
  if(!box)return;
  box.hidden=!brief()||step===0;
  if(box.hidden)return;
  const {sheet,key,order,cols}=paper(),read=[0,0,0],size=[0,0,0];
  order.forEach((cell,j)=>{
    const row=Math.floor(cell/cols),s=row<9?0:row<18?1:2;
    size[s]++;
    if(j<step&&!(raw.saved&&j>=300&&j<=305)&&key[sheet[rawCellAt(j,raw)]]===key[sheet[cell]])read[s]++;
  });
  // It says what takes the English text's place, and that a few places still show short lines, without telling that
  // something is to be fixed there (rA-R3: the full text lets the player find the breaks).
  const html=(phase!=='done'&&step>briefLimit?'<p class="briefSwitch">'+t('要旨だけ読む設定なので、ここから先は英文の代わりに、英語として読めた文字の数を区画ごとに出します。途中で、短い英文だけを出す所もあります。',
    'From here on, because the summary setting is on, the number of letters read as English in each section is shown instead of the English text. At a few places along the way, a short line of English is shown.')+'</p>':'')+
    '<div class="tally" role="group" aria-labelledby="tallyHead"><span class="tallyHead" id="tallyHead">'+t('英語として読めた文字（区画ごと）','Letters read as English, by section')+'</span>'+
    tallyItems(read,size)+'</div>';
  if(lastTally!==html){box.innerHTML=html;lastTally=html}
}
// The three sections' counts, here and on the Solution tab of the archive's Z340 key (keyResult).
function tallyItems(read,size){
  const names=[t('1〜9行目','Rows 1–9'),t('10〜18行目','Rows 10–18'),t('19・20行目','Rows 19–20')];
  return names.map((name,s)=>'<span class="tallyItem"><span>'+name+'</span><b>'+read[s]+t('／','/')+size[s]+'</b><i aria-hidden="true" style="--fill:'+(read[s]/size[s]).toFixed(3)+'"></i></span>').join('');
}
// Keep a split such as （14＝13＋1） on one line, brackets included. Notes are set as plain text, so the
// match is wrapped afterwards: keepSums(element). In HTML, write <span class="unbroken">19＝17＋2</span>.
function keepSums(el){
  for(const node of [...el.childNodes]){
    if(node.nodeType!==Node.TEXT_NODE)continue;
    const m=/[（(]\d+ ?[＝=] ?\d+ ?[＋+] ?\d+[）)]/.exec(node.data);
    if(!m)continue;
    const sum=node.splitText(m.index);
    sum.splitText(m[0].length);
    const span=document.createElement('span');
    span.className='unbroken';
    sum.replaceWith(span);span.append(sum);
  }
}
// Keep a number and its unit on one line (15行目, 4列目, 1通目, 26回 …): Firefox and WebKit can break between them in
// Japanese (the owner's decision of 2026-12-20 keeps the browsers' own breaks inside words, but not here). Text set
// as plain text is wrapped afterwards, as keepSums does. English is left alone.
// The units are those of story.js (つ and 人 too: 2つの記号, 3人のチーム), so the two pages break alike (H29). A date
// (2020年12月5日, 7月31日) and a range or pair of numbers before a unit (10〜18行目, 82・83文字目) stay whole too; longer
// units come first (組目 before 組, 日前 before 日). V2-02: 番, 月, 語, 組目, 日前 and the others that were missing.
// also: a word to keep whole as well (同音換字 in the notes of the telegram).
const unitRun=/\d+年\d+月(?:\d+日)?|\d+月\d+日|(?:\d+[〜～・])?\d+(?:文字目|行目|列目|番目|通目|字目|組目|本目|つ目|か所|か月|種類|週間|万通り|文字|行|列|回|組|個|マス|日後|日間|日前|日|年|月|通|つ|人|番|字|語|本|枚|紙|社|歳)/g;
function keepUnits(el,also=null){
  if(!el||saved.lang!=='ja')return;
  const run=also?new RegExp(unitRun.source+'|'+also.source,'g'):unitRun;
  const walk=document.createTreeWalker(el,NodeFilter.SHOW_TEXT),found=[];
  while(walk.nextNode()){
    const node=walk.currentNode;
    if(!node.parentElement.closest('.unbroken,[lang="en"]')&&node.data.match(run))found.push(node);
  }
  for(const node of found)for(const m of [...node.data.matchAll(run)].reverse()){
    const run=node.splitText(m.index);
    run.splitText(m[0].length);
    const span=document.createElement('span');
    span.className='unbroken';
    run.replaceWith(span);span.append(run);
  }
}
// Split the gap into one row plus a few columns, as the finale does with 19 = 17 + 2.
function splitGap(){
  const {cols,target}=paper(),extra=target-cols;
  return t('1行は'+cols+'マスなので、'+target+'マス先は1行下の'+extra+'つ右です（'+target+'＝'+cols+'＋'+extra+'）。',
    'Each row has '+cols+' cells, so '+target+' cells ahead is one row down and '+(['zero','one','two','three'][extra]||extra)+' to the right ('+target+' = '+cols+' + '+extra+'). ');
}
// The first replay a player meets: Practice 1, the telegram before Practice 1, and the finale before both. It waits for
// Play at letter 0 (H1), and there points to the Slow switch beside Play while the pace is not slow already.
const firstReplay=()=>stage===4||(stage===5&&!hasDone(4))||(stage===6&&!hasDone(4)&&!hasDone(5));
// One reading pace for the switch beside Play and Settings & progress. The next wait of a running
// replay takes the new pace. At letter 0 the note drops its pointer to Slow once Slow is on.
function setPace(value){
  saved.slow=value==='slow';
  if(!saved.slow)saved.basePace=value==='fast'?'fast':'normal';
  save();syncPreferences();play('tick',.6);
  if(phase==='read'&&step===0)showStep(true);
}
function beat(){
  // Letter 0: back from the wrap page, first that the reading starts again from letter 1 (H5, K5: the eleven letters
  // read there are gone from the running text), then the gap compared before, if any, and the gap read.
  if(step===0)return [t('赤い線の組を追ってみよう','Follow the red pairs'),
    (retrace?t('さっき読んだ I HOPE YOU ARE を、1文字目からたどり直します。','The replay starts again from letter 1, retracing the I HOPE YOU ARE you just read. '):'')+
    (prior?t('間隔'+prior+'では合計'+counts[prior-1]+'回。','Gap '+prior+' gave '+counts[prior-1]+' repeats. '):'')+(stage===4
    ?t('間隔14では合計26回。赤い線で結んだ TH の2組を追います。','Gap 14 gives 26 repeats. Follow the two TH pairs joined by red lines.')
    :t('間隔'+p+'では合計'+counts[p-1]+'回。赤い線はその一例です。','Gap '+p+' gives '+counts[p-1]+' repeats in all. Red lines mark an example.'))+
    (stage===6?t('英文は空白で単語を区切り、元のつづりを残しています。1文字目でいったん止まります。もう一度「再生」を押すと続きます。',' Spaces separate words. The original spelling is preserved. The replay pauses on the first letter. Press Play again to continue.'):'')+
    (firstReplay()&&!saved.slow?t('速いと感じたら、「ゆっくり」を押してから始めよう。',' If it feels too fast, press Slow before you start.'):'')];
  if(stage===4){
    // Practice 1 answers the TH guess of lesson 3 at letter 81 (thAnswer, under this note), whether or not it was made.
    if(step>=81)return [t('TH がもう一度','TH returns'),t(paper().target+'マス離れた組が、ここでも THE の TH になりました。','Another pair '+paper().target+' cells apart became the TH of THE here too.')];
    if(step<=7)return [t('下に1行、右に1列','One down, one across'),splitGap()+t('Tの次は、右下のHです。','After T comes the H below and to the right.')];
    // Only the reading rule here, with its reason: the sender copied the letter that way. How the bars
    // treat the pairs at the edges is in Counting (edgeCount: 26 inside, 31 with the edges joined, 14 the tallest).
    return [t('下まで来たら上に戻る','Wrap from bottom to top'),t('差出人は、紙の端まで来ると、反対側の端から続きを書き写していました。読むときも、下の端の次は上の端へ、右の端の次は左の端へ進みます。',
      'Whenever the sender reached an edge of the paper, they went on copying from the opposite edge. So when you read, the bottom edge leads back to the top, and the right edge leads back to the left.')];
  }
  if(stage===5){
    if(step<10)return [t('下へ1行、右へ2列','One down, two across'),splitGap()+t('対応表はそのままで、読む順だけを変えます。','Keep the key and change only the reading order.')];
    if(step>=14&&step<18)return [t('下端から上端へ','Back to the top'),t('13行10列のNから、1行12列のTへ。これで SENT が読めます。','From N in row 13, column 10 to T in row 1, column 12. That completes SENT.')];
    // The three red pairs are named (K26): the one of ONCE and the two dotted ones.
    if(step>=38&&step<54)return [t('同じ CE でも、記号は違う','Same CE, different symbols'),t('DISTANCES の CE は、Eの記号が ONCE のEとは違うので、赤い線の3組（ONCE の組と、点線の2組）に入りません。同音換字の暗号では、正しい間隔でもこうして数えられない組が出るので、棒が低めになります。','In DISTANCES, the E in CE has a different symbol from the E in ONCE, so this pair is not one of the three red pairs (the ONCE pair and the two dotted pairs). With homophonic substitution, some pairs are missed like this even at the right gap, so the bars come out lower.')];
    // Letter 18 waits for the dotted pairs to be found on the paper (waitSteps, pairHunts). Which words they fall in
    // cannot be worked out yet, so the note says only that they will read CE again. Letter 132, the first of them, waits
    // too and answers it; 169 is the second. The heading asks to look only at 18, where the reading waits (H20).
    if(step>=18&&step<132)return [step===18?t('赤い点線の2組を探そう','Find the two dotted red pairs'):t('点線の2組も、あとで CE に','The dotted pairs read CE later'),t('紙面の赤い点線の2組も、ONCE の CE と同じ記号の組なので、このあと別の単語の中で CE になります。','The two dotted red pairs on the paper use the same symbols as the CE in ONCE, so later in the letter they also read CE, inside other words.')];
    if(step<132)return [t('PEOPLE ON… の続きは CE','Add CE after PEOPLE ON…'),t('PEOPLE ONCE（かつて人々は）と読めます。左上から数えて122番と139番の記号が、CE になりました。','PEOPLE ON becomes PEOPLE ONCE. The symbols in cells 122 and 139, counting from the top left, give CE.')];
    return [t('今度は SPACE の中に','This time in SPACE'),step<169?t('赤い点線の組の1つは、SPACE の CE でした。17マス離れた記号の組が、ここでも隣どうしの2文字になりました。','One of the dotted red pairs is the CE in SPACE. A symbol pair 17 cells apart has become two neighboring letters here too.'):
      t('もう1つの点線の組も、2つ目の SPACE の CE でした。3組で、くり返しは2回です。','The other dotted pair is the CE in the second SPACE. Three pairs give two repeats.')];
  }
  // The fold page compared the two ways to go on. The reading now names the blocks it found, with their
  // border where going down broke the English. Letters 1–9 also offer other heights to try (heightPanel).
  if(step<=9)return [t('かたまりの中で上に戻る','Wrapping inside a block'),t('下へ進むと、9行目の次で英語が崩れました。記号は、上下に並んだいくつかのかたまりに分けて書かれていて、英語が崩れた所がその境目だと考えます。かたまりの中で上に戻ると、英語として読めます。このかたまりを区画と呼び、紙面に点線で示します。',
    'Going down, the English broke after row 9. So suppose the symbols were written in blocks, one above another, and the place where the English broke is a border between them. If you go back to the top inside each block, the symbols read as English. We call each block a section and mark the sections with dotted lines on the paper.')];
  if(step<=16)return [t('区画の上に戻る','Back to the top of the section'),t('9行17列の次は、同じ区画の1行2列です。解読チームも、斜めに読むと現れる英語を手がかりに、区画ごとの読み方を突き止めました。',
    'After row 9, column 17 comes row 1, column 2 of the same section. The solvers, too, worked out how to read each section from English that appeared along the diagonals.')];
  // Letter 17 waits for the dotted pair to be found on the paper (waitSteps). The word it falls in cannot be worked
  // out yet, so the note only says it will read IN again (G10). Letter 84, where it does, waits too and answers it.
  if(step<=83)return [t('97番と116番が隣り合う','Cells 97 and 116 meet'),t('左上から数えて97番と116番の記号が、HAVING の中で隣どうしの IN になりました。紙面の赤い点線の組も同じ2つの記号なので、このあと別の単語の中で IN になります。',
    'The symbols in cells 97 and 116, counting from the top left, now sit side by side as the IN in HAVING. The dotted red pair on the paper uses the same two symbols, so later in the letter it also reads IN, inside another word.')];
  if(step<=153)return [t('今度は POINT の中に','This time in POINT'),t('赤い点線の組は、POINT の IN でした。左上から数えて10番と29番の記号が、82、83文字目で隣どうしになりました。',
    'The dotted red pair is the IN in POINT. The symbols in cells 10 and 29, counting from the top left, sit side by side as letters 82 and 83.')];
  // Only "the same way" here. Until 249 is fixed, row 15 is read as written (rawFixes), so the English breaks there.
  if(step<=248)return [t('次の区画へ','On to the next section'),t('1〜9行目の区画を読み終えました。10行目からの区画も、同じ読み方で続けます。',
    'That completes the section of rows 1–9. The section from row 10 is read the same way.')];
  // Each exception waits where it is read for the player's own fix (fixPanel), and is named once found.
  if(fixSteps.includes(step))return fixBeat(step);
  // Past 249 the running text shows the fixed row 15, also for a player who went on without the fix, so the note says
  // how it was fixed (G8). The summary setting shows no running text: no word about letters that changed there.
  if(step<=300)return [t('15行目は直して読む','Row 15, read with the fix'),t('ここからは、15行目の右端の記号を4列目に戻した並びで読みます。','From here on, row 15 is read with its last symbol put back in column 4.')+
    (brief()?'':t('すでに読んだ15行目の文字も、直した読みに変わりました。',' The row-15 letters already read have changed to the fixed reading too.'))];
  if(step<=305)return [t('並べ替えなしの6字','Six symbols, not rearranged'),t('10行目の右端の6字は、並べ替えずに書かれていました。斜めの道からはずして、ここでまとめて読みます。',
    'The six symbols at the end of row 10 were not rearranged. They stay off the diagonal path and are read together here.')];
  // Only this desk's place for LIFE IS here (H21): two places at once read as two answers (round 2's N22, still partly
  // open in round 4). The other place, the solvers' paper's, is told at dawn, in the note under the letter and in the
  // window of the button there. The summary setting shows no English past letter 91 but at the three exceptions (G3:
  // 249, 301, 307), so there the note says where the six symbols are read, without the words (sixPlace; the owner,
  // 12/21: "はい、決定どおり戻して").
  if(step===306)return brief()?[sixPlace(),t('10行目の右端の6字は、この机の読み順では、ここで読みます。','The six symbols at the end of row 10 are read here, in this desk’s reading order.')]:
    [t('LIFE IS を読む位置','Where LIFE IS is read'),t('10行目の右端の6字は、対応表で読むと LIFE IS です。この机の読み順では、ここで読みます。','The key reads the six symbols at the end of row 10 as LIFE IS. In this desk’s reading order, they are read here.')];
  return [t('最後の2行は横から','The last two rows'),t('最後の区画の2行は並べ替えずに、左から横に書かれていました。ただし、逆向きに書かれた語が6つあり、その6語は右から読みます。',
    'The last section, two rows long, was written straight across from the left, without rearranging. But six words were written backward, so each of them is read from the right.')];
}
// The reading pauses on its own at the three exceptions. Each asks for the player's own fix: where the
// row-15 symbol goes back (a slider), whether the six row-10 symbols join the diagonal (a switch), and how
// the last two rows are read (two switches). The state lasts for this visit, however the letter is reached.
const fixSteps=[249,301,307],fixKinds={249:'shift',301:'saved',307:'reversed'};
const freshFixes=()=>({249:{col:17,found:false,hint:0},301:{on:true,found:false,hint:0},307:{way:'diag',back:false,found:false,hint:0}});
let fixes=freshFixes(),heights={open:false,h:9};
// Where continuous play waits for Play: a long note to read, a question to look into on the paper, or a fix
// to make. Each entry maps a letter to the line shown under its note. Every entry is also a stop of advance().
// Single steps and jumps pass through. To wait somewhere new, add the letter here.
const readOn=()=>t('読み終えたら、「再生」で続きを読もう。','When you are ready, press Play to read on.');
const waitSteps={
  4:{8:readOn,81:readOn},
  // Practice 4 also waits at letter 132, where the first dotted pair turns out to be CE (the answer to 18). At 18 a press
  // on a dotted pair's symbol counts it (pairHunts, H20).
  5:{18:()=>t('紙面で、点線の組の記号を押してみよう。見つけたら、「再生」で続きを読もう。','Select a symbol of a dotted pair on the paper. When you have found them, press Play to read on.'),38:readOn,132:readOn},
  // The finale also waits where the sections are named, at letter 10 where the path wraps inside its section (with
  // its figure), at letter 17 for the dotted pair to be found on the paper, at letter 84 where that pair turns out to be
  // the IN of POINT (the answer to 17), at letter 154, where the second section begins, and at letter 306, where the
  // six symbols of row 10 are read (LIFE IS). 10 and 306 wait at every width (H2: they used to run on after a few
  // seconds on a wide screen only, which looked like a stall). The first misspelling (26) still rests for a while.
  6:{1:readOn,10:readOn,17:()=>t('紙面で、点線の組の記号を押してみよう。見つけたら、「再生」で続きを読もう。','Select a symbol of the dotted pair on the paper. When you have found it, press Play to read on.'),84:readOn,154:readOn,306:readOn,
    ...Object.fromEntries(fixSteps.map(n=>[n,()=>fixes[n].found?readOn():t('英語になる読み方が見つかったら、「再生」で続きを読もう。','When you find a reading that makes English, press Play to read on.')]))}
};
// The two questions that send the player to the dotted pairs on the paper. A narrow screen shows the notes under
// the paper, so these waits offer a button that brings the paper up and goes back (seePaper).
const paperWaits={5:18,6:17};
// Where a press on the paper counts the dotted pairs found (H20): while the reading waits at that letter, a press on
// either symbol of a dotted pair (the evidence pairs not read yet, drawn dotted by Ink's trace) marks the pair and the
// line under the note counts them ("見つけた数 1 / 2"). Finding them is not required: Play reads on. The count lasts
// for one reading (startReading clears it). In the finale, one pair is still dotted at letter 17 (POINT's IN).
const pairHunts={5:18,6:17};
let hunted=[];
const hunting=()=>phase==='read'&&paused&&pairHunts[stage]===step;
// The dotted pairs at this step, in the order the trace draws them, with their place in Ink.evidence (k).
const huntPairs=(at=step)=>Ink.evidence(stage).map((x,k)=>({...x,k})).filter(x=>at<=x.j);
// One pair in the finale: the English count is singular there (V3-8).
const huntLine=()=>t('点線の組　見つけた数 '+hunted.length+' / '+huntPairs().length,(huntPairs().length===1?'Dotted pair':'Dotted pairs')+' · Found '+hunted.length+' / '+huntPairs().length);
// On screen the count keeps its two numbers on one line.
const huntHTML=()=>safe(huntLine()).replace(/\d+ \/ \d+$/,m=>'<span class="unbroken">'+m+'</span>');
function markHunt(){
  if(pairHunts[stage]!==step)return;
  const pairs=huntPairs(),lines=$('gridBox').querySelectorAll('.traces path.future');
  pairs.forEach((x,n)=>{
    const found=hunted.includes(x.k);
    lines[n]?.classList.toggle('found',found);
    for(const i of [x.a,x.b])board.cell(i).classList.toggle('hunted',found);
  });
}
function huntPair(i){
  if(!hunting())return false;
  const hit=huntPairs().find(x=>x.a===i||x.b===i);
  if(!hit)return false;
  const fresh=!hunted.includes(hit.k);
  if(fresh)hunted.push(hit.k);
  markHunt();
  const tally=$('proof').querySelector('.huntTally');
  if(tally)tally.innerHTML=huntHTML();
  play(fresh?'mark':'tick',.7);
  announce(fresh?huntLine():t('この組は、もう見つけました。','You already found this pair.')+' '+huntLine());
  return true;
}
// Practice 1 answers the TH guess of lesson 3 at letter 81 (H12, K22): under the note, with the tag the guess wore
// when there was one, and why TH lined up there (the old neighbors sat 14 cells apart on this paper).
function thAnswer(){
  const {target}=paper(),found=Ink.count(practice,target).groups.find(g=>practice[g[0]]+practice[g[0]+target]==='TH')?.length||0;
  const lead=thGuess==='more'?t('予想どおり、','Just as you guessed, '):thGuess==='same'?t('予想とは違って、','Unlike your guess, '):'';
  return '<span class="guessAnswer">'+(thGuess?guessCall(true):'')+
    t(lead+'並べ替えた紙では'+th.length+'組だった TH が、間隔'+target+'では'+found+'組そろっていました。もとの英文で隣どうしだった<span class="unbroken">2文字</span>の多くが、この紙では'+target+'マス離れて並んでいたからです。',
      lead+'TH lined up '+found+' times at gap '+target+', up from '+th.length+' on the rearranged paper. That is because most letters that were neighbors in the original English sat '+target+' cells apart on this paper.')+'</span>';
}
// The heading and note of an exception: the task until the player's fix reads as English, then the reason.
// The task names what to move, never the column or the way that works (the hints do).
function fixBeat(n){
  const done=fixes[n].found;
  return {
    249:done?[t('15行目の書き間違い','A slip in row 15'),t('書き手は15行目で記号を1つ書き飛ばし、それを行の右端に書き足していました。右端の記号を4列目に戻し、もとの4〜16列目を1つずつ右へずらして読みます。',
        'In row 15, the writer skipped a symbol and added it at the right end of the row. Put it back in column 4 and shift the symbols in columns 4–16 one column to the right.')]:
      [t('15行目で英語が崩れる','The English breaks in row 15'),t('ほぼ英語なのに数文字だけ崩れるのは、書き写すときの間違いを疑う手がかりです。15行目の右端の記号を、つまみでほかの列に戻してみよう。',
        'When a reading is almost English but a few letters are off, suspect a slip in copying. Use the slider to put the symbol at the right end of row 15 back in another column.')],
    301:done?[t('並べ替えなしの6字','Six symbols, not rearranged'),t('10行目の右端の6字は、並べ替えずに書かれていました。斜めの道からはずし、10〜18行目の区画を読み終えたここで、まとめて読みます。',
        'The six symbols at the end of row 10 were not rearranged. They stay off the diagonal path and are read together here, after the section of rows 10–18.')]:
      // Why every nine letters (H21, K24): the path goes down a row with each letter, and the section has nine rows.
      [t('10行目の右端の6字','Six symbols at the end of row 10'),t('斜めの道は1字ごとに1行ずつ下がり、18行目の次は10行目に戻ります。そのため、9文字ごとに10行目を通ります。枠で囲んだ右端の6字を、道に入れたときと、はずしたときで読み比べよう。',
        'The diagonal path moves down one row with each letter, and after row 18 it comes back to row 10. So it passes row 10 every nine letters. Read it two ways and compare: with the six framed symbols at the end of row 10 on the path, and with them off it.')],
    307:done?[t('最後の2行は横から','The last two rows'),t('最後の区画の2行は並べ替えずに、左から横に書かれていました。ただし、逆向きに書かれた語が6つあり、その6語は右から読みます。',
        'The last section, two rows long, was written straight across from the left, without rearranging. But six words were written backward, so each of them is read from the right.')]:
      [t('最後の2行をどう読む？','How do the last two rows read?'),t('最後の区画は、19行目と20行目の2行だけです。読む向きを切り替えて、英語になる読み方を探そう。',
        'The last section is just two rows, rows 19 and 20. Switch the reading direction and find the way that makes English.')]
  }[n];
}
// The dates stay whole on one line, as in the archive (V2-02: 2020年12｜月5日).
const fixSource=kind=>'<small class="fixSource">'+{
  shift:t('この書き間違いは、<span class="unbroken">2020年12月5日</span>に<span class="unbroken">ヤール・ファン・エイク</span>が突き止めました。','Jarl Van Eycke tracked down this slip on December 5, 2020.'),
  saved:t('この6字が並べ替えずに書かれていたことも、<span class="unbroken">2020年12月5日</span>に<span class="unbroken">ヤール・ファン・エイク</span>が突き止めました。','On December 5, 2020, Jarl Van Eycke also worked out that these six symbols were not rearranged.'),
  // Why the words are backward is one of the questions the solvers left open.
  reversed:t('逆向きの語は、<span class="unbroken">2020年12月4日</span>に<span class="unbroken">解読チーム</span>が見つけました。なぜ逆向きに書いたのかは、今もわかっていません。','The solvers found the backward words on December 4, 2020. Why they were written backward is still unknown.')
}[kind]+'</small>';
// The panel of an exception: the reading as it stands, the control, a status line and two hints.
// Found, the reason, before and after, and who found it take the task's place. The controls stay.
function fixPanel(){
  const n=step,f=fixes[n],kind=fixKinds[n],box=$('proof');
  const guide=saved.showGuide?'<img src="art/guide.svg" alt="">':'';
  const controls={
    // The status line names the column, so the slider needs no number of its own.
    shift:'<div class="dial fixDial"><button type="button" id="fixLess" aria-label="'+t('1列左へ','One column left')+'">←</button>'+
      '<input type="range" id="fixCol" class="fixRange" min="1" max="17" step="1" aria-label="'+t('15行目の右端の記号を戻す列','Column for the end symbol of row 15')+'">'+
      '<button type="button" id="fixMore" aria-label="'+t('1列右へ','One column right')+'">→</button></div>',
    saved:'<div class="turnOptions" role="group" aria-label="'+t('10行目の右端の6字','The six symbols at the end of row 10')+'">'+
      '<button type="button" data-saved="on">'+t('斜めの道に入れる','On the path')+'</button><button type="button" data-saved="off">'+t('道からはずす','Off the path')+'</button></div>',
    // Flipping the backward words is offered only while the rows are read across (G7): the backward words show
    // there first, and the diagonal reading has none to flip.
    reversed:'<div class="turnOptions" role="group" aria-label="'+t('最後の2行を読む向き','Direction for the last two rows')+'">'+
      '<button type="button" data-way="diag">'+t('斜めに読む','Diagonally')+'</button><button type="button" data-way="across">'+t('横に読む','Straight across')+'</button></div>'+
      // The button names what to do with the marked words, not the way to read them (H27, V2-5: "from the right" was the
      // answer). The status line asks about the other words; finding them backward is the player's step, and hint 2
      // says the way.
      '<div class="turnOptions fixFlip"><button type="button" id="fixBack" hidden>'+t('印の付いた語を読み直す','Read the marked words again')+'</button></div>'
  }[kind];
  // Row 15: while only TREY is broken, the status points to the ringed cell on the paper, which a narrow screen shows
  // far above the status (rA-R1). The way up and back, as at the dotted pairs (seePaper; table.css: narrow screens only).
  const ring=kind==='shift'?'<button type="button" class="textLink seePaper" id="fixSee" hidden>'+t('紙面を見る ↑','See the paper ↑')+'</button>':'';
  box.insertAdjacentHTML('beforeend',(f.found?DeskClues.fix(kind,t):'')+
    '<div class="fixTask" id="fixTask"><p class="fixLive" id="fixLive"></p>'+controls+'<p class="fixStatus" id="fixStatus" role="status"></p>'+ring+
    '<div class="fixHelp"><button type="button" id="fixHint" class="fixHintButton" aria-expanded="false" aria-controls="fixHintText">'+guide+'<span></span></button>'+
    '<p id="fixHintText" class="fixHintText" hidden></p></div></div>'+(f.found?fixSource(kind):''));
  const change=update=>{update();play('tick',.6);syncFix()};
  if(kind==='shift'){
    // Preview while dragging. Some touch versions of WebKit end a tap without firing change.
    const slider=$('fixCol');
    let pending=false;
    function commit(){
      if(!slider.isConnected||(!pending&&f.col===+slider.value))return;
      pending=false;f.col=+slider.value;syncFix();
    }
    slider.oninput=()=>{pending=true;f.col=+slider.value;play('tick',.6);syncFix(true)};
    slider.onchange=commit;
    slider.addEventListener('touchend',e=>{if(pending&&!e.touches.length)commit()},{passive:true});
    $('fixLess').onclick=()=>change(()=>{f.col=Math.max(1,f.col-1)});
    $('fixMore').onclick=()=>change(()=>{f.col=Math.min(17,f.col+1)});
  }
  box.querySelectorAll('[data-saved]').forEach(b=>b.onclick=()=>change(()=>{f.on=b.dataset.saved==='on'}));
  box.querySelectorAll('[data-way]').forEach(b=>b.onclick=()=>change(()=>{f.way=b.dataset.way}));
  if($('fixBack'))$('fixBack').onclick=()=>change(()=>{f.back=!f.back});
  // The ringed cell (the R of TREY, read as written) and the frame the slider moves.
  if($('fixSee'))$('fixSee').onclick=()=>seePaper($('fixSee'),'.cell.active,.traces .shift');
  $('fixHint').onclick=()=>{
    f.hint=(f.hint+1)%3;
    // The record names these hints too (hintLog).
    if(f.hint>(saved.fixHints[n]||0)){saved.fixHints[n]=f.hint;save()}
    syncFix();
    // Read with a stop after the number, as the chapter hints are ("Hint 1 / 2: …").
    if(f.hint){play('hint');announce(t('ヒント ','Hint ')+f.hint+' / 2'+t('　',': ')+DeskClues.fixHints(kind,t)[f.hint-1])}
  };
  syncFix();
}
// Bring the panel up to date without rebuilding it, so a dragged slider keeps its place. The move that
// reads as English rebuilds the note once, with the reason and the fix, and keeps the focus on the control.
// While the slider is being dragged (dragging), nothing is rebuilt.
function syncFix(dragging=false){
  const n=step,f=fixes[n],kind=fixKinds[n],task=$('fixTask');
  if(!kind||!task)return;
  const trial=DeskClues.trial(kind,f,t);
  if(trial.ok&&!f.found&&!dragging){
    f.found=true;
    const active=task.contains(document.activeElement)?document.activeElement:null;
    const again=active&&(active.id?'#'+active.id:active.dataset.saved?'[data-saved="'+active.dataset.saved+'"]':active.dataset.way?'[data-way="'+active.dataset.way+'"]':'');
    showStep(true);
    if(again)$('proof').querySelector(again)?.focus({preventScroll:true});
    // Plain ink, no reward: the letter is the writer's.
    play('mark',.7);
    // The note itself, from beat(): the page splits its text where a number meets its unit (keepUnits).
    announce(said($('beat').textContent,$('fixStatus').textContent+' '+beat()[1]));
    notesInView(true);
    return;
  }
  const live=$('fixLive');
  live.hidden=f.found||!trial.live;
  if(!live.hidden&&live.dataset.html!==trial.live){live.innerHTML=live.dataset.html=trial.live;keepUnits(live)}
  if($('fixStatus').textContent!==trial.status){$('fixStatus').textContent=trial.status;keepUnits($('fixStatus'))}
  if(kind==='shift'){
    const c=f.col,end=c===17;
    // Shown while the status points to the ringed cell (DeskClues.trial: ring). Hidden, it turns back into the way up.
    const see=$('fixSee');
    if(see){
      see.hidden=f.found||!trial.ring;
      if(see.hidden&&see.dataset.away==='true'){see.dataset.away='false';see.textContent=t('紙面を見る ↑','See the paper ↑')}
    }
    $('fixCol').value=c;
    $('fixCol').setAttribute('aria-valuetext',end?t('17列目（書かれた位置）','Column 17, where it was written'):t(c+'列目','Column '+c));
    // An arrow that has just reached the end hands the focus to the slider (a disabled button drops it).
    const had=document.activeElement;
    $('fixLess').disabled=c===1;$('fixMore').disabled=end;
    if([$('fixLess'),$('fixMore')].some(b=>b.disabled&&b===had))$('fixCol').focus({preventScroll:true});
  }
  task.querySelectorAll('[data-saved]').forEach(b=>b.setAttribute('aria-pressed',String((b.dataset.saved==='on')===f.on)));
  task.querySelectorAll('[data-way]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.way===f.way)));
  if($('fixBack')){
    $('fixBack').setAttribute('aria-pressed',String(!!f.back));
    $('fixBack').hidden=f.way!=='across';
  }
  // Once the fix is found, the hints have done their work.
  const hints=DeskClues.fixHints(kind,t),help=$('fixHintText');
  task.querySelector('.fixHelp').hidden=f.found;
  $('fixHint').setAttribute('aria-expanded',String(f.hint>0));
  $('fixHint').querySelector('span').textContent=f.hint===0?t('ヒント','Hint'):f.hint===1?t('次のヒント','Next hint'):t('ヒントを閉じる','Close hint');
  help.hidden=!f.hint;
  help.innerHTML=f.hint?'<b>'+t('ヒント ','Hint ')+f.hint+' / 2</b> '+hints[f.hint-1]:'';
  fixMarks();
}
// Optional, while the sections are named (letters 1–9): read the first block with another height.
// Only 9 rows keep the English going to the end of the block. Opening it pauses the reading.
function heightPanel(){
  $('proof').insertAdjacentHTML('beforeend','<div class="heightTry"><button type="button" class="textLink" id="heightOpen" aria-expanded="false" aria-controls="heightBox">'+
    t('区画の高さを変えて試す','Try other section heights')+'</button>'+
    '<div id="heightBox" class="fixTask" hidden><p class="fixLive" id="heightLive"></p>'+
    '<div class="dial fixDial"><button type="button" id="heightLess" aria-label="'+t('1行少なく','One row fewer')+'">←</button>'+
    '<input type="range" id="heightRange" class="fixRange" min="6" max="12" step="1" aria-label="'+t('区画の高さ','Section height')+'">'+
    '<button type="button" id="heightMore" aria-label="'+t('1行多く','One row more')+'">→</button></div>'+
    '<p class="fixStatus" id="heightStatus" role="status"></p></div></div>');
  $('heightOpen').onclick=()=>{
    heights.open=!heights.open;
    if(heights.open&&!paused)pause();
    syncHeight();play('paper',.4);
  };
  const set=h=>{heights.h=Math.min(12,Math.max(6,h));syncHeight();play('tick',.6)};
  $('heightRange').oninput=()=>set(+$('heightRange').value);
  $('heightLess').onclick=()=>set(heights.h-1);
  $('heightMore').onclick=()=>set(heights.h+1);
  syncHeight();
}
function syncHeight(){
  const box=$('heightBox');
  if(!box)return;
  const h=heights.h,{live,status}=DeskClues.heights(h,t);
  box.hidden=!heights.open;
  $('heightOpen').setAttribute('aria-expanded',String(heights.open));
  $('heightRange').value=h;
  $('heightRange').setAttribute('aria-valuetext',t(h+'行',h+' rows'));
  const had=document.activeElement;
  $('heightLess').disabled=h===6;$('heightMore').disabled=h===12;
  if([$('heightLess'),$('heightMore')].some(b=>b.disabled&&b===had))$('heightRange').focus({preventScroll:true});
  if($('heightLive').dataset.html!==live){$('heightLive').innerHTML=$('heightLive').dataset.html=live;keepUnits($('heightLive'))}
  if($('heightStatus').textContent!==status){$('heightStatus').textContent=status;keepUnits($('heightStatus'))}
  fixMarks();
}
// What is being tried, drawn on the paper: where the row-15 symbol goes back (ink.js draws the fix itself at
// letter 249; this replaces it, so the frame follows the slider and the answer is not drawn in advance), the
// six row-10 symbols, the way through the last two rows, or a trial border for the section height.
function fixMarks(){
  const traces=$('gridBox').querySelector('.traces');
  if(!traces||stage!==6)return;
  traces.querySelectorAll('.shift,.fixMark').forEach(e=>e.remove());
  if(phase!=='read')return;
  const {cols}=paper(),at=i=>board.cell(i).getAttribute('transform').match(/-?[\d.]+/g).map(Number);
  const frame=(a,b)=>{const [x1,y1]=at(a),[x2,y2]=at(b);return '<rect x="'+(x1-12)+'" y="'+(y1-12)+'" width="'+(x2-x1+24)+'" height="'+(y2-y1+24)+'" rx="3"/>'};
  let mark='';
  if(step===249){
    const c=fixes[249].col,cell=14*cols+c-1,[x,y]=at(cell),[rx]=at(15*cols-1);
    mark='<g class="shift">'+frame(cell,cell)+(c<cols?'<path d="M'+rx+' '+(y-12)+'Q'+(rx+x)/2+' '+(y-14-Math.min(26,(rx-x)/6))+' '+x+' '+(y-13)+
      'M'+(x-5)+' '+(y-20)+'L'+x+' '+(y-13)+' '+(x+6)+' '+(y-19)+'"/>':'')+'</g>';
  }else if(step===301)mark='<g class="fixMark">'+frame(9*cols+11,10*cols-1)+'</g>';
  else if(step===307){
    const base=18*cols,diag=fixes[307].way==='diag';
    const route=diag?'M'+Array.from({length:8},(_,s)=>at(base+(s%2)*cols+(2*s)%cols).join(' ')).join('L'):
      [base,base+cols].map(a=>{const [x1,y]=at(a),[x2]=at(a+cols-1);return 'M'+x1+' '+y+'H'+x2+'M'+(x2-6)+' '+(y-5)+'L'+x2+' '+y+' '+(x2-6)+' '+(y+5)}).join('');
    mark='<g class="fixMark">'+frame(base,base+2*cols-1)+'<path d="'+route+'"/></g>';
  }else if(step>=1&&step<=9&&heights.open){
    const [x1,y]=at((heights.h-1)*cols),[x2]=at(cols-1);
    mark='<g class="fixMark"><path class="fixCut" d="M'+(x1-13)+' '+(y+13)+'H'+(x2+13)+'"/></g>';
  }
  if(mark)traces.insertAdjacentHTML('beforeend',mark);
}
// What a stop says aloud: the heading's note and the reading lines, without buttons, sliders and drawings.
function proofText(){return spoken($('proof'))}
function fixNotes(){
  if(stage!==6||phase==='done')return;
  if(fixSteps.includes(step)){fixPanel();return}
  // Past an exception, the reading shows its fix: the six of row 10 at 302–305 and the last rows from 308 on, and
  // for a player who went on without making it, row 15 at 250–300 and the six again at 306 (G8). The pairs hold
  // only the short stretches of the exceptions, as in the summary setting.
  const kind=step>=250&&step<=300&&!fixes[249].found?'shift':step>=302&&step<=305||step===306&&!fixes[301].found?'saved':step>=308?'reversed':'';
  if(kind){
    const pair=DeskClues.fix(kind,t);
    if(pair)$('proof').insertAdjacentHTML('afterbegin',pair);
    $('proof').insertAdjacentHTML('beforeend',fixSource(kind));
  }
  // FAN is the first misspelling the reader meets, and BRINGO (letters 71–76) the next (H21, K25). The full text keeps
  // the writer's spelling. The summary setting shows it too: letters 1–91 read as in the full text, so the note stays
  // until letter 91. BRINGO is placed after FAN, not after the letter read now: from letter 77 on it is already behind
  // (V3-3).
  if(step>=26&&step<=briefLimit)$('proof').insertAdjacentHTML('beforeend','<small class="spellAside">'+
    t('FAN は FUN（楽しみ）のつづりの誤りです。FAN のあとの BRINGO なども、書き手が書いたとおりに読みます。','FAN is a misspelling of FUN. BRINGO and the other misspellings after it are also kept as the writer wrote them.')+'</small>');
}
// The reading stopped by itself: at a wait point (waitSteps), or at a long note that a small
// screen cannot show under the paper (waitAt). Play reads on. At an exception still to be fixed, the note
// follows the status line, above the hints, so a small screen shows it with Play. At the questions about the
// dotted pairs, a narrow screen also gets a button to the paper (seePaper).
function holdNote(){
  const note=paused&&phase!=='done'?waitSteps[stage]?.[step]||(step===waitAt?readOn:null):null;
  playCue();
  if(!note)return;
  const toPaper=paperWaits[stage]===step?'<button type="button" class="textLink seePaper" id="seePaper">'+t('紙面を見る ↑','See the paper ↑')+'</button>':'';
  // Where the dotted pairs are counted, the count stands under the note (the press itself is read out: huntPair).
  const tally=pairHunts[stage]===step?'<span class="huntTally" id="huntTally">'+huntHTML()+'</span>':'';
  const html='<small class="holdNote">'+note()+tally+toPaper+'</small>';
  // At an exception still to fix, under the status line (and the way to the paper that follows it at row 15).
  const status=stage===6&&fixSteps.includes(step)&&!fixes[step].found?$('fixSee')||$('fixStatus'):null;
  if(status)status.insertAdjacentHTML('afterend',html);
  else $('proof').insertAdjacentHTML('beforeend',html);
  if(toPaper)$('seePaper').onclick=()=>seePaper();
}
// While the reading waits for Play, Play wears a frame and a line just above it says what it waits for: at every
// wait point (waitSteps, in the practice letters and the finale alike), at a note a small screen stopped for
// (waitAt), and at the start when reduced motion keeps the reading still. Reduced motion stops only the frame's
// pulse. The line stands in for the gap and its count beside the letter counter, so the notes below do not move
// (a small screen keeps its held note in view). It repeats the held note for the eye, so it is not a live region:
// Play is described by it instead.
// The reading also stops when something else does it, not the player's Pause (interrupted): a window opened while it
// played (dialog), the tab left (visibilitychange), or Motion turned off at the top (H2). Play then waits the same way.
// At an exception still to fix, the next move is the fix, not Play: the line says so and the frame does not pulse.
let interrupted=false;
function interrupt(){
  if(phase!=='read'||paused)return;
  pause();interrupted=true;playCue();
}
function playCue(){
  const cue=$('playCue');
  if(!cue)return;
  if(phase!=='read'||!paused)interrupted=false;
  const waiting=phase==='read'&&paused&&(!!waitSteps[stage]?.[step]||step===waitAt||step===0||interrupted);
  const fixing=waiting&&stage===6&&fixSteps.includes(step)&&!fixes[step].found;
  $('pause').classList.toggle('awaiting',waiting);
  $('pause').classList.toggle('fixFirst',fixing);
  cue.hidden=!waiting;$('where').hidden=waiting;
  if(!waiting){$('pause').removeAttribute('aria-describedby');return}
  // Play is named in brackets, as in the notes under the paper (「再生」で続きを読もう).
  const text=step===0?t('「再生」を押すと始まります','Press Play to start'):fixing?t('直してから「再生」で続きます','Fix it, then press Play'):t('「再生」を押すと続きます','Press Play to read on');
  if(cue.dataset.text!==text){cue.innerHTML='<span aria-hidden="true">'+t('▶','▶ ')+'</span>'+text;cue.dataset.text=text}
  $('pause').setAttribute('aria-describedby','playCue');
}
// First press: what the note points to on the paper (marks: the dotted pairs to find; the ringed cell of row 15 at
// letter 249; a card's green ring), under the bookmark bar. An enlarged paper first scrolls them into its box. Where
// the button can stay on screen too, the page moves only that far and the label stays: the notes and Play are still in
// reach. Where both cannot fit, the top of the paper goes under the bar as before and the label turns into the way back
// (second press: back, by default to the held note with Play). With everything already in view, nothing moves: the
// marks are pointed out instead. The focus stays on the button.
function seePaper(btn=$('seePaper'),marks='.traces .future',back=()=>notesInView(true),backLabel=t('説明に戻る ↓','Back to the notes ↓')){
  const away=btn.dataset.away==='true',bar=(marker.offsetHeight||44)+8;
  const how={behavior:calm()?'instant':'smooth'};
  const turn=on=>{btn.dataset.away=String(on);btn.textContent=on?backLabel:t('紙面を見る ↑','See the paper ↑')};
  play('paper',.4);
  if(away){back();turn(false);return}
  const box=$('gridBox'),found=[...box.querySelectorAll(marks)];
  if(found.length&&box.classList.contains('enlarged')){
    // Sideways, the ringed cell itself goes to the middle (the frame and arrow of row 15 reach across the row).
    const cells=found.filter(e=>e.classList.contains('cell')),r=(cells.length?cells:found).map(e=>e.getBoundingClientRect()),b=box.getBoundingClientRect();
    const left=Math.min(...r.map(x=>x.left)),right=Math.max(...r.map(x=>x.right));
    box.scrollLeft+=(left+right)/2-(b.left+b.width/2);
  }
  const rects=found.map(e=>e.getBoundingClientRect());
  // The lines join cell centers: a cell's ring reaches about 14 px beyond them.
  const top=Math.min(...rects.map(r=>r.top))-14,bottom=Math.max(...rects.map(r=>r.bottom))+14;
  if(rects.length&&bottom-top<=innerHeight-bar){
    const by=top<bar?top-bar:bottom>innerHeight?bottom-innerHeight:0,b=btn.getBoundingClientRect();
    if(b.top-by>=bar&&b.bottom-by<=innerHeight-4){
      if(by)scrollBy({top:by,...how});
      pointPairs();
      return;
    }
  }
  // The top of the paper under the bar, unless that leaves the marks below the screen (row 15 of an enlarged paper):
  // then the marks, in the middle of what is left.
  let by=box.getBoundingClientRect().top-52;
  if(rects.length&&bottom-by>innerHeight-4)by=top-bar-Math.max(0,(innerHeight-bar-(bottom-top))/2);
  scrollBy({top:by,...how});
  if(rects.length)pointPairs();
  turn(true);
}
// Point out what a note points to for a moment: the dotted pairs (a thicker line), a ring (a thicker ring). Reduced
// motion leaves out the pulse.
function pointPairs(){
  const box=$('gridBox');
  box.classList.remove('pointing');
  void box.offsetWidth;
  box.classList.add('pointing');
  clearTimeout(pointPairs.timer);
  pointPairs.timer=setTimeout(()=>box.classList.remove('pointing'),1600);
}
function playLabel(){$('pause').innerHTML=icon(paused?'motion':'still')+(paused?t('再生','Play'):t('一時停止','Pause'));playCue()}
function pairStrip(){
  const pairs=Ink.evidence(stage);
  const {sheet}=paper();
  const record=pairs.map(item=>step>item.j+(stage===4||stage===6?1:0));
  const k=record.join('')+stage+saved.lang;
  if(lastProof===k)return;
  lastProof=k;
  const anchors={4:[['','E'],['','E']],5:[['ON',''],['SPA',''],['SPA','']],6:[['HAV','G'],['PO','T']]};
  $('proofStrip').innerHTML='<b>'+Ink.icon(sheet[pairs[0].a])+Ink.icon(sheet[pairs[0].b])+'</b>'+icon('next')+
    pairs.map(({a,b,pair},i)=>'<span><small>'+(a+1)+' → '+(b+1)+'</small><strong>'+
      (record[i]?anchors[stage][i][0]+'<mark>'+pair+'</mark>'+anchors[stage][i][1]:'? ?')+'</strong></span>').join('');
}
function showStep(quick=false){
  const {order}=paper(),done=phase==='done';
  revealScenes();syncJump();markScene();pairStrip();
  $('prev').disabled=step===0;
  $('counter').textContent=step+' / '+order.length;
  $('progress').value=step;
  $('playback').classList.toggle('complete',done);
  $('reselect').hidden=done;
  playLabel();
  const [head,details]=beat();
  $('beat').textContent=head;
  $('proof').textContent=details;
  keepSums($('proof'));
  if(stage===4&&step>=81&&!done)$('proof').insertAdjacentHTML('beforeend',thAnswer());
  syncSections();fixNotes();
  if(stage===6&&step>=10&&step<=16)$('proof').insertAdjacentHTML('beforeend',DeskClues.wrapDiagram());
  if(stage===5&&step>=38&&step<54){
    const compare=(word,offset)=>{
      const signs=[0,1].map(i=>Ink.icon(paper().sheet[order[offset+i]]));
      return '<span>'+word+' '+signs[0]+'<mark>'+signs[1]+'</mark></span>';
    };
    $('proof').insertAdjacentHTML('beforeend','<div class="pairExample" aria-hidden="true">'+compare('ONCE',8)+compare('DISTANCES',36)+'</div>');
  }
  if(stage===6&&!done&&step>=1&&step<=9)heightPanel();
  holdNote();
  // The paper and the running text follow the reading as it stands (rawFixes) until each exception is fixed.
  const raw=rawFixes(),path=shownPath(raw),read=path.count(step);
  // Letter 0 names the gap compared before, in its note (beat).
  if(step===0)board.sample(p,true);
  else board.trace(read,quick,done,path.cells);
  fixMarks();markHunt();
  const active=syncReader(raw);
  $('translated').setAttribute('aria-hidden',!done||brief());
  // The summary setting: the running text up to letter 91, then the line and the counts in its place (syncTally).
  $('translated').hidden=brief()&&(done||step>briefLimit);
  syncTally(raw);
  if(step>0&&!done&&!veiled(step-1)&&active){
    const par=$('translated');
    par.scrollTop=active.offsetTop+active.offsetHeight>par.clientHeight-5?active.offsetTop-par.clientHeight+active.offsetHeight+9:0;
    if(!quick&&!calm()){
      const a=board.cell(path.cells[read-1]).getBoundingClientRect(),b=active.getBoundingClientRect();
      const x=a.left+a.width/2-b.left-b.width/2,y=a.top+a.height/2-b.top-b.height/2;
      const f=document.createElement('div');f.className='traveler';f.textContent=active.textContent;
      f.style.left=b.left+'px';f.style.top=b.top+'px';f.setAttribute('aria-hidden','true');body.append(f);
      const anim=f.animate([{transform:'translate('+x+'px,'+y+'px) scale(1.35)',opacity:1},{transform:'translate('+x*.46+'px,'+(y*.46-30)+'px)',opacity:1},{transform:'none',opacity:.4}],{duration:280,easing:'ease-in-out'});
      anim.onfinish=()=>f.remove();
    }
  }
  keepUnits($('proof'));
  if(done){$('returnToRecord')?.remove();summary()}
}
// Holds for explanations and the time to start or finish are not letter gaps.
function tickLater(delay,letter=false){
  clearTimeout(timer);
  if(!paused&&phase==='read')timer=setTimeout(advance,Math.round(delay*pace(letter)));
}
function advance(one=false){
  if(phase!=='read')return;
  // The finale's last letter, shown for a moment (below), goes on to dawn at the next tick, or at Play after a pause.
  if(step>=paper().order.length){finish();return}
  // The finale rests where the sections are named, at the first misspelling and at each exception.
  // Every wait point (waitSteps) is a stop too.
  const waits=waitSteps[stage]||{};
  const stops=[...new Set([...(stage===4?[1,7,8,81,91]:stage===5?[1,10,13,14,34,38,132,169,195]:
    [1,9,10,17,26,65,84,153,154,306,324,340]),...Object.keys(waits).map(Number)])].sort((a,b)=>a-b);
  const next=stops.find(n=>n>step);
  // Every letter reads one at a time, slow enough to follow the path on the paper (190 ms after letter 17), the
  // finale too (G1): about seventy seconds without the waits. End and the scene list skip ahead.
  step=Math.min(next,step+1);
  if(step===paper().order.length){
    // The finale's last letter (DEATH's H) stays in view for a moment before dawn, which on a narrow screen goes up to
    // the top of the page (H4, K4: the jump came while the last words were still being read). A single step and End
    // go on at once, as do the practice letters, whose last page stays where it is.
    if(one||stage!==6){finish();return}
    showStep();play('pen',.45);
    tickLater(1600);
    return;
  }
  const rest=stops.includes(step);
  // Scenes with more to read hold longer: the split gap, PEOPLE ONCE, the wrap to the top and the two SPACEs,
  // and in the finale the named sections, the wrap inside a section and the first misspelling.
  // Longer notes and questions do not hold: they wait for Play (waitSteps).
  // In the finale, letters 1, 10 and 306 wait instead (waitSteps); the first misspelling (26) holds.
  const hold=stage===4?{1:3600}[step]:stage===5?{1:3600,10:4200,14:3600,169:3600}[step]:{26:3600}[step];
  // Wait at a wait point until the player presses Play. Single steps and jumps never wait here.
  let held=!one&&!!waits[step];
  if(held)paused=true;
  showStep();
  // A small screen that cannot show a long note under the paper waits there too.
  if(!one&&!held&&hold&&!notesFit()){held=true;paused=true;waitAt=step;playLabel();holdNote()}
  // In the summary setting, the step past letter 91 says once that no English is shown from there (syncTally).
  const switched=step===briefLimit+1&&brief()?$('briefTally').querySelector('.briefSwitch')?.textContent||'':'';
  if(rest){
    play([17,84,81,10,132].includes(step)?'pair':'mark',.64);
    announce(said($('beat').textContent,proofText()));
  }else{
    play('pen',step<17?.73:.45);
    if(switched&&!one)announce(switched);
  }
  // A single step names its letter, as the running text shows it (letters 1–91 in the summary setting).
  if(one)announce(step+' / '+paper().order.length+(veiled(step-1)||!lines[step-1]?.classList.contains('shown')?'':' '+lines[step-1].textContent)+(switched?' '+switched:''));
  if(!one&&(held||hold))notesInView(held);
  if(!one&&!held)tickLater(hold||(rest?(stage===6?1740:1180):step<17?266:190),!hold&&!rest);
}
// On a narrow screen the notes sit below the paper and the controls. When the reading rests on a longer
// note, scroll just enough to show it. A held note keeps Play in view; a running reading keeps the
// top of the paper in view. Both stay below the bookmark bar that appears once the page has scrolled.
// Play after a held note returns to the paper.
let lifted=false,waitAt=-1;
const liftRoom=()=>$('gridBox').getBoundingClientRect().top-(marker.offsetHeight||44)-8;
function notesFit(){
  if(innerWidth>=770)return true;
  const need=$('proof').getBoundingClientRect().bottom-innerHeight+12;
  return need<=0||need<=liftRoom();
}
function notesInView(held){
  if(innerWidth>=770)return;
  // A held reading aims at its note, which an unfixed exception puts above the hints.
  const notes=((held&&$('proof').querySelector('.holdNote'))||$('proof')).getBoundingClientRect().bottom;
  const by=Math.min(notes-innerHeight+12,held?$('pause').getBoundingClientRect().top-(marker.offsetHeight||44)-8:liftRoom());
  if(by<1)return;
  scrollBy({top:by,behavior:calm()?'instant':'smooth'});
  lifted=true;
}

function finish(){
  if(phase!=='read')return;
  deskBlock('manual',false);
  const painted=deskBefore('finish');
  const moveFocus=$('playback').contains(document.activeElement);
  clearTimeout(timer);Foley.stop();
  phase='done';step=paper().sheet.length;paused=false;original=calm();
  if(past.at(-1)?.phase!=='recap')delete saved.hiddenRuns[stage];
  // The record compares the gaps read when the letter was first solved (H15, K16): a retry with cards or a review with
  // the peaks hidden does not replace them (a record from before they were kept gets its first ones here).
  if(round.length&&(!hasDone(stage)||!saved.latest[stage]?.length))saved.latest[stage]=round.slice(-3);
  if(!hasDone(stage))saved.done.push({id:stage,date:date()});
  if(stage===6)$('caseClock').textContent=t('夜明け','Dawn');
  save();letterTray();answerLayout();showStep(true);toggleDay(stage===6);
  play(stage===6?'dawn':'solve');
  announce(said($('beat').textContent,proofText()));
  if(moveFocus){$('beat').setAttribute('tabindex','-1');$('beat').focus({preventScroll:true})}
  body.classList.remove('reading');
  if(stage!==6&&!$('box').open&&moveFocus){
    const next=$('nextLetter').getBoundingClientRect();
    if(next.bottom>innerHeight)$('beat').scrollIntoView({block:'start'});
  }
  // From 770px to 1023px the read letter takes one column (H14): its notes move below the paper, so the page follows
  // the heading of the notes, where the replay was read (the finale too: its dawn shows over the whole desk).
  else if(oneColumnAnswers()&&!$('box').open)$('beat').scrollIntoView({block:'start'});
  if(stage===6){
    if(innerWidth<770 && !$('box').open){
      if(moveFocus)$('jumpEnd').focus({preventScroll:true});
      scrollToStart();
    }
    if(!calm()){
      const dawn=document.createElement('div');dawn.className='firstLight';body.append(dawn);
      setTimeout(()=>dawn.remove(),4100);
    }
  }
  painted();
}
const insight=n=>({
  4:t('同じ組が何度もそろう間隔から、文字の並べ方を見つけました。','The gap where the same pairs lined up again and again showed how the letters were arranged.'),
  5:t('順番と文字を両方戻すと、電信の文章が読めました。','With both the order and the letters restored, the telegram could be read.'),
  6:t('赤い線の2組は、HAVING と POINT の中で隣どうしの IN になりました。間隔19の山が、読み順を見つける手がかりでした。','The two red pairs became IN, side by side, in HAVING and POINT. The peak at gap 19 was the clue to the reading order.')
})[n];
function summary(){
  $('translated').scrollTop=0;
  if(stage!==4&&!brief()){
    const change=document.createElement('button');
    change.id='flipPaper';$('inspect').after(change);
    function displaySheet(){
      $('gridBox').classList.toggle('showCipher',original);
      change.textContent=original?t('英字に戻す','Letters'):t('元の記号','Symbols');
      change.setAttribute('aria-pressed',original);
    }
    displaySheet();
    change.onclick=()=>{original=!original;displaySheet();play('paper')};
  }
  $('beat').textContent=stage===6?t('51年の夜が明ける','Dawn after 51 years'):t('手紙が読めました','You read the letter');
  $('proof').textContent=insight(stage);
  // The telegram's note follows what the player met before (3.3): the two practices it combines after Practice 3; the
  // two E symbols compared at letter 38 after Z408's guess; else the purpose of the method named at the second P (H7).
  const once=t('試し読みの PEOPLEON に CE が続くと、PEOPLE ONCE（かつて人々は）と読めます。','With CE, PEOPLEON becomes PEOPLE ONCE. ');
  const notes={
    4:t('船は海の向こうの港へ。文字を変えずに位置を入れ替える方法を「転置」と呼びます。','Changing the order of the letters, without changing the letters themselves, is called transposition.'),
    5:once+(fromP3()?t('<span class="unbroken">練習3</span>の同音換字に、<span class="unbroken">練習1</span>の転置を重ねた暗号です。対応表があっても、順番を戻すまでは読めませんでした。',
        'This telegram adds Practice 1’s transposition on top of Practice 3’s homophonic substitution. Even with the key, it couldn’t be read until the order was restored.'):
      metHomophones()?t(nameSign('点の記号','.','も')+'、'+nameSign('上半分をぬった丸の記号','2','も')+'、Eを表していました。同じ英字に場所ごとに別の記号を使う「同音換字」と、記号の順番を変える「転置」を重ねた暗号です。',
        nameSign('The dot symbol ','.')+' and the circle with its top half '+nameSign('filled ','2')+' both stood for E. Several symbols can stand for the same letter (homophonic substitution), and their order was also changed (transposition).'):
      t('同音換字は、記号を数えてもEが見つからないようにする工夫です。この電信は、それに記号の順番を変える「転置」を重ねた暗号です。',
        'Homophonic substitution keeps E from being found by counting the symbols. This telegram also changes the order of the symbols (transposition).')),
    6:finaleNote()
  };
  const digest='<p><b>'+t('手紙の要旨','Summary')+'</b></p><p>'+finaleGist()+'</p>';
  // Why the solution is trusted: one key reads all three sections to the end, which Z13 cannot offer.
  const verdict='<p class="verdict">'+t('340個の記号が、同じ対応表で3つの区画とも英文になりました。読み方を変えたのは英語が崩れた3か所だけで、ほかはすべて同じ斜めの道で読めます。13個しかないZ13とは違い、こうして最後まで確かめられることが、この解読が正しいと考えられている理由の1つです。',
    'All 340 symbols became English in all three sections with the same key. Only the three places where the English broke were read differently; everything else follows the same diagonal path. Unlike the 13-symbol Z13, this solution can be checked all the way to the end, and that is one reason it is accepted as correct.')+'</p>';
  // Under the telegram's note, its two steps (homophonic substitution, then transposition): the figure the sender's note
  // used to show before the guesses (3.3).
  // The finale's key (D1, D6), right under the verdict, in both settings: it adds the key to the archive and opens it there
  // (openKey). Its name says so, apart from View key under the paper, which stays as it is.
  const keyButton=stage===6?'<button type="button" id="finaleKey" aria-haspopup="dialog">'+icon('box')+'<span>'+CaseArchive.keyLabel(t,1,!!(saved.filedKeys&2))+'</span></button>':'';
  $('conclusion').innerHTML=(brief()?digest:translation()+'<p>'+notes[stage]+'</p>'+(stage===5?'<div class="methodPair">'+telegramExample()+'</div>':''))+(stage===6?verdict+keyButton+'<button class="textLink" id="exception">'+notesName()+'</button>':'');
  // Numbers keep their units here too (V2-02: 13｜個, 17｜日前, 340｜個, 1｜文字 split at dawn and under the telegram): the
  // notes, the summary, the verdict and the translation with its note.
  $('conclusion').querySelectorAll('p, .translation small').forEach(el=>keepUnits(el));
  if(stage===6){
    const key=$('finaleKey');
    key.onclick=()=>openKey(1,key);
    $('exception').onclick=()=>dialog('notes');
  }
  if(stage===6&&!brief()){
    $('translated').insertAdjacentHTML('beforebegin','<button id="hideLetter" class="textLink">'+t('要旨だけにする','Show summary only')+'</button>');
    $('hideLetter').onclick=()=>{
      setSummary(true);renderDesk();
      $('beat').tabIndex=-1;$('beat').focus();
    };
    // Right under the full text, outside it, so the letters in the text stay the deciphered ones.
    $('spellNote')?.remove();
    // Where LIFE IS goes is told in the window of the button below, which has no word of death or violence (the note
    // of the Japanese translation says it too, but sits in a box marked as mentioning them).
    $('translated').insertAdjacentHTML('afterend','<p id="spellNote" class="spellNote">'+
      t('FAN や BECAASE は書き手のつづりです。たとえば、ここでの FAN は FUN（楽しみ）の意味です。語のあいだの空白は補ったものです。LIFE IS を読む位置については、下の「2組の位置・例外と LIFE IS の別の読み方」で説明しています。',
        'FAN and BECAASE preserve the writer’s spelling. Here FAN means FUN. Spaces between words were added. For the two places where LIFE IS can be read, see “The two pairs, the exceptions, and where LIFE IS goes” below.')+'</p>');
  }
  if(brief()){
    $('conclusion').insertAdjacentHTML('beforeend','<button class="textLink" id="showLetter">'+t('死や暴力に触れる全文を表示する','Show the full text about death and violence')+'</button>');
    $('showLetter').onclick=()=>{
      setSummary(false);renderDesk();
      $('translated').tabIndex=-1;$('translated').focus();
    };
  }
  // A solved practice leads on by nextAfter: a player sent to practice from the end of the case files goes on to the
  // finale once Practices 1 and 4 are done (with nextNote's line on Practices 2 and 3, under the telegram's).
  const next=stage===6?null:nextAfter(stage);
  const note=stage!==6?nextNote():(saved.stamps&2)?'':
    t('Z340の「調査済」の印は、次の振り返りで押せます。','You can stamp Z340 as reviewed on the next screen.');
  // The telegram says what comes next (H23, E9): the first case letter, read by placing words (as in Practice 3 for a
  // player who did it), or, after Z408's guess with Practice 3 done, what the finale's solvers had to do without a key.
  // The case letters are named (Z and the number of symbols) only in the case files, as on the cover; so is Z340.
  const ahead=stage!==5?'':saved.caseProgress<2?(fromP3()?t('事件編の<span class="unbroken">1通目</span>でも、<span class="unbroken">練習3</span>と同じように、語を当てはめて読みます。','In the first case letter, too, you’ll place words to read it, as in Practice 3.'):
      t('事件編の<span class="unbroken">1通目</span>では、対応表のない暗号に、文に出てきそうな語を当てはめて読みます。','In the first case letter, you’ll read a cipher with no key by placing words likely to appear in it.')):
    fromP3()?t('対応表がないときは、並べ方の候補ごとに、<span class="unbroken">練習3</span>のように対応表を作ることになります。最終章の本物の暗号を解いたチームは、それをプログラムでくり返しました。',
      'Without a key, you’d have to build one, as in Practice 3, for every possible order. The team that solved the real cipher in the finale had a program do exactly that.'):'';
  $('after').innerHTML=(ahead?'<p class="afterNote">'+ahead+'</p>':'')+
    (note?'<p class="afterNote">'+note+'</p>':'')+
    '<button class="primary" id="nextLetter">'+(stage===6?t('解読の夜を振り返る','Look back on the night'):nextLabel(next))+icon('next')+'</button>'+
  '<div class="again"><button id="replay">'+icon('replay')+t('道筋を再生','Trace again')+'</button><button id="retry">'+t('カードで再挑戦','Retry with cards')+'</button><button id="againGraph">'+t('山を隠して復習','Review with hidden peaks')+'</button></div>';
  $('nextLetter').insertAdjacentHTML('afterend',PostDesk.invite(saved.posts,t));
  $('after').insertAdjacentHTML('beforeend',reviewList(stage,true));
  bindReview($('after'));
  $('after').querySelector('[data-post]').onclick=()=>openPost(CHAPTERS[stage].post);
  $('nextLetter').onclick=forward(()=>stage===6?recap():openNext(next));
  $('retry').onclick=()=>retryLetter(stage);
  $('againGraph').onclick=()=>retryLetter(stage,false);
  $('replay').onclick=()=>{
    toggleDay(false);startReading();
  };
}
// The other letter offered first (CHAPTERS[n].post), or the first one not yet read. Practices 2 and 3 offer none.
function openPost(preferred){
  if(![0,1,2].includes(preferred))preferred=0;
  remember();stop();phase='post';hint=0;
  postState=PostDesk.fresh(!saved.posts.includes(preferred)?preferred:[0,1,2].find(i=>!saved.posts.includes(i))??preferred);
  postState.solved=saved.posts.includes(postState.id);
  renderPost(true);
}
function renderPost(moveFocus){
  toggleDay(false);controls();
  PostDesk.render($('post'),postState,{
    t,play,announce,keepUnits,done:saved.posts,forward,leaveMessage,get guide(){return saved.showGuide},calm,pace,
    // The practices with gaps already solved, so the letter names only edges the player has seen: Practice 1 joins
    // the bottom edge to the top (14 = 13 + 1), Practice 4 too (17 = 15 + 2), the finale within its sections (19 = 17 + 2).
    edges:{p1:hasDone(4),p4:hasDone(5),finale:hasDone(6)},
    exit:()=>revisit(past,future),win:id=>{
      const painted=deskBefore('win');
      if(!saved.posts.includes(id)){saved.posts.push(id);save()}
      return painted;
    }
  });
  if(moveFocus){
    scrollToStart();$('postTitle').focus({preventScroll:true});play('paper');
  }
}
function retryLetter(n,cards=true){
  openStage(n,false,true,cards);
  if(!cards)focusGraph();
}
// Every hint a chapter offers, by the name of its place: the chapter's own hint (three steps, beside the paper),
// in the finale also the two-step hints at its three exceptions, and in the case files those of the guess on Z408.
// Each names the most opened, as the hint panels number them ("1 / 2"). English puts the count in brackets, so that
// "row 15 (1/2)" does not run the row and the count together. On the page (html) each name stays on one line with its
// count, so that a narrow record never breaks "いちばん多い記号 2/3" inside the name or before the count (R4-2); the saved
// image wraps its own lines (folio.js).
function hintLog(id,html=false){
  // Practices 2 and 3 keep their hints by move (keyHints), like the case files: no chapter hint beside the paper.
  const used=id==='Z408'?Object.entries(caseHintMoves).map(([k,[top,ja,en]])=>[saved.caseHints[k]||0,top,ja,en]):
    keyLetter(id)?Object.entries(keyHintMoves[id]).map(([k,[top,ja,en]])=>[saved.keyHints[id]?.[k]||0,top,ja,en]):
    [[saved.hits[id]||0,3,'章のヒント','chapter hint'],...(id===6?Object.entries(fixHintMoves).map(([n,[top,ja,en]])=>[saved.fixHints[n]||0,top,ja,en]):[])];
  const open=used.filter(([n])=>n);
  const item=([n,top,ja,en])=>{const s=t(ja+' '+n+'/'+top,en+' ('+n+'/'+top+')');return html?'<span class="unbroken">'+s+'</span>':s};
  return t('番号付きヒント　','Numbered hints: ')+(open.length?open.map(item).join(t('、',', ')):t('なし','none'));
}
// The path of the night in story order: what each letter gave as a clue, and what it showed.
// Card lines use only the desk's own words and nothing about death or violence, so they suit the
// summary setting too. Gaps and counts come from this record; the letters are already read.
// The first step names what was guessed on the way: a tall bar (Practices 1 and 4, the finale), a common symbol
// (Practices 2 and 3), a likely word (Practice 3, Z408).
const pathMethod=()=>[t('予想する（高い棒・多い記号・出てきそうな語）','Guess (a tall bar, a common symbol, a likely word)'),t('試し読み','Try a reading'),t('続きも英語か確かめる','Check that what follows is English too')];
const pathClose=()=>t('Z340では、同じ対応表で340個の記号が最後まで英文になったので、読み方を確かめられました。Z13は記号が13個しかなく、確かめるための続きがありません。',
  'In Z340, one key turned all 340 symbols into English to the very end, so the reading could be checked. Z13 has only 13 symbols, so there is nothing more to check it against.');
const recordedGap=n=>(saved.latest[n]||[]).at(-1)||PAPERS[n].target;
function pathCards(){
  const used=n=>{
    const g=recordedGap(n);
    return [g,Ink.count(PAPERS[n].sheet,g).total];
  };
  const cards=[],progress=saved.caseProgress,posts=saved.posts.length;
  if(hasDone(4)){
    const [g,c]=used(4);
    cards.push({id:4,tag:chapter(4),title:title(4),
      clue:t('間隔'+g+'の山（'+c+'回）','The peak at gap '+g+' ('+c+' repeats)'),
      // Most, not all: at gap 14, 72 of the 77 pairs were neighbors. Pairs that wrap at an edge were not.
      found:t(g+'マス離れた2文字の多くは、もとの文では隣どうしだった（転置）','Most letter pairs '+g+' cells apart had been neighbors in the original text (transposition).')});
  }
  // Practices 2 and 3, read on the key desk: its own clue and finding (KeyDesk.card). Their record has no gaps.
  for(const n of [1,2])if(hasDone(n))cards.push({id:n,tag:chapter(n),title:title(n),...KeyDesk.card(n,t)});
  if(hasDone(5)){
    const [g,c]=used(5);
    // The peak gives the order. The key gave the shared letters: the one built in Practice 3 (4.3), else the desk's,
    // with the second P.
    cards.push({id:5,tag:chapter(5),title:title(5),
      clue:t('記号のまま数えた、間隔'+g+'の山（'+c+'回）','The peak at gap '+g+' ('+c+' repeats), counting the symbols as they are'),
      found:fromP3()?t(g+'マス離れた記号の多くは、もとの文では隣どうしだった（転置）。順番を戻すと、練習3の対応表で英語になった（同音換字）',
        'Most symbol pairs '+g+' cells apart stood for letters that had been neighbors in the original text (transposition). Once the order was restored, the key from Practice 3 gave English (homophonic substitution).'):
        t(g+'マス離れた記号の多くは、もとの文では隣どうしだった（転置）。違う記号が、同じ英字を表していた（同音換字）',
        'Most symbol pairs '+g+' cells apart stood for letters that had been neighbors in the original text (transposition). Different symbols stood for the same letter (homophonic substitution).')});
  }
  if(posts)cards.push({tag:t('別の手紙','Other letters'),title:t('練習用に作った手紙　'+posts+' / 3','Extra practice letters · '+posts+' / 3'),
    clue:t('書き出しと文の途中の2か所','The opening and the middle'),
    // Only "Under the stars" has a taller bar that is wrong.
    found:saved.posts.includes(2)?t('2か所とも英語になる間隔が正しかった。いちばん高い棒が外れることもあった','The right gap gave English in both places. Even the tallest bar could be wrong.'):
      t('2か所とも英語になる間隔が正しかった','The right gap gave English in both places.')});
  if(progress>=2)cards.push({tag:'Z408',title:t('新聞3紙に分けられた手紙','Split among three newspapers'),
    clue:t('文に出てきそうな語','Words likely to appear in the message'),
    // In the order of the page: counting failed (the most common symbol stood for M, as the preface and the first
    // move's wrong choice say), the word placed read again in another row, the third word was chosen by what was
    // already written (LIKE, not HIKE or LIVE). No word of killing here, as on every card. The method named as the
    // practices' cards name theirs (V1-4): E split among several symbols is why M came out on top.
    found:t('いちばん多い記号は、EではなくMを表していた（同音換字）。当てはめた語が、ほかの行でも読めた。すでに入った英字とぶつからない語だけが残った。順番の入れ替えはなかった',
      'The most common symbol stood for M, not E (homophonic substitution). The word you placed could be read in another row too. Only words that agreed with the letters already written were left. The order had not been changed.'),
    note:t('1969年のハーデン夫妻の記録をもとに、手順の一部をこの机用に再現しました。','This desk recreates part of the Hardens’ work from accounts of the 1969 solution.'),hints:hintLog('Z408'),hintsHTML:hintLog('Z408',true)});
  if(progress>=5){
    const both=progress>=7;
    cards.push({tag:both?t('Z13・Z32','Z13 & Z32'):'Z13',title:both?t('1970年に届いた2通','Two letters from 1970'):t('私の名前は……','My name is…'),
      clue:both?t('記号の数（13個と32個）','The number of symbols (13 and 32)'):t('記号の数（13個）','The number of symbols (13)'),
      // As the Z13 page lets the player find: answers that fit are easy to make, none can be checked. With Z32, what its
      // page counts (and lets the player find): only three of its symbols appear twice.
      found:t('当てはまる答えはいくつも作れても、続きで確かめられない'+(both?'。Z32は、2回出てくる記号が3つだけだった':''),
        'Many answers can be made to fit, but there is no more text to check them against.'+(both?' In Z32, only three symbols appear twice.':''))});
  }
  if(hasDone(6)){
    const [g,c]=used(6);
    cards.push({id:6,tag:chapter(6),title:title(6),
      clue:t('間隔'+g+'の山（'+c+'回）','The peak at gap '+g+' ('+c+' repeats)'),
      // As on the fold page: going down came first, then the wrap inside a section was compared with it (G19). The order
      // found is the transposition, named as on Practice 1's card (V1-4); the key was borrowed.
      found:t('下へ進む読み方と読み比べると、区画の中で上に戻るほうが読めた（転置）。英語が崩れる3か所も、記号の位置や読む向きを直すと英語になった',
        'When compared with going on down, only wrapping to the top inside each section read as English (transposition). The three places where the English broke also became English once a symbol was moved or the reading direction was changed.'),
      note:t('2020年12月に、3人の解読チームが突き止めた読み方','The reading a team of three worked out in December 2020')});
  }
  return cards;
}
// One card per step of the night. A solved chapter keeps its record under the card: the date,
// hints, the gaps used and compared, the retry buttons and every gap tried.
// Keep presentation history separate from completion. A jump displays just its destination.
// Missing history is an older record. It cannot tell us which scenes the player skipped.
function markScene(){
  if(phase!=='read'||document.hidden||!$('jump').value)return;
  const shown=saved.shownScenes[stage];
  if(!shown||shown.includes(step))return;
  shown.push(step);
  if(hasDone(stage))save(); // First run is saved at finish. A review can return immediately.
}
function reviewList(id,atEnd=false){
  const all=sceneStops(id);
  if(!all.length||!hasDone(id))return '';
  const shown=saved.shownScenes[id];
  const missing=shown?all.filter(([n])=>!shown.includes(n)).length:0;
  if(atEnd&&!missing)return '';
  const heading=t('場面を見直す','Revisit scenes')+
    (missing?t('　未表示 '+missing+'件',' · '+missing+' not shown'):'');
  const note=shown?t('選んだ場面で再生が止まります。','Playback pauses at the scene you choose.'):
    t('以前の記録には、どの場面を表示したかが残っていません。','This earlier record has no viewing history for individual scenes.');
  return '<details class="sceneReview" data-review="'+id+'"><summary>'+heading+'</summary><p>'+note+'</p>'+
    all.map(([n,j,e])=>{
      const unseen=shown&&!shown.includes(n);
      const label=id===6&&n===306&&saved.brief?sixPlace():t(j,e);
      return '<button type="button" data-scene="'+n+'"><span>'+n+t('字目　',' · ')+safe(label)+'</span>'+
        (shown?'<small class="'+(unseen?'missed':'seen')+'">'+(unseen?t('未表示','Not shown'):t('表示済み','Shown'))+'</small>':'')+'</button>';
    }).join('')+'</details>';
}
function bindReview(parent){
  parent.querySelectorAll('.sceneReview [data-scene]').forEach(button=>button.onclick=()=>{
    const id=+button.closest('details').dataset.review,n=+button.dataset.scene;
    if(!hasDone(id)||!sceneStops(id).some(([k])=>k===n))return;
    button.focus({preventScroll:true});
    if(phase==='recap'){
      // Open a completed replay directly. Leave the cover's resume point and active retry intact.
      prepareStage(id,false,false,false);
      phase='read';step=n;lesson=0;retryMode=0;paused=true;retrace=false;
      blind=original=lifted=false;round=[];waitAt=-1;hunted=[];
      p=recordedGap(id);
      toggleDay(false);renderDesk();
      announce(step+' / '+paper().sheet.length+' '+said($('beat').textContent,proofText()));
    }else if(phase==='done'&&stage===id)seek(n,'jump');
    else return;
    $('jump').focus({preventScroll:true});
    $('scenes').scrollIntoView({block:'center',behavior:'instant'});
  });
}
function pathHTML(){
  // Practices 2 and 3 can use their existing Start over action. Neither uses a graph.
  const record=id=>keyLetter(id)?'<div class="cardRecord"><small>'+completedOn(id)+t('　',' · ')+hintLog(id,true)+'</small>'+
    '<button class="textLink" data-practice-again="'+id+'">'+t('手順1からもう一度','Retry from step 1')+'</button></div>':'<div class="cardRecord"><small>'+completedOn(id)+t('　',' · ')+hintLog(id,true)+'</small><p class="pathNote">'+trail(id,s=>'<span>'+s+'</span>')+'</p>'+
    '<button class="textLink" data-retry="'+id+'">'+t('カードで再挑戦','Retry with cards')+'</button> <button class="textLink" data-again-graph="'+id+'">'+t('山を隠して復習','Review with hidden peaks')+'</button>'+reviewList(id)+ledgerHTML(id)+'</div>';
  return '<section class="pathway" aria-labelledby="pathTitle"><h2 id="pathTitle">'+t('解読の道すじ','Your path through the letters')+'</h2>'+
    '<p class="pathNote">'+t('見どころには、再生で飛ばした場面も含みます。ヒントの数字は、各手順で開いた段階です。英単語のヒントは記録しません。','These highlights include scenes you may have skipped. The numbers show how far you got with each hint. Word clues aren’t recorded.')+'</p>'+
    '<ol class="pathType" aria-label="'+t('どの手紙でも使った手順','The steps used on every letter')+'">'+pathMethod().map(s=>'<li>'+s+'</li>').join('')+'</ol>'+
    '<ol class="pathCards">'+pathCards().map((card,i)=>'<li class="pathCard'+(card.id?' memo':'')+'" style="--delay:'+i*200+'ms">'+
      '<h3><span class="pathTag">'+card.tag+'</span><span class="pathName">'+card.title+'</span></h3>'+
      '<p class="clueLine"><span class="clue"><span class="sr">'+t('手がかり　','Clue: ')+'</span>'+card.clue+'</span> '+
      '<span class="found"><span class="toFound" aria-hidden="true">→</span><span class="sr">'+t('わかったこと　','What it showed: ')+'</span>'+card.found+'</span></p>'+
      (card.note?'<p class="cardNote">'+card.note+'</p>':'')+(card.hints?'<p class="cardHints"><small>'+(card.hintsHTML||card.hints)+'</small></p>':'')+(card.id?record(card.id):'')+'</li>').join('')+'</ol>'+
    '<p class="pathEnd">'+pathClose()+'</p></section>';
}
// The record's way back to the read finale names the page it returns to, the full letter or its summary, as the setting
// says now: also after the setting is changed on this page (in Settings or the archive, applyBrief). From a practice's
// read letter, which has no summary, it stays "Back to the desk".
function toTableLabel(){
  const v=past.at(-1);
  if(phase==='recap'&&!v&&$('toTable'))$('toTable').textContent=t('表紙に戻る','Back to the cover');
  if(phase==='recap'&&v?.phase==='done'&&v.stage===6&&$('toTable'))$('toTable').textContent=brief()?t('Z340の要旨に戻る','Back to the Z340 summary'):t('Z340の全文に戻る','Back to the full Z340 message');
}
function recap(){
  if(phase!=='recap')remember();
  stop();phase='recap';toggleDay(true);controls();play('paper');
  const e=$('memory');
  const showEnding=finaleComplete();
  e.innerHTML='<div class="eyebrow">ZODIAC CIPHER  ·  SOLVER’S DESK</div><h1 id="recapTitle" tabindex="-1">'+t('解読の夜を振り返る','A night of discoveries')+'</h1>'+
    CaseNight.ledger(caseLog(),t,saved.stamps,saved.showGuide)+
    (showEnding&&!(saved.stamps&2)?CaseNight.punch(t,'Z340'):'')+
    pathHTML()+
    '<p class="endnote">'+t('解読チームが見つけた読み方を、今夜はこの机でたどりました。','Tonight, at this desk, you followed the reading the solvers found.')+'</p>'+
    '<div class="start"><button class="primary" id="savePNG">'+t('解読記録を画像で保存','Save record as PNG')+'</button><button id="toTable">'+t('机に戻る','Back to the desk')+'</button></div><div id="pngstatus" role="status"></div>';
  if(showEnding){
    $('savePNG').classList.remove('primary');
    const watch=document.createElement('button');
    watch.id='watchEnding';watch.className='primary';watch.type='button';
    watch.innerHTML='<img src="art/rose.svg" alt="">'+t('今夜の資料をしまう','Put the papers away');
    watch.onclick=()=>{
      optionalDesk('card',()=>keepsake?.close?.());
      // WebKit does not focus buttons on a pointer click. Give the modal a return target.
      watch.focus({preventScroll:true});
      cancelChapter('ending');
      DeskEnding.show({
        t,dates:caseLog().map(item=>item.date),guide:saved.showGuide,calm:calm(),
        sound,playerName:currentName(),home:returnToCover,others:()=>openPost(0)
      });
    };
    $('savePNG').closest('.start').before(watch);
  }else{
    e.insertAdjacentHTML('beforeend',PostDesk.invite(saved.posts,t));
    e.querySelector('[data-post]').onclick=()=>openPost(0);
  }
  // The cards' clues and findings keep each number with its unit (V2-02: 50｜種類, 19｜回), inside their boxes (the
  // line of a card is a flex row of the clue and the finding).
  e.querySelectorAll('.pathCards .clue, .pathCards .found, .cardNote, .pathEnd').forEach(el=>keepUnits(el));
  e.querySelectorAll('[data-practice-again]').forEach(b=>b.onclick=()=>{
    openStage(+b.dataset.practiceAgain,false,true);
  });
  e.querySelectorAll('[data-retry]').forEach(b=>b.onclick=()=>retryLetter(+b.dataset.retry));
  e.querySelectorAll('[data-again-graph]').forEach(b=>b.onclick=()=>retryLetter(+b.dataset.againGraph,false));
  bindReview(e);
  toTableLabel();
  e.querySelectorAll('[data-day-letter]').forEach(b=>b.onclick=()=>inspectCase(+b.dataset.dayLetter,0,b));
  CaseNight.wireStamp(e,t,1,i=>{
    const painted=markFile(i);
    const second=e.querySelector('[data-day-letter="1"] .fileMail');
    const imprint=document.createElement('em');
    imprint.className='inked';imprint.textContent=t('調査済','Reviewed');second.append(imprint);
    return ()=>{
      painted();
      optionalDesk('card',()=>keepsake?.refresh?.());
    };
  });
  $('savePNG').onclick=record;$('toTable').onclick=()=>past.length?revisit(past,future):returnToCover();inspectTrials(e);
  if(showEnding&&deskRecord&&deskStyleReady('card')&&globalThis.DeskKeepsake?.mount){
    optionalDesk('record',()=>deskRecord.sync(saved,{phase:'recap'}));
    keepsake=optionalDesk('card',()=>globalThis.DeskKeepsake.mount(e,{
      record:deskRecord,lang:saved.lang,guide:saved.showGuide,playerName:currentName
    }));
  }
  scrollToStart();$('recapTitle').focus({preventScroll:true});
}
function record(){
  try {
    const c=document.createElement('canvas');
    // The same cards as the page: clue → what it showed, then the record of a solved chapter.
    const entries=pathCards().map(card=>({
      heading:card.tag+'   '+card.title,
      body:card.clue+'  →  '+card.found,
      note:card.note||'',
      meta:card.id?completedOn(card.id)+'     '+hintLog(card.id)+'     '+trail(card.id):card.hints||''
    }));
    // The steps on two lines, the first (what was guessed) alone, so that no step is cut in two at the image's width.
    const [guess,...rest]=pathMethod();
    CaseFolio.draw(c,{t,title:document.title,rows:caseLog(),entries,method:guess+'\n→  '+rest.join('  →  '),close:pathClose()});
    const a=document.createElement('a');a.href=c.toDataURL('image/png');a.download='solvers-desk-'+date()+'.png';a.click();
    $('pngstatus').textContent=t('画像を作成しました。','Your image is ready.');play('mark');
  }catch{$('pngstatus').textContent=t('画像を保存できませんでした。記録はこの画面で読めます。','Image not saved. You can still read the record here.')}
}
function historySheet(){
  // The same wording as the case files (story.js), so the two pages never disagree.
  const docs=[
    ['1969.07.31','Z408',t('新聞3紙に分けて送った暗号文','Split among three newspapers'),
      t('408個の記号を136個ずつに分け、手紙を添えてバレーホ・タイムズ・ヘラルド、サンフランシスコ・エグザミナー、サンフランシスコ・クロニクルの各紙に送りました。','Three newspapers received a letter and 136 symbols each. The Vallejo Times-Herald, San Francisco Examiner and San Francisco Chronicle together held all 408.'),
      // How long they took is told, not dated: the sources differ (within a week, twenty-some hours), and the
      // date shows only when their solution arrived (G6, as in the case files).
      // What arrived is the 回答, as in the case files and the timeline (rA-R8).
      t('高校の先生のドナルド・ハーデンと妻のベティが、新聞に載ったこの暗号に取り組みました。2人は文に出てきそうな語を当てはめて、記号と英字の対応を見つけました。1週間ほどで解いたと伝えられています。1969年8月8日、夫妻の回答がクロニクル紙に届きました。Z408は英字を記号に置き換えただけの暗号で、文字の順番は入れ替えていません。最後の18個の記号の意味は、今もわかっていません。',
        'Donald Harden, a high school teacher, and his wife Bettye took on the cipher printed in the newspapers. They tried words likely to appear in the message and worked out which symbol stood for which letter. They are said to have solved it in about a week. On August 8, 1969, the Chronicle received their solution. Z408 only swaps letters for symbols; the letters stay in their original order. The meaning of the last 18 symbols is still unknown.')],
    ['1969.11.08','Z340',t('51年後に読めた暗号文','A 51-year wait'),
      t('クロニクル紙に送った暗号文です。横17列・縦20行に340個の記号が並び、記号の種類は解読チームの数え方で63です。Z408のように記号を英字に置き換えるだけでは、文章になりませんでした。','It was sent to the Chronicle. Its 17 columns and 20 rows hold 340 symbols, of 63 kinds in the solvers’ transcription. Swapping symbols for letters, as with Z408, did not give a message.'),
      // The timeline opens before the finale, so it names neither the diagonal nor the sections. The finale says that after naming them.
      t('2020年12月、デビッド・オランチャク、サム・ブレイク、ヤール・ファン・エイクの3人のチームが解読しました。コンピューターで多くの並べ方を試し、読む順番を突き止めました。','In December 2020, it was solved by a team of three: David Oranchak, Sam Blake and Jarl Van Eycke. They tested many arrangements by computer and worked out the reading order.')],
    ['1970.04.20','Z13',t('「私の名前は」に続く13個','After “My name is”'),
      t('クロニクル紙への手紙で、前の暗号は解けたかと問いかけ、「私の名前は」に続けて13個の記号を記しました。','A letter to the Chronicle asked whether the previous cipher had been cracked. Thirteen symbols followed “My name is.”'),
      t('いくつもの名前が候補に挙がりましたが、広く認められた解読結果はありません。','Many names have been proposed, but none is generally accepted.')],
    ['1970.06.26','Z32',t('地図と一緒に届いた32個','A map and 32 symbols'),
      t('クロニクル紙に道路地図と手紙を送り、地図と32個の記号から爆弾の場所がわかると書きました。','The writer sent the Chronicle a road map and claimed that the map and 32 symbols would reveal the location of a bomb.'),
      t('32個の記号は29種類で、英語の文字の26種類より多くなっています。どの記号も英字を表すなら、同じ英字に別の記号を使っていることになります。2回出てくる記号は3つだけで、数えても手がかりになりません。Z13と同じく、広く認められた解読結果はありません。爆弾も見つかっていません。','Its 32 symbols come in 29 kinds, more than the 26 letters of English. If every symbol stands for a letter, some letters must have more than one symbol. Only three appear twice, so counting gives no clues. Like Z13, it has no generally accepted solution. No bomb has ever been found.')]
  ];
  // How the case stands, from the research for the blog hub (FBI 2007, NBC 2021, UPI 2018). No suspect is named.
  // The number after Z is explained at the top of the window (dialog 'intro'), before the first name.
  return '<div class="casefile"><p>'+t('1968〜69年、米国カリフォルニア州北部で連続殺傷事件が起きました。逮捕・起訴された人はおらず、事件は今も未解決です。ゾディアックと名乗った人物が新聞社に送った暗号文を、順に見てみましょう。',
      'A series of attacks took place in Northern California in 1968–69. No one has been arrested or charged, and the case remains unsolved. A writer calling himself Zodiac sent four ciphers to newspapers.')+'</p>'+
    CaseNight.chronology(t)+
    '<p class="tagNote">'+t('下の4通の日付は投函日です。','Dates below show when each was mailed.')+'</p>'+
    docs.map(([date,id,title,post,solve],i)=>'<article><div class="fine">'+date+'</div><h3><b>'+id+'</b> '+title+'</h3>'+
      // Facts only: what the finale and the case files let the player find (the reading order, why Z13 and Z32 cannot
      // be checked) stays for those pages. The details below keep the history.
      // Z13 and Z32 name their count in the heading already (rA-R9), so their line says only how they stand.
      '<p>'+[t('記号は1紙に136個ずつです。投函の8日後、ハーデン夫妻の回答が新聞社に届きました。','Each newspaper got 136 symbols. Eight days after mailing, the Chronicle received the Hardens’ solution.'),
        t('記号は340個です。2020年に、3人のチームが読みました。','It has 340 symbols. A team of three read it in 2020.'),
        t('広く認められた解読結果は、今もありません。','No solution has been generally accepted.'),
        t('広く認められた解読結果は、今もありません。','No solution has been generally accepted.')][i]+'</p>'+
      '<details><summary>'+t('手紙と解読の経緯','Letter and solution history')+'</summary><p>'+post+'</p><p>'+solve+'</p></details></article>').join('')+
    '<p class="sources">'+t('出典　','Sources: ')+'<a href="https://www.history.com/articles/the-zodiac-ciphers-what-we-know" target="_blank" rel="noopener noreferrer">HISTORY ↗</a> <a href="https://www.sfchronicle.com/projects/zodiac-timeline/" target="_blank" rel="noopener noreferrer">Chronicle '+t('年表','Timeline')+' ↗</a> <a href="https://arxiv.org/abs/2403.17350" target="_blank" rel="noopener noreferrer">'+t('解読チームの論文','Solvers’ paper')+' ↗</a> <a href="https://www.sfchronicle.com/sf/article/zodiac-killer-18436725.php" target="_blank" rel="noopener noreferrer">S.F. Chronicle ↗</a> <a href="https://doranchak.github.io/misc-crypto-mysteries/zodiac-z32-cipher/" target="_blank" rel="noopener noreferrer">Z32 ↗</a></p></div>';
}
// History belongs to this open document only. No reading data or URL changes.
const archiveVisit=performance.timeOrigin;
let archiveOrigin=null,historyReturning=false,historyBlocked=false,archiveOpener=null;
const historySheets=new Set(['archive','timeline','options','intro','first']);
let dialogOpener='',closeFallback=0,statusFrame=0,statusTimer=0;
const leafPositions=new Map();
function saveLeafPosition(){
  const box=$('box');
  if(box.open&&(archiveOrigin||box.dataset.view==='timeline')){
    const expanded=Array.from(box.querySelectorAll('.timeSlip'),card=>card.dataset.wide==='true');
    leafPositions.set(box.dataset.view,{top:box.scrollTop,expanded});
  }
}
function archiveLevel(){
  const state=history.state;
  return state?.archiveVisit===archiveVisit?state.level:0;
}
function syncArchive(){
  if(historyReturning||historyBlocked)return;
  const view=$('box').open?$('box').dataset.view:'';
  const target=archiveOrigin&&view?2:historySheets.has(view)?1:0;
  try{
    const current=archiveLevel();
    if(current>target){
      historyReturning=true;
      history.go(target-current);
    }else if(current<target){
      leafPositions.delete(view);
      history.pushState({archiveVisit,level:target,view,opener:dialogOpener},'');
    }
  }catch{
    // Some local-file or embedded views cannot add same-document entries.
    historyReturning=false;historyBlocked=true;
  }
}
window.addEventListener('popstate',()=>{
  clearTimeout(closeFallback);closeFallback=0;
  if(historyReturning){
    historyReturning=false;
    syncArchive();
    return;
  }
  const box=$('box'),level=archiveLevel();
  if(!level){
    if(box.open&&historySheets.has(box.dataset.view)){
      saveLeafPosition();CaseArchive.leave();box.close();
    }
    return;
  }
  if(box.open&&archiveOrigin&&level===1){backToShelf();return}
  const view=history.state.view;
  const opener=archiveOpener?.getClientRects().length?archiveOpener:$('archive');
  if(!box.open&&level===1&&historySheets.has(view)){
    const source=$(history.state.opener);
    if(phase==='enter'||(view==='intro'&&phase==='cover')||
      (view==='first'&&(phase!=='cover'||saved.intro||saved.resumeCase))){
      syncArchive();return;
    }
    dialog(view,source?.getClientRects().length?source:view==='options'?$('topSettings'):opener,
      view==='archive'?CaseArchive.resumeShelf():[]);
  }
  if(level===2){
    if(!box.open){
      historyReturning=true;
      try{dialog('archive',opener,CaseArchive.resumeShelf())}finally{historyReturning=false}
    }
    if(box.dataset.view==='archive')dialog(view==='timeline'?'timeline':'intro');
  }
  if(view==='timeline'||view==='intro'){
    const place=leafPositions.get(view);
    if(view==='timeline'&&place)box.querySelectorAll('.timeTurn').forEach((button,i)=>{
      if(place.expanded[i])CaseNight.turnTime(button,true);
    });
    box.scrollTop=place?.top||0;
  }
});

function backToShelf(){
  if(!archiveOrigin)return;
  saveLeafPosition();
  const {top,trigger}=archiveOrigin;
  archiveOrigin=null;
  dialog('archive');
  const target=$(trigger);
  const restore=()=>{
    if(!target.isConnected||!$('box').open)return;
    target.focus({preventScroll:true});
    $('box').scrollTop=top;
  };
  const img=$('scan')?.querySelector('img');
  restore();
  if(img&&!img.complete)img.addEventListener('load',restore,{once:true});
}
function dialog(view,returnTo=null,shelf=[]){
  cancelChapter(view==='archive'?'archive':'dialog');
  interrupt();
  clearTimeout(idle);
  const box=$('box'),e=$('boxBody');
  // The window's status line says only what happens in this sheet (a key just added, CaseArchive).
  hushBox();
  const hasProgress=!!playerName||saved.intro||saved.resumeCase||saved.done.length||unreadable||failedMain||failedDesk;
  if(!box.open&&(view==='archive'||view==='timeline'))archiveOpener=returnTo||$('archive');
  if((view==='intro'||view==='timeline')&&box.open&&box.dataset.view==='archive'){
    archiveOrigin={top:box.scrollTop,item:$('catalogTop')?.querySelector('b')?.textContent,trigger:view==='timeline'?'timeline':'event'};
    CaseArchive.leave();
  }else archiveOrigin=null;
  $('timeline').hidden=view!=='archive';
  $('timeline').textContent=t('事件年表','Timeline');
  $('shelfBack').hidden=!archiveOrigin;
  const backLabel=archiveOrigin?.item===t('新聞・記事','News')?'← '+archiveOrigin.item:t('← 資料箱','← Archive');
  $('shelfBack').textContent=backLabel;
  $('shelfBack').title=archiveOrigin?.item?t(archiveOrigin.item+'に戻る','Return to '+archiveOrigin.item):'';
  $('shelfBack').setAttribute('aria-label',archiveOrigin?.item?$('shelfBack').title:backLabel);
  box.dataset.view=view;
  $('close').textContent=view==='first'?t('表紙へ ×','Title page ×'):'×';
  $('close').setAttribute('aria-label',view==='first'?t('表紙に戻る','Return to title page'):t('閉じる','Close'));
  let heading='',html='';
  if(view==='first'){
    heading=t('どこから始める？','Where to start?');
    const audioChoice=returnTo===$('light')?t('音あり','Sound on'):t('音なし','Sound off');
    html='<p class="welcomeChoice">'+audioChoice+t('を選びました。あとで切り替えられます。',' selected. You can change it later.')+'</p>'+
      playerField()+'<p class="welcomeMap'+(saved.showGuide?' guideLine':'')+'">'+(saved.showGuide?
        t('ぼくは使い魔のミジンコ。この机に召喚してくれてありがとう！　困ったらヒントを出すよ。章を変えるときは、画面の上に並ぶ、題名つきの封筒を押してね。','I’m Daphnia, your familiar. Thanks for summoning me! I’ll give you hints. To change chapters, pick an envelope at the top of the screen.') :
        t('別の章に移るには、画面の上に並ぶ、題名つきの封筒を押します。','To change chapters, choose a labeled envelope at the top of the screen.'))+'</p>'+
      // No number of letters (4.4, E11): beside "the four letters" of the case files it would read as the same kind.
      // Both ways of hiding a message are named, still to be seen through (見抜く), not made.
      '<button class="primary welcomePath" id="begin"><span><strong>'+t('練習から始める','Start with practice')+'</strong><small>'+
      t('創作の手紙で、文字の並べ方と、記号への置き換え方を、1つずつ見抜く練習をします。ここで身につけた見方で、最終章の本物の暗号を読みます。','Made-up letters let you practice, one step at a time, spotting how a message was rearranged and how its letters were replaced with symbols. In the finale, you use the same skills on the real cipher.')+'</small></span>'+icon('next')+'</button>'+
      '<button id="beginCase" class="welcomePath"><span><strong>'+t('事件編から読む','Start with the case files')+'</strong><small>'+
      t('事件の背景を知り、新聞社に届いた4通をたどります。','Explore the real case and the four letters sent to the press.')+'</small></span>'+icon('next')+'</button>';
  }else if(view==='intro'){
    // The window opens with tonight's order and ends with the tools, so it is named as the button under the desk.
    heading=t('事件の背景と遊び方','Background & guide');
    // Either start is fine (the cover offers both). The number after Z comes before the first name (M12, M13).
    // "投函" is glossed where it first appears, as in the case files. Same order as the case files, and the same
    // note on the clock as the first clock on the desk.
    html='<h3>'+t('今夜の順番','Tonight’s order')+'</h3><p>'+
      t('練習と事件編は、どちらから始めてもかまいません。最終章の前に練習をすませると、迷わずに進めます。',
        'You can start with either the practice letters or the case files. If you finish the practice letters before the finale, it will be easier to follow.')+'</p><p>'+
      t('事件編では、<span class="unbroken">4通</span>の暗号文を、投函した順（ポストに入れた順）に開きます。Zのあとの数字は、記号の数です。Z408なら、記号が<span class="unbroken">408個</span>並んでいます。<span class="unbroken">2通目</span>のZ340は中を見たら机の端に置き、Z13とZ32を読んだあとで戻ります。',
        'In the case files, you open the four ciphers in the order they were mailed. The number after Z is the number of symbols: Z408 has 408 of them. Look inside the second, Z340, then set it aside until you have read Z13 and Z32.')+'</p><p>'+
      t('机の時計は物語の中の時刻で、制限時間はありません。','The desk clock shows the time in the story. There is no time limit.')+'</p>'+historySheet()+
      // The tools, for a player who has not met them yet, by the way the screen is worked (M14): touch, or a mouse and keys.
      // The bar graph is for the letters with gaps (Practices 1 and 4, the finale); Practices 2 and 3 count symbols and
      // move a word slip (4.4).
      '<h3>'+t('机の道具','Tools on the desk')+'</h3><p>'+(coarse()?
        t('練習1・4と最終章では、くり返しの回数を表す棒グラフを使います。棒にふれるか、つまみや「−」「＋」で間隔を選ぶと、その間隔で試し読みができます。練習2・3では、記号ごとの回数を見て、語の札をつまみや「←」「→」で動かします。虫眼鏡は、矢印のボタンで1マスずつ動かせます。',
          'In Practices 1 and 4 and in the finale, a bar graph shows the repeats. Tap a bar, or use the slider or the − and + buttons, to try a reading at that gap. In Practices 2 and 3, you look at how often each symbol appears and move a word slip with the slider or the ← and → buttons. In the magnifier, the arrow buttons move one cell at a time.'):
        t('練習1・4と最終章では、くり返しの回数を表す棒グラフを使います。棒を押すか、つまみを左右キーで動かして間隔を選ぶと、その間隔で試し読みができます。練習2・3では、記号ごとの回数を見て、語の札をつまみと左右キーで動かします。虫眼鏡は、矢印キーで1マスずつ動かせます。',
          'In Practices 1 and 4 and in the finale, a bar graph shows the repeats. Click a bar, or move the slider with the arrow keys, to try a reading at that gap. In Practices 2 and 3, you look at how often each symbol appears and move a word slip with the slider and the arrow keys. In the magnifier, the arrow keys move one cell at a time.'))+'</p>';
  }else if(view==='notes'){
    // Named as the button that opens it at dawn (rA-R10), so the note there that points to it is found.
    heading=notesName();
    html='<p>'+t('紙面の左上を1番として横に数えます。下の2組はどちらも19マス離れています。','Count the cells across from the top left, starting at 1. Both pairs are 19 cells apart.')+'</p><p class="type">'+Ink.icon('k')+Ink.icon('.')+'&emsp;97 → 116&emsp; HAV<mark>IN</mark>G<br>'+Ink.icon('k')+Ink.icon('.')+'&emsp;10 → 29&emsp; PO<mark>IN</mark>T</p>'+
      '<p>'+t('読み順では15・16文字目と82・83文字目です。19マス離れた組でも、区画の端で折り返すところでは、英文で隣どうしになりません。','In reading order they are letters 15–16 and 82–83. Where the path wraps at the edge of a section, pairs 19 cells apart do not end up side by side.')+'</p>'+DeskClues.notes(t,brief());
  }else if(view==='timeline'){
    heading=t('事件年表','Case timeline');
    html=CaseNight.dateStrip(t,saved.showGuide)+CaseNight.chronology(t)+CaseNight.yearsStrip(t,saved.showGuide);
  }else if(view==='archive'){
    heading=t('資料箱','Archive');
  }else if(view==='breakdown'){
    const gap=breakdownGap();
    heading=t('くり返し'+counts[gap-1]+'回の内訳','How the '+counts[gap-1]+' repeats add up');
    html=repeatTable(gap);
  }else if(view==='key'){
    heading=stage===4?t('くり返しを数える','Counting repeats'):t('この手紙の対応表','This letter’s key');
    // Practices 2 and 3 (the key desk, the sender's note too): only the symbols whose letters were found, until the
    // letter is read, read aloud as KeyDesk says (R4-1). No gaps to count there.
    if(phase==='key')html=KeyDesk.keyList(keyState,t);
    // Practice 1's lessons: what a pair is, and what is counted of the pairs, in the two sentences of lesson 4
    // (repeatRule, the owner's wording of 12/21). Not the telegram's sender's note, which is no lesson (3.3).
    else if(lesson&&stage===4)html='<p>'+t('横に並ぶ2文字を1組とします。たとえば、SEAの中にはSEとEAの2組があります。真ん中のEをどちらにも使えます。','Two letters side by side make one pair. SEA has two pairs, SE and EA. The middle E belongs to both.')+'</p><p>'+
      repeatRule()+'</p>';
    // The pairs at the edges: first how counting goes on at the end of a row, and that the paper draws such a pair as two
    // lines where pairs are counted and as one slanted line where letters are read, with a figure of the two side by side
    // (the owner, 12/21: "その2本と斜めが同一であることを説明・イラストで追加"; here and in the note under the paper). Then
    // the pairs whose partner would fall off the paper (edgeNote).
    else if(stage===4)html='<p class="type">TH&emsp;HE&emsp;<mark>TH</mark>&emsp;<mark>TH</mark></p><p>'+t('最初のTHは初めて出ただけなので、2組目から数えます。この例では、くり返しは2回です。同じやり方ですべての組を数え、その合計が棒の高さになります。','The first TH is only its first appearance, so counting starts from the second. This example has two repeats. Count every pair the same way; the total is the bar height.')+'</p>'+
      '<h3>'+t('紙の端の組','Pairs at the edges')+'</h3><p>'+t('行の右端まで進んだら、次の行の左端から続けて数えます。<span class="unbroken">2本</span>で描いても斜めの<span class="unbroken">1本</span>で描いても、同じ組です。',
        'At the right end of a row, counting goes on from the left end of the next row. Drawn as two lines or as one slanted line, it is the same pair.')+'</p>'+
      Ink.edgeFigure(safe(t('行の右端から出る線と、次の行の左端から入る線の2本が、同じ2文字を結ぶ斜めの1本と等しいことを示す図。',
        'Diagram: a pair drawn as two lines, one leaving the right edge of a row and one entering at the left edge of the next row, equals the same pair drawn as one slanted line.')))+
      '<p>'+edgeNote()+'</p>';
    else{
      // Read aloud, each entry gives its symbol's transcription ID, so one line before the list says so (R4-1, the
      // owner's decision of 2026-12-20 noon): the solvers' transcription in the finale, the characters used to copy the
      // symbols out in the telegram (some look like the shapes, so "may differ").
      const how='<p class="sr">'+(stage===6?t('記号は解読チームの転写の文字で読みます（画面の形とは違います）。','Symbols are read by the characters the solvers used to transcribe them (these differ from the shapes on screen).'):
        t('記号は、書き写しに使う英字や数字で読みます（画面の形と違うこともあります）。','Symbols are read by the letters and numbers used to copy them out (these may differ from the shapes on screen).'))+'</p>';
      const list=keys=>how+'<div class="keys">'+keys.map(([k,v])=>'<span>'+Ink.icon(k)+'<span class="sr">'+safe(k)+'</span> → '+v+'</span>').join('')+'</div>';
      const {key}=paper(),example=t('たとえば、'+nameSign('点の記号','.','も')+'、'+nameSign('上半分をぬった丸の記号','2','も')+'、Eを表します。','For example, '+nameSign('the dot symbol ','.')+' and the circle with its top half '+nameSign('filled ','2')+' both stand for E.');
      // The two Y-like chips are named by their long stroke when read aloud (Ink draws Y with it from top right to
      // bottom left, y the other way); their IDs would both sound like "Y".
      if(stage===6)html='<p>'+t('解読チームから借りた対応表です。たとえば、Yに似た2つの記号は線の傾きが違い、<span class="chipWord">'+signChip('Y','長い線が右上から左下へのびる記号')+'はN、</span><span class="chipWord">'+signChip('y','長い線が左上から右下へのびる記号')+'はI</span>を表します。',
        'The key borrowed from the solvers. For example, the two Y-like symbols slant differently: <span class="chipWord">'+signChip('Y','the one whose long stroke runs from top right to bottom left')+' stands for N</span> and <span class="chipWord">'+signChip('y','the one whose long stroke runs from top left to bottom right')+' for I.</span>')+'</p>'+list(Object.entries(key));
      // The telegram (3.3, E1). A player who has not met homophonic substitution sees only the symbols opened with the ?
      // so far, until all the letters are shown (keyShown), the sender's note included: the full key would answer the
      // guess on the second P. The example (two symbols for E) waits as well.
      else if(!metHomophones()&&!keyShown){
        const opened=seenSigns.map(s=>[s,key[s]]);
        html='<p>'+t('この電信の対応表は、試し読みの「？」を押すと、開けた記号の分だけここに出ます。','This telegram’s key appears here, one symbol at a time, as you select the ?s in the trial reading.')+'</p>'+(opened.length?list(opened):'');
      }else html='<p>'+(fromP3()?t('<span class="unbroken">練習3</span>で作った対応表です。','The key you built in Practice 3. '):t('この電信の対応表です。','This telegram’s key. '))+example+'</p>'+list(Object.entries(key));
    }
    if(phase!=='key'&&!lesson&&(!blind||phase!=='find'))html+='<h3>'+t('間隔ごとのくり返しの回数','Repeats by gap')+'</h3><div class="freq">'+counts.map((n,i)=>'<span>'+ (i+1)+' → '+n+'</span>').join('')+'</div>';
  }else {
    heading=phase==='cover'?t('記録と保存先','Saved progress'):t('設定と記録','Settings & progress');
    // The three speeds are mutually exclusive.
    const paceRow='<div class="paceRow" role="group" aria-labelledby="paceLabel"><span id="paceLabel">'+t('再生の速さ','Playback speed')+'</span><div class="turnOptions">'+
      [['slow',t('ゆっくり','Slow')],['normal',t('ふつう','Normal')],['fast',t('はやい','Fast')]].map(([v,label])=>'<button type="button" data-pace="'+v+'" aria-pressed="false">'+label+'</button>').join('')+'</div></div>';
    // The summary setting, shared with the case files and the finale. Its note says where it applies and what
    // stays as it is (the same as the box before the case letters), without naming the letters before the case files.
    const briefRow='<div class="briefPref"><button id="optionBrief" aria-describedby="briefPrefNote"></button><small id="briefPrefNote">'+
      // First, what the full text (the default) shows in the first case letter, so the choice is made knowing it (H13,
      // the owner's decision of 12/20: one sentence; not a summary, so it may say 殺す). The same words as before the
      // case letters (story.js). The summary also covers the KILL strip at the end of the guess ("など"), and the
      // finale's English up to letter 91 (it replaces only the parts about death and violence). The scans' line says
      // は, not も (K14). A number keeps its unit (1通目) on one line.
      t('全文にすると、事件編の<span class="unbroken">1通目</span>では、人を殺すのが楽しいと書いた英文をそのまま読みます。この設定にすると、<span class="unbroken">1通目</span>と最終章で、死や暴力に触れる文の代わりに要旨を出します。ただし、<span class="unbroken">1通目</span>では、語を当てはめる場面などでKILL（殺す）の語を使います。<span class="unbroken">3通目</span>と<span class="unbroken">4通目</span>の原紙の写真は、この設定でもそのまま表示します。',
        'With the full text, you read the first case letter as written, including where the writer says that killing people is fun. With this setting, the first case letter and the finale show a summary in place of the parts about death and violence. In the first letter, the word KILL is still used, for example where you fit words. Even with this setting, the scans of the third and fourth letters appear unchanged.')+'</small></div>';
    html='<div class="preferences">'+playerField()+'<button id="optionSound"></button><button id="optionMotion" aria-describedby="optionNotice"></button>'+paceRow+'<button id="creature"></button>'+briefRow+'</div>'+
      '<p id="optionNotice" role="status"></p><h3>'+t('記録について','Your progress')+'</h3><p>'+
      (storeOK?
      t('記録はこのブラウザーに自動保存します。事件編は最後に見た場面から再開できます。','Progress is saved in this browser only. The case reopens at the last scene you saw.'):t('ブラウザーに保存できないため、次回は続きから再開できません。','This browser cannot save your progress for next time.'))+'</p>'+
      '<details class="storageDetails"><summary>'+t('何が保存される？','What gets saved?')+'</summary>'+
        (storeOK?'<p>'+t('入力した名前、再生の速さ、進み具合、番号付きヒントの履歴、再生で表示した場面、試した数値、資料箱に入れた対応表を記録します。ほかの端末には引き継がれません。','Your optional name, playback speed, progress, numbered hints, scenes shown during playback, numbers tried and the keys added to the archive stay on this device.')+'</p>':'')+
        '<p>'+t('開いた手紙、開始日と机にいた時間もこのブラウザーに記録します。資料箱で選んだ資料と部はタブを閉じるまで、拡大位置は再読み込みまで残ります。','Letters opened, the start date and time at the desk stay in this browser. The archive remembers the item and part until you close this tab. Zoom positions reset on reload.')+'</p></details>'+
      (finaleComplete()?'<button id="review">'+t('解読の記録','Your record')+'</button>':'')+
      (hasProgress&&storeOK?'<p id="switchNote" role="status"></p>':'')+
      (hasProgress||failedShelf||CaseArchive.hasHistory()?'<button id="reset">'+(hasProgress?t('記録を消して最初から','Erase progress and start over'):t('資料箱の閲覧位置を消す','Clear archive position'))+'</button>':
        '<p>'+t('まだ記録はありません。','No progress saved yet.')+'</p>');
  }
  $('boxTitle').textContent=heading;e.innerHTML=html;e.scrollTop=0;
  // The notes of the counting windows keep a number with its unit too (1組, 0回 and 1回 split there at some widths), in
  // their paragraphs only, as the background window below does.
  if(view==='breakdown'||view==='key')e.querySelectorAll(':scope > p').forEach(el=>keepUnits(el));
  // The finale's notes at dawn (V2-02: 19｜マス, 1｜行目, 82・83文字｜目 split there): the paragraphs, the figures' titles
  // and captions. The strips of symbols are figures of their own.
  if(view==='notes')e.querySelectorAll(':scope > p, .clueNote > strong, .clueNote figcaption').forEach(el=>keepUnits(el));
  // The timeline's cards (V2-02: 2｜日短くなった): their headings, notes, readouts and the familiar's words, in the boxes
  // that hold text (the rows of dates are flex boxes, where a wrapped number would stand apart; the list of letters and
  // news styles every span in it as a tag).
  if(view==='timeline')e.querySelectorAll('.timeSlip h3, .timeNote, .timeVoice > span, .timeReadout > div').forEach(el=>keepUnits(el));
  if(view==='breakdown')stepPairs(breakdownGap());
  if(view==='intro'){
    // A number keeps its unit on one line (V4-5: 投函の8｜日後, 横17｜列), in the paragraphs only: the timeline's rows are
    // flex and grid boxes, where a wrapped number would become an item of its own.
    e.querySelectorAll(':scope > p, .casefile > p, .casefile article p').forEach(el=>keepUnits(el));
    e.querySelectorAll('a[target="_blank"]:not([aria-label])').forEach(a=>{
      a.title=t('新しいタブで開く','Opens in a new tab');
      a.setAttribute('aria-label',a.textContent.replace(' ↗','').replaceAll(' · ',', ')+t('、',', ')+a.title);
    });
  }
  if(view==='first'||view==='options')bindPlayerField();
  if(view==='first'){
    box.append($('begin'),$('beginCase'));
    // The two ways in say what they lead to in a small line under their names (V2-02's check: 4｜通 split there).
    box.querySelectorAll('.welcomePath small, .welcomeMap').forEach(el=>keepUnits(el));
    const on=returnTo===$('light');
    function begin(caseFirst){
      if($('playerName')?.getAttribute('aria-invalid')==='true'){$('playerName').focus();return}
      box.close();lightDesk(on,caseFirst);
    }
    $('begin').onclick=()=>begin(false);
    $('beginCase').onclick=()=>begin(true);
  }
  if(view==='archive'){
    CaseArchive.show(t,e,...shelf);
  }
  if(view==='options'){
    const creature=$('creature');
    box.classList.toggle('storageOnly',phase==='cover');
    function switchNote(){
      const note=$('switchNote');
      if(!note)return;
      note.classList.toggle('guideLine',saved.showGuide);
      if(!storeOK){
        note.hidden=true;
        return;
      }
      note.textContent=phase==='cover'?
        (saved.showGuide?t('表紙で再開を選んでね。別の封筒に移っても、記録は残るよ。','Resume from the title page. It’s safe to open another envelope.') :
          t('再開後に封筒で章を変えられます。記録は残ります。','Resume from the title page to change chapters without losing progress.')):
        (saved.showGuide?t('ひと休みする？　表紙に戻っても、記録は残るよ。','Taking a break? You can return to the title page without losing progress.') :
          t('表紙に戻っても記録は残ります。','Returning to the title page keeps your progress.'));
    }
    syncPreferences();storageNotice();switchNote();
    $('optionSound').onclick=$('sound').onclick;
    $('optionMotion').onclick=$('motion').onclick;
    e.querySelectorAll('[data-pace]').forEach(b=>b.onclick=()=>setPace(b.dataset.pace));
    creature.onclick=()=>{
      saved.showGuide=!saved.showGuide;optionalDesk('chapter',()=>deskChapter?.configure(chapterSettings()));save();syncPreferences();switchNote();scheduleDesk();
      if(phase==='case')renderCase(false);
      // The key desk draws the guide with its steps (ctx.guide), on the same paper.
      else if(phase==='key'&&!lesson){const v=snapshot();keyDesk();restorePanels(v)}
      else if(phase==='recap'){
        const voice=$('memory').querySelector('.mailYears .timeVoice');
        if(voice)voice.outerHTML=CaseNight.dawnReflection(t,saved.showGuide);
      }
      else if(phase==='post'){
        if($('postHelp'))$('postHelp').innerHTML=PostDesk.hintLabel(t,saved.showGuide);
      }
      else{renderHelper();showHint();memoGuide()}
    };
    // The page under the sheet follows at once: the case scene, the boxes on the finale's pages, or the reading,
    // which is drawn again so that nothing past letter 91 stays on screen in the summary setting.
    $('optionBrief').onclick=()=>{
      setSummary(saved.brief!==true);syncPreferences();play('tick',.6);
      applyBrief();
    };
    if($('review'))$('review').onclick=()=>{box.close();recap()};
    if($('reset'))$('reset').onclick=()=>{
      $('reset').hidden=true;
      e.insertAdjacentHTML('beforeend','<div id="resetPanel"><p>'+(!hasProgress?
        t('資料箱の閲覧位置を消します。音や動きなどの設定は残ります。','Clear the archive position? Your settings will stay the same.'):
        t('入力した名前、練習と事件編の進み具合、解読済みの印、番号付きヒントの履歴、再生で表示した場面、試した数値、資料箱に入れた対応表、資料箱の閲覧位置、開いた手紙と日付・滞在時間の記録を消します。設定は残ります。消した記録は元に戻せません。','Erase your name, practice and case progress, solved marks, numbered hint history, scenes shown during playback, numbers tried, archived keys, archive positions, letters opened, dates and time at the desk? Your settings stay. This cannot be undone.'))+'</p><div class="actions"><button id="keepRecord">'+t('キャンセル','Cancel')+'</button><button id="eraseRecord">'+(hasProgress?t('記録を消す','Erase progress'):t('位置を消す','Clear position'))+'</button></div></div>');
      $('keepRecord').onclick=()=>{$('resetPanel').remove();$('reset').hidden=false;$('reset').focus()};
      // A narrow viewport can put the confirm button under the previous pointer.
      const erase=$('eraseRecord');
      erase.disabled=true;
      setTimeout(()=>{if(erase.isConnected)erase.disabled=false},750);
      erase.onclick=event=>{
        if(erase.disabled||event.detail>1)return;
        removeKeepsake();
        failedShelf=!CaseArchive.resetShelf();
        if(hasProgress){
          const cleared={...saved,done:[],posts:[],intro:false,taught:false,telegramOpened:false,memoRead:[],
            hiddenRuns:{},cardModes:{},shownScenes:{},latest:{},trials:{},hits:{},fixHints:{},caseHints:{},keyHints:{},stage:4,
            resumeCase:false,caseProgress:0,stamps:0,filedKeys:0,caseView:CaseNight.restore(),
            generation:Date.now().toString(36)+'-'+Math.random().toString(36).slice(2)};
          storeOK=writeProgress(cleared,true);
          failedMain=!storeOK;
          if(failedMain){box.close();returnToCover();return}
          syncName('');
          failedDesk=!clearDesk();
          saved=cleared;caseView=saved.caseView;keyState=null;
          deskRecord=createDeskRecord();
        }
        // The guesses of Practices 1 and 4, the finale's first question and its fixes are not saved, so clear them here
        // too: the next player makes their own.
        thGuess=pairGuess=acrossGuess=rowGuess=null;fixes=freshFixes();heights={open:false,h:9};CaseNight.reset();
        leafPositions.clear();coverPlace=null;
        box.close();returnToCover();
      };
      $('keepRecord').focus();
      $('resetPanel').scrollIntoView({block:'nearest'});
    };
  }
  if(!box.open){
    // Pointer activation in WebKit does not always focus the invoking button.
    const opener={options:'settings',archive:'archive',key:'inspect',breakdown:lesson?'lessonDetail':'breakdown',notes:'exception',intro:'how',first:'paperTitle'}[view];
    const source=returnTo||$(opener);
    dialogOpener=source?.id||'';
    source?.focus({preventScroll:true});
    box.showModal();deskBlock('box',true);
  }
  box.scrollTop=0;
  const firstChoice=view==='first'&&$('begin').getBoundingClientRect().bottom<=box.getBoundingClientRect().bottom;
  $(archiveOrigin?'shelfBack':firstChoice?'begin':'close').focus({preventScroll:true});
  if(historySheets.has(view))syncArchive();
  optionalDesk('guide',()=>refreshCompanion());
  // A key arriving in the box (CaseArchive 'arrive'): a sheet laid in, in place of the window's own sound, not both; not
  // while the dawn breaks, whose sound comes first (R07).
  if(view==='archive'&&shelf[2]==='arrive'&&!dawning())play('page',.6);
  else if(view!=='first')play('paper',.45);
}

function pause(event){
  if(phase!=='read')return;
  clearTimeout(timer);paused=!paused;
  deskBlock('manual',paused&&event?.type==='click');
  playLabel();
  if(!paused)waitAt=-1;
  if(!paused&&lifted){
    lifted=false;
    if(innerWidth<770){
      if(stage!==6)$('deck').scrollIntoView({block:'start',behavior:calm()?'instant':'smooth'});
      else if(liftRoom()<0)scrollBy({top:liftRoom(),behavior:'instant'});
    }
  }
  if(!paused)tickLater(64);else Foley.stop();
}
$('helper').onclick=()=>{
  setHint(hint?0:1);
  if(hint)$('nextHint').focus({preventScroll:true});
};
$('inspect').onclick=()=>dialog('key');
$('zoom').onclick=()=>{pick(focus===null?0:null);if(focus!==null)$('lens').querySelector('[aria-pressed=true]').focus({preventScroll:true})};
$('lens').onkeydown=e=>{
  const {cols, sheet}=paper();
  const by={ArrowLeft:-1,ArrowRight:1,ArrowUp:-cols,ArrowDown:cols}[e.key];
  if(!by)return;
  e.preventDefault();
  const dest=focus+by;
  if(dest>=0&&dest<sheet.length){pick(dest);$('lens').querySelector('[aria-pressed=true]').focus({preventScroll:true})}
};
// − and + keep their place on screen (H3): what a choice rewrites above them (the goal line, the legend, the breakdown,
// the line over the paper) must not move them, or a second press lands on a bar. Chromium keeps them by scroll
// anchoring, WebKit does not, so the page moves back by what the button moved. The goal line also keeps a fixed height
// (table.css).
function stepGap(by,btn){chooseInPlace(p+by,btn)}
// Keep the hit area under the pointer as the notes above the chart appear or collapse.
function chooseInPlace(value,btn){
  const before=btn.getBoundingClientRect().top;
  choose(value);
  if(!btn.isConnected||!btn.getClientRects().length)return;
  const moved=btn.getBoundingClientRect().top-before;
  if(Math.abs(moved)>=1)window.scrollBy({top:moved,behavior:'instant'});
}
$('less').onclick=()=>stepGap(-1,$('less'));$('more').onclick=()=>stepGap(1,$('more'));
// keys: a gap is being previewed from the keyboard or from assistive technology (assist), and is chosen after a rest.
let pointer=false,keys=false,assist=false;
const range=$('range');
// Use the same handle geometry in WebKit and Chromium while keeping the native
// range for keyboard and assistive technology. A drag previews; release commits.
function slide(e){
  const box=range.getBoundingClientRect();
  const offset=(e.clientX-box.left-15)/(box.width-30);
  const value=Math.min(30,Math.max(1,1+Math.round(offset*29)));
  if(value!==p){attempted=false;preview(value);play('tick',.72)}
}
range.onpointerdown=e=>{
  if(e.button!==0||!e.isPrimary)return;
  e.preventDefault();range.focus({preventScroll:true});
  pointer=true;range.setPointerCapture?.(e.pointerId);slide(e);
};
range.onpointermove=e=>{if(pointer&&e.isPrimary)slide(e)};
range.oninput=()=>{
  if(phase!=='find')return;
  attempted=false;preview(+range.value);play('tick',.72);
};
// A change with no key and no pointer before it comes from assistive technology (a swipe on a screen reader's
// slider): it previews like an arrow key, and is chosen after the same short rest, with Enter or on leaving. Each such
// change starts the rest again (V4-6), so the gaps passed on the way are not tried.
range.onchange=()=>{
  if(pointer||(keys&&!assist))return;
  if(phase!=='find'||lesson)return;
  keys=assist=true;clearTimeout(keyRest);keyRest=setTimeout(settleKeys,600);
};
range.onpointerup=e=>{if(pointer&&e.isPrimary){slide(e);pointer=false;choose(p)}};
range.onpointercancel=()=>{pointer=false};
// Arrow keys move the preview only, as a drag does. The gap is chosen (a trial, a card) with Enter, on leaving the
// slider, or after a short rest on one gap, so the gaps passed on the way are not tried.
let keyRest=0;
function settleKeys(){
  clearTimeout(keyRest);keyRest=0;
  if(!keys)return;
  keys=assist=false;
  if(phase==='find'&&!lesson)choose(+range.value);
}
range.onkeydown=e=>{
  assist=false;
  if(/^(Arrow|Home|End|Page)/.test(e.key)){keys=true;clearTimeout(keyRest);keyRest=0}
  else if(e.key==='Enter'){keys=true;settleKeys()}
};
range.onkeyup=e=>{if(keys&&/^(Arrow|Home|End|Page)/.test(e.key)){clearTimeout(keyRest);keyRest=setTimeout(settleKeys,600)}};
range.onblur=()=>{settleKeys();pointer=false};
// A press elsewhere right after the arrow keys (before the rest) belongs to what was pressed: a bar, − or +, a card
// or a button keeps its own action, and the gap only passed on the slider is not tried on the way (leaving the
// slider would choose it first, M10). The preview stays on screen until something is chosen.
document.addEventListener('pointerdown',e=>{
  if(keys&&e.target!==range){keys=assist=false;clearTimeout(keyRest);keyRest=0}
},true);
$('pause').onclick=pause;
$('skip').onclick=ev=>{
  // On a phone, End can move right under the finger that tapped Continue.
  // Ignore the follow-up tap at that spot only while still waiting at zero.
  if(step===0&&repeatsSpot(ev,readClick))return;
  finish();
};
$('step').onclick=()=>{if(!paused)pause();advance(true)};
$('topSettings').onclick=()=>dialog('options',$('topSettings'));
$('archive').onclick=()=>dialog('archive');
$('timeline').onclick=()=>dialog('timeline');
document.addEventListener('click',event=>{
  const button=event.target.closest('button.timeTurn');
  if(!button)return;
  CaseNight.turnTime(button);
  play('paper',.32);
});
$('shelfBack').onclick=backToShelf;
function closeDialog(){
  const box=$('box');
  if(!box.open||closeFallback)return;
  saveLeafPosition();CaseArchive.leave();
  // Let popstate dismiss a tracked sheet. Closing first can abort an immediate reload.
  const depth=archiveLevel();
  if(!historyBlocked&&!historyReturning&&depth&&historySheets.has(box.dataset.view)){
    try{
      history.go(-depth);
      closeFallback=setTimeout(()=>{
        closeFallback=0;
        if(box.open){historyBlocked=true;box.close()}
      },850);
      return;
    }catch{historyBlocked=true}
  }
  box.close();
}
$('close').onclick=closeDialog;
// Escape always closes, like ×. Going back one sheet stays with "← Archive" and the browser's Back.
$('box').oncancel=event=>{
  event.preventDefault();
  closeDialog();
};
$('boxBody').addEventListener('click',ev=>{if(ev.target.closest('#event'))dialog('intro')});
$('box').onclose=()=>{
  const box=$('box');
  if(box.open)return;
  deskBlock('box',false);scheduleDesk();
  clearTimeout(closeFallback);closeFallback=0;
  $('begin')?.remove();$('beginCase')?.remove();$('boxBody').replaceChildren();
  // The native dialog cannot restore a button that a preference update replaced.
  const source=$(dialogOpener);
  if((document.activeElement===body||box.contains(document.activeElement))&&source?.getClientRects().length){
    source.focus({preventScroll:true});
    const rect=source.getBoundingClientRect();
    if(rect.top<0||rect.bottom>innerHeight)source.scrollIntoView({block:'nearest'});
  }
  if(historySheets.has(box.dataset.view))syncArchive();
  dialogOpener='';
  archiveOrigin=null;CaseArchive.leave();
  // A key's New tag and its line end with the window (R01).
  CaseArchive.closed();hushBox();
  box.classList.remove('storageOnly');
  delete box.dataset.view;
  if(phase!=='enter'&&phase!=='cover')waitForHint();
};
$('lang').onclick=()=>{
  if(phase==='enter')return;
  const v=snapshot();
  leaveMessage();
  saved.lang=t('en','ja');save();
  if(linkedLanguage==='ja'||linkedLanguage==='en'){
    const url=new URL(location.href);
    url.searchParams.set('lang',saved.lang);
    try{history.replaceState(history.state,'',url)}catch{/* Some file: pages disallow replaceState. */}
  }
  if(phase==='cover')cover();else if(phase==='case')renderCase(false);else if(phase==='recap')recap();else if(phase==='post')renderPost(false);else renderDesk();
  restorePanels(v);
};
$('motion').onclick=()=>{
  if(motionPref.matches){storageNotice();$('notice').textContent+=($('notice').textContent?' ':'')+motionNote();return}
  saved.calm=!saved.calm;controls();save();
  // Motion off stops a running replay; Play then waits with its frame and line (H2).
  if(calm())interrupt();
  if(phase==='find'&&!lesson)preview(p);
};
motionPref.addEventListener('change',()=>{controls();if(calm())interrupt();if(phase==='find'&&!lesson)preview(p)});
$('sound').onclick=()=>{sound(!Foley.enabled);if(Foley.enabled)play('click')};
// Leaving the tab stops a running replay the same way (H2): back on the tab, Play waits with its frame and line.
document.addEventListener('visibilitychange',()=>{
  if(document.hidden)interrupt();
  waitForHint();
});
for(let j=0;j<32;j++){
  const d=document.createElement('i');
  d.style.cssText='left:'+(j*43%100)+'%;top:'+(j*37%92)+'%;animation-delay:-'+(j*2.76)+'s;animation-duration:'+(11+j%7)+'s';
  $('dust').appendChild(d);
}
// The archive's status line, in the window so that it is heard while the window is open (2.3): the line about a key
// just added. Out of the window's body, which each sheet replaces.
$('box').querySelector('.dialog-title').insertAdjacentHTML('afterend','<p id="boxStatus" class="sr" role="status" aria-atomic="true"></p>');
// The line is said once (V4-3): emptied a few seconds after it is set, so the window read from the top later has it
// only in the visible line on the key's page; and emptied at once on another page of the box, where that line is not.
// statusFrame: the frame that sets it; statusTimer: the clock that empties it (declared with dialogOpener).
function hushBox(){
  cancelAnimationFrame(statusFrame);clearTimeout(statusTimer);statusFrame=statusTimer=0;
  $('boxStatus').textContent='';
}
// What the archive needs from the desk for the keys of the solved letters (CaseArchive.connect).
CaseArchive.connect({
  filed:i=>!!(saved.filedKeys&1<<i),ready:keyReady,file:fileKey,
  brief:()=>saved.brief===true,
  // The summary switch on a key's Solution tab: the one setting, with the page under the window, as in Settings.
  setBrief:on=>{setSummary(on);syncPreferences();applyBrief()},
  result:keyResult,calm,dawning,play,
  // The practices solved, in play order [Practice 1, 2, 3, 4], as the case files get them (renderCase): the How-it-was-
  // solved tab names the practice where a method was met (V1-4).
  lessons:()=>PRACTICES.map(hasDone),
  // After the window has opened (next frame), so the line is heard after the window's name.
  say:text=>{
    hushBox();
    statusFrame=requestAnimationFrame(()=>{
      statusFrame=0;
      if(!$('box').open)return;
      $('boxStatus').textContent=text;
      statusTimer=setTimeout(hushBox,7000);
    });
  },
  // Another page of the box: the line of a key just added is not about it.
  hush:hushBox,
  keepUnits,box:icon('box')
});
// A reload displays the cover, not the scroll position from the previous screen.
if('scrollRestoration' in history)history.scrollRestoration='manual';
if(saved.intro&&!saved.resumeCase)openedPractices.add(saved.stage);
deskRecord=createDeskRecord();
optionalDesk('guide',bindCompanion);
deskChapter=optionalDesk('chapter',()=>globalThis.DeskChapterEnd?.create?.({
  ...chapterSettings(),companion:deskGuide?.companion,
  busy:()=>phase==='read'||!!document.querySelector('#deskEnding[open]')
}));
// A fresh input always wins. The click's own completion comes after this capture phase.
for(const name of ['pointerdown','keydown','input','wheel']){
  document.addEventListener(name,()=>cancelChapter('text'),{capture:true,passive:true});
}
cover();
})();

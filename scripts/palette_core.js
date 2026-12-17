// --- Exact OKLCH <-> sRGB & WCAG Calibration (mirrors scripts/palette_engine.py) ---
const s2l = c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4;
const l2s = c => { c = Math.max(0, Math.min(1, c)); return c <= .0031308 ? 12.92 * c : 1.055 * (c ** (1 / 2.4)) - .055; };
const hex2rgb = h => { const s = h.replace('#',''); return [0,2,4].map(i => parseInt(s.slice(i,i+2),16)/255); };
const rgb2hex = (r,g,b) => '#' + [r,g,b].map(v => Math.max(0,Math.min(255,Math.round(v*255))).toString(16).padStart(2,'0')).join('').toUpperCase();

function rgb2oklch(r,g,b){
  const lr=s2l(r), lg=s2l(g), lb=s2l(b);
  const l = Math.cbrt(Math.max(0, .4122214708*lr + .5363325363*lg + .0514459929*lb));
  const m = Math.cbrt(Math.max(0, .2119034982*lr + .6806995451*lg + .1073969566*lb));
  const s = Math.cbrt(Math.max(0, .0883024619*lr + .2817188376*lg + .6299787005*lb));
  const L = .2104542553*l + .7936177850*m - .0040720468*s;
  const a = 1.9779984951*l - 2.4285922050*m + .4505937099*s;
  const bk = .0259040371*l + .7827717662*m - .8086757660*s;
  const C = Math.hypot(a, bk);
  const H = C > 1e-6 ? ((Math.atan2(bk, a) * 180 / Math.PI) + 360) % 360 : 0;
  return [L, C, H];
}
function oklchLinear(L,C,H){
  const rad = (H % 360) * Math.PI / 180, a = C * Math.cos(rad), b = C * Math.sin(rad);
  const l = (L + .3963377774*a + .2158037573*b) ** 3;
  const m = (L - .1055613458*a - .0638541728*b) ** 3;
  const s = (L - .0894841775*a - 1.2914855480*b) ** 3;
  return [4.0767416621*l - 3.3077115913*m + .2309699292*s, -1.2684380046*l + 2.6097574011*m - .3413193965*s, -.0041960863*l - .7034186147*m + 1.7076147010*s];
}
const inGamut = ([r,g,b]) => r>=-1e-5 && r<=1+1e-5 && g>=-1e-5 && g<=1+1e-5 && b>=-1e-5 && b<=1+1e-5;
function oklch2hex(L,C,H){
  L = Math.max(0, Math.min(1, L));
  if(L<=.001) return '#000000'; if(L>=.999) return '#FFFFFF';
  H = ((H % 360) + 360) % 360;
  let rgb = oklchLinear(L,C,H);
  if(!inGamut(rgb)){
    let lo=0, hi=C;
    for(let i=0;i<24;i++){ const mid=.5*(lo+hi); if(inGamut(oklchLinear(L,mid,H))) lo=mid; else hi=mid; }
    rgb = oklchLinear(L,lo,H);
  }
  return rgb2hex(l2s(rgb[0]), l2s(rgb[1]), l2s(rgb[2]));
}
const lum = h => { const [r,g,b]=hex2rgb(h); return .2126*s2l(r)+.7152*s2l(g)+.0722*s2l(b); };
const contrast = (a,b) => { const la=lum(a), lb=lum(b); return (Math.max(la,lb)+.05)/(Math.min(la,lb)+.05); };
const hDiff = (a,b) => ((b - a + 540) % 360) - 180;

function calibrate(L0, C, H, surfs, minR, darkInk){
  const target = minR + .06;
  const ok = col => surfs.every(s => contrast(col, s) >= target);
  let c0 = oklch2hex(L0, C, H);
  if(ok(c0)) return c0;
  if(darkInk){
    let lo=.02, hi=Math.max(.02, L0), best=oklch2hex(lo,C,H);
    for(let i=0;i<22;i++){ const mid=.5*(lo+hi), col=oklch2hex(mid,C,H); if(ok(col)){best=col;lo=mid;}else hi=mid; }
    return best;
  } else {
    let lo=Math.min(.98, L0), hi=.985, best=oklch2hex(hi,C,H);
    for(let i=0;i<22;i++){ const mid=.5*(lo+hi), col=oklch2hex(mid,C,H); if(ok(col)){best=col;hi=mid;}else lo=mid; }
    return best;
  }
}

function extraSeriesHues(...anchors) {
  const extra = [];
  for (let i = 0; i < 3; i++) {
    anchors.sort((a, b) => a - b);
    const gaps = anchors.map((hue, index) => {
      const end = anchors[index + 1] ?? anchors[0] + 360;
      return Math.round((end - hue) * 1e8) / 1e8;
    });
    const largest = gaps.indexOf(Math.max(...gaps));
    const hue = (anchors[largest] + gaps[largest] / 2) % 360;
    extra.push(hue);
    anchors.push(hue);
  }
  return extra;
}

// Decorative colours have independent lightness. Mirrors palette_engine.FILL_TONES.
const fillTones = {mist:[.945,.042],pastel:[.865,.078],sun:[.79,.155],mid:[.645,.106],deep:[.415,.080]};
const toneNames = {mist:'淺霧',pastel:'粉彩',sun:'明亮',mid:'中調',deep:'深色'};
function deriveFills(hue,partner,tonal,crisp){
  return Object.fromEntries(Object.entries(fillTones).map(([key,[L,C]])=>{
    const c=C*(crisp?1.18:1);
    const fill=oklch2hex(L,c*(tonal?.38:1),hue);
    const accent=oklch2hex(Math.max(.46,L-.105),c*1.15,partner);
    const ink=contrast(fill,'#151513')>=contrast(fill,'#FFFFFF')?'#151513':'#FFFFFF';
    return [key,{fill,accent,ink,contrast:+contrast(fill,ink).toFixed(2)}];
  }));
}
function toneGrid(container,pick){
  for(const [key,[L,C]] of Object.entries(fillTones)){
    const name=document.createElement('span');
    name.textContent=toneNames[key];container.append(name);
    for(let h=20; h<360; h+=30){
      const hex=oklch2hex(L,C,h), b=document.createElement('button');
      b.style.backgroundColor=hex;
      b.title=toneNames[key]+' '+hex;b.setAttribute('aria-label',b.title);
      b.onclick=()=>pick(hex,key);container.append(b);
    }
  }
}

function derivePalette(st){
  const pH = ((st.hue % 360) + 360) % 360;
  let accH, thirdH, relText;
  if(st.relation === 'complement'){
    accH = st.accentOverride ?? ((pH + 180) % 360);
    thirdH = (pH + 55) % 360;
    relText = `冷暖互補（${Math.round(pH)}° ↔ ${Math.round(accH)}°）`;
  } else if(st.relation === 'adjacent'){
    const d = (pH >= 75 && pH <= 185) ? -46 : 46;
    accH = st.accentOverride ?? ((pH + d + 360) % 360);
    thirdH = (pH + 180) % 360;
    relText = `鄰近色溫微差（${Math.round(pH)}° × ${Math.round(accH)}°）`;
  } else if(st.relation === 'split_triad'){
    accH = st.accentOverride ?? ((pH + 150) % 360);
    thirdH = (pH + 210) % 360;
    relText = `分裂互補三角（${Math.round(pH)}° / ${Math.round(accH)}° / ${Math.round(thirdH)}°）`;
  } else {
    accH = st.accentOverride ?? ((pH < 60 || pH > 335) ? 235 : 34);
    thirdH = (pH + 165) % 360;
    relText = `同色低彩（${Math.round(pH)}°）＋ 單一信號（${Math.round(accH)}°）`;
  }
  const isTonal = st.relation === 'tonal_signal', isDark = st.ground === 'dark';
  let priC = st.mood === 'mineral' ? (isTonal ? .036 : .072) : (isTonal ? .048 : .112);
  if (st.seedHex && !isTonal) {
    const [, seedChroma] = rgb2oklch(...hex2rgb(st.seedHex));
    const [minChroma, maxChroma] = st.mood === 'mineral' ? [.052, .092] : [.082, .132];
    priC = Math.max(minChroma, Math.min(maxChroma, seedChroma));
  }
  const accC = st.mood === 'mineral' ? (isTonal ? .122 : .116) : .148;
  const thirdC = st.mood === 'mineral' ? .088 : .118;
  const solidHero = isDark || st.heroStyle === 'solid';

  let uH = pH, bg, surface, tint, sub, border, plate, gLabel;
  if(st.ground === 'pure'){
    bg='#FFFFFF'; surface='#F7F9FB'; tint=oklch2hex(.952,.010,uH); sub=oklch2hex(.960,.008,uH); border=oklch2hex(.855,.014,uH); plate='#FFFFFF'; gLabel='純白退場底';
  } else if(st.ground === 'paper'){
    uH = st.undertone ?? 82; bg=oklch2hex(.968,.011,uH); surface=oklch2hex(.986,.006,uH); tint=oklch2hex(.936,.016,uH); sub=oklch2hex(.946,.013,pH); border=oklch2hex(.835,.018,uH); plate=surface; gLabel='暖紙人文底';
  } else if(st.ground === 'washi'){
    uH = st.undertone ?? ((pH>=45 && pH<=170) ? 116 : 235); bg=oklch2hex(.956,.007,uH); surface=oklch2hex(.985,.004,uH); tint=oklch2hex(.924,.012,uH); sub=oklch2hex(.936,.010,pH); border=oklch2hex(.825,.014,uH); plate='#FFFFFF'; gLabel='冷和紙／霧灰底';
  } else {
    uH = st.undertone ?? pH; bg=oklch2hex(.185,.022,uH); surface=oklch2hex(.232,.024,uH); tint=oklch2hex(.278,.026,uH); sub=oklch2hex(.252,.024,uH); border=oklch2hex(.355,.030,uH); plate=oklch2hex(.958,.008,uH); gLabel='暗場深墨底';
  }
  const surfs = [bg, surface, tint, sub];
  let text_primary, text_secondary, text_muted, primary, secondary, accent, third, baseline_muted, hero_block, hero_block_text, hero_block_text_secondary;
  if(!isDark){
    text_primary = calibrate(.22,.014,uH,surfs,7,true);
    text_secondary = calibrate(.41,.014,uH,surfs,4.6,true);
    text_muted = calibrate(.47,.012,uH,surfs,4.5,true);
    primary = calibrate(.42,priC,pH,surfs,4.6,true);
    secondary = calibrate(.47,Math.max(.03,priC*.85),pH,surfs,4.5,true);
    accent = calibrate(.47,accC,accH,surfs,4.55,true);
    third = calibrate(.46,thirdC,thirdH,[bg,surface],4.55,true);
    baseline_muted = calibrate(.60,.014,uH,[bg,surface],3.05,true);
    if(solidHero){
      hero_block = oklch2hex(.31,Math.min(.085,priC),pH);
      hero_block_text = calibrate(.97,.006,uH,[hero_block],7,false);
      hero_block_text_secondary = calibrate(.84,.016,pH,[hero_block],4.6,false);
    } else {
      hero_block = oklch2hex(.902,Math.min(.026,priC*.42),pH);
      hero_block_text = calibrate(.20,.016,uH,[hero_block],7,true);
      hero_block_text_secondary = calibrate(.38,.016,uH,[hero_block],4.6,true);
      primary = calibrate(rgb2oklch(...hex2rgb(primary))[0],priC,pH,[...surfs,hero_block],4.55,true);
      accent = calibrate(rgb2oklch(...hex2rgb(accent))[0],accC,accH,[...surfs,hero_block],4.55,true);
    }
  } else {
    text_primary = calibrate(.96,.008,uH,surfs,7,false);
    text_secondary = calibrate(.80,.018,uH,surfs,4.6,false);
    text_muted = calibrate(.72,.020,uH,surfs,4.5,false);
    primary = calibrate(.77,Math.max(.065,priC),pH,surfs,4.6,false);
    secondary = calibrate(.83,Math.max(.045,priC*.78),pH,surfs,4.6,false);
    accent = calibrate(.80,accC,accH,surfs,4.6,false);
    third = calibrate(.79,thirdC,thirdH,[bg,surface],4.55,false);
    baseline_muted = calibrate(.56,.022,uH,[bg,surface],3.05,false);
    hero_block = oklch2hex(.315,Math.min(.055,Math.max(.028,priC*.65)),pH);
    hero_block_text = calibrate(.965,.008,uH,[hero_block],7,false);
    hero_block_text_secondary = calibrate(.83,.018,pH,[hero_block],4.6,false);
  }
  const [primaryL, primaryC] = rgb2oklch(...hex2rgb(primary));
  const accentC = rgb2oklch(...hex2rgb(accent))[1];
  if (primaryC >= accentC) {
    const targets = solidHero ? surfs : [...surfs, hero_block];
    primary = calibrate(primaryL, accentC * .9, pH, targets, 4.55, !isDark);
  }
  const extras = extraSeriesHues(pH, accH, thirdH).map(eh => calibrate(isDark?.78:.46, st.mood==='mineral'?.085:.115, eh, [bg,surface], 4.55, !isDark));
  const colors = {bg,surface,hero_block,hero_block_text,hero_block_text_secondary,sub_block:sub,border,text_primary,text_secondary,text_muted,primary,secondary,accent,white_figure_plate:plate};
  if(isDark) colors.surface_elevated = tint; else colors.surface_tint = tint;
  const moodZh = st.mood==='mineral'?'礦物低彩':'清晰對比';
  return {
    name_zh: st.title || `${gLabel}｜${relText.split('（')[0]}（${moodZh}）`,
    pairing_formula: `${gLabel} × ${relText} × ${moodZh}護欄`,
    colors,
    fills: deriveFills(pH,accH,isTonal,st.mood==='crisp'),
    data_palette: [primary, accent, third, ...extras],
    baseline_muted,
    cli: `.venv/bin/python scripts/palette_engine.py --ground ${st.ground} --relation ${st.relation} --hue ${st.seedHex ? "'" + st.seedHex + "'" : pH}${st.accentOverride != null ? ' --accent-hue ' + accH : ''} --mood ${st.mood} --hero-style ${solidHero?'solid':'soft'}`
  };
}

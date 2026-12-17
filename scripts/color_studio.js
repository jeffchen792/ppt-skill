// Live art proofs use the same OKLCH engine as palette_preview, without a slide theme.
(function(){
  const samples = [
    ['苔綠','#78854C'],['芥黃','#E2B73D'],['磚紅','#AE4939'],
    ['靛藍','#395782'],['松青','#326D65'],['梅紫','#88506A']
  ];
  const variants = [
    ['adjacent','鄰近色','色相差 46°','把焦點放在同一段色輪附近。若畫面已有醒目的物件，可讓主色留在標題，只用小面積的鄰近色。'],
    ['complement','互補色','色相差 180°','讓兩色的面積拉開。試試「明亮鋪底」，看小面積的對色是否會搶走照片的注意力。'],
    ['split_triad','分裂互補','兩側各偏 30°','在正對面兩側各選一色。需要介紹兩件物品時，可以用來分開兩組圖說。這張單圖只用其中一色，另一色留作備選。'],
    ['tonal_signal','低彩主色＋信號色','降低主色彩度','主色往灰調退，焦點只佔一小塊。這個模式的信號色由引擎在朱紅與藍色之間選擇。']
  ];
  const photos = [
    ['木櫃','glass-room','居家手記','窗邊的\n木櫃','紅燈靠窗擺，\n唱片就在手邊。','木櫃上的紅燈和唱片', '25%'],
    ['街拍','rugby','街頭穿搭','寬褲的\n長度','褲腳蓋住鞋舌，\n只露出一截鞋面。','條紋上衣配卡其寬褲','50%'],
    ['夏裝','summer','夏日穿搭','一頂\n黃帽子','白上衣和深色短褲，\n把亮色留給帽子。','黃帽白上衣與深色短褲','50%']
  ];
  let selected = 0, subject = 0, palettes;
  const gradients=gradientStudio();
  const inGradient=()=>location.hash==='#gradients';
  const rawColor=()=>$('seed').value.toUpperCase();
  function paints(theme){
    const mode=$('paint').value;
    if(theme.fills[mode])return theme.fills[mode];
    if(mode==='original'){
      const L=rgb2oklch(...hex2rgb(rawColor()))[0];
      const level=L>.91?'mist':L>.81?'pastel':L>.70?'sun':L>.53?'mid':'deep';
      return {fill:rawColor(),accent:theme.fills[level].accent};
    }
    return {fill:theme.colors.primary,accent:theme.colors.accent};
  }
  toneGrid($('toneGrid'),hex=>choose(hex));
  const readable = bg => contrast('#FFFFFF',bg) > contrast('#151513',bg) ? '#FFFFFF' : '#151513';
  const pressed = (el,value) => el.setAttribute('aria-pressed',String(value));
  function choose(hex){
    $('seed').value=hex;
    $('seedCode').value=hex.toUpperCase();
    $('seedCode').removeAttribute('aria-invalid');
    $('paint').value='original';
    refresh();
  }
  for(const [name,hex] of samples){
    const b=put($('tints'),'button','');
    b.title=name+' '+hex;b.setAttribute('aria-label',name);
    b.style.setProperty('--sw',hex);
    b.onclick=()=>choose(hex);
  }
  variants.forEach(([,name,hint],i)=>{
    const b=put($('options'),'button','');
    put(b,'small','',null,hint);
    put(b,'strong','',null,name);
    put(b,'div','band');
    b.onclick=()=>{selected=i;proof()};
  });
  photos.forEach(([name],i)=>{
    put($('stories'),'button','',null,name).onclick=()=>{subject=i;proof()};
  });
  function refresh(){
    const seedHex=$('seed').value.toUpperCase();
    const [,c,h]=rgb2oklch(...hex2rgb(seedHex));
    $('status').textContent=c<.004?'這個顏色接近無彩色，色相很難辨認。暫以藍灰為配對起點，選「指定原色鋪底」可直接看原色。':'';
    const settings={hue:c<.004?245:h,seedHex:c<.004?null:seedHex,
      ground:$('stock').value,mood:$('intensity').value,heroStyle:'soft'};
    palettes=variants.map(([relation])=>derivePalette({...settings,relation}));
    [...$('tints').children].forEach((b,i)=>pressed(b,seedHex===samples[i][1]));
    document.querySelectorAll('#toneGrid button').forEach(b=>pressed(b,b.title.endsWith(seedHex)));
    palettes.forEach((t,i)=>{
      const {bg,text_primary,primary,accent}=t.colors;
      const band=$('options').children[i].querySelector('.band');
      band.replaceChildren();
      const paint=paints(t);
      const codes=[bg,text_primary,paint.fill,paint.accent];
      if(i===2)codes.push(t.data_palette[2]);
      codes.forEach((hex,j)=>{
        const chip=put(band,'span','',null,hex);
        chip.style.background=hex;chip.style.color=readable(hex);
        chip.title=['底色','墨色','主色','焦點色','輔色'][j]+' '+hex;
      });
    });
    proof();
  }
  function proof(){
    [...$('options').children].forEach((b,i)=>pressed(b,i===selected));
    [...$('stories').children].forEach((b,i)=>pressed(b,i===subject));
    const c=palettes[selected].colors, paint=paints(palettes[selected]);
    $('harmony').value=String(selected);
    if(inGradient())gradients.update(rawColor(),palettes[selected]);
    const [,img,series,story,desc,alt,x]=photos[subject];
    if($('scene').dataset.source!==img){
      $('scene').src=data.photos[img];$('scene').dataset.source=img;
      $('scene').alt=alt;$('scene').style.objectPosition=x+' center';
    }
    const kind=$('paint').value, paper=kind==='paper', raw=$('seed').value.toUpperCase();
    const bg=paper?c.bg:paint.fill;
    const ink=paper?c.text_primary:readable(bg);
    const title=paper?c.primary:ink;
    $('copyArea').style.background=bg;$('copyArea').style.color=ink;
    $('series').textContent=series;
    $('story').textContent=story;$('story').style.color=title;
    $('desc').textContent=desc;
    $('seal').style.background=paint.accent;
    $('seal').style.height=(Number($('amt').value)/.46)+'%';
    $('why').textContent=variants[selected][3];
    const ratio=contrast(bg,ink);
    $('direct').textContent='指定色 '+raw+'　鋪底 '+bg+'　文字 '+title+'　焦點 '+paint.accent+'　正文對比 '+ratio.toFixed(1)+'∶1'+(ratio<7?'，低於投影目標，建議改用主色做標題。':'');
  }
  $('seed').oninput=e=>choose(e.target.value);
  $('seedCode').oninput=e=>{
    const s=e.target.value.trim().replace(/^#/,'');
    if(/^[0-9a-f]{6}$/i.test(s))choose('#'+s);
    else{
      $('status').textContent='請輸入六碼 HEX，例如 #78854C。下方暫時保留上一個顏色。';
      e.target.setAttribute('aria-invalid','true');
    }
  };
  $('stock').onchange=$('intensity').onchange=refresh;
  $('amt').onchange=proof;
  $('paint').onchange=refresh;
  $('harmony').onchange=()=>{selected=Number($('harmony').value);proof()};
  $('saveColors').onclick=()=>{
    const file=new Blob([JSON.stringify({...(inGradient()?{gradient:gradients.recipe()}:{}),seed:$('seed').value,usage:inGradient()?'gradient':$('paint').value,
      relation:variants[selected][0],accent_area_percent:Number($('amt').value),
      preview:inGradient()?undefined:{accent:paints(palettes[selected]).accent,background:$('copyArea').style.backgroundColor,text:$('copyArea').style.color,heading:$('story').style.color},...palettes[selected]},null,2)],{type:'application/json'});
    const a=document.createElement('a');a.href=URL.createObjectURL(file);
    a.download='palette-'+$('seed').value.slice(1)+'-'+variants[selected][0]+'.json';
    a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
  };
  function tab(){
    const active=location.hash!=='#layout';
    if(active && inGradient() && palettes)gradients.update(rawColor(),palettes[selected]);
    else gradients.pause();
    $('gradLab').hidden=!inGradient();$('workbench').hidden=inGradient();
    pressed($('gradTab'),inGradient());
    $('studio').hidden=!active;$('layoutLab').hidden=active;
    pressed($('studioTab'),active && !inGradient());pressed($('layoutTab'),!active);
  }
  $('studioTab').onclick=()=>{location.hash='colors'};
  $('gradTab').onclick=()=>{location.hash='gradients'};
  $('layoutTab').onclick=()=>{location.hash='layout'};
  window.addEventListener('hashchange',tab);tab();refresh();
})();

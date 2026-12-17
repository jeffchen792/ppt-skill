// Original procedural fields. Single-channel geometry is independent of colour.
function gradientStudio(){
  const view=$('gradient'), reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let phase=0, playing=false, frame=0, prev=0, source, stops, lut;
  const get=k=>Number($(k).value);
  const clamp=x=>Math.min(1,Math.max(0,x));
  const mix=(x,y,t)=>x+(y-x)*t;
  const rad=Math.PI/180;
  function automatic(){
    const {hex,palette}=source;
    const [L,C,H]=rgb2oklch(...hex2rgb(hex));
    const h=C<.004?245:H, a=rgb2oklch(...hex2rgb(palette.colors.accent))[2];
    const other=get('harmony')===2?rgb2oklch(...hex2rgb(palette.data_palette[2]))[2]:h;
    const c=($('intensity').value==='crisp'?1.24:1)*Math.min(.18,Math.max(.105,C));
    const base=get('harmony')===3?c*.35:c;
    const dark=$('stock').value==='dark';
    const paper=dark?'#F5F3EA':palette.colors.bg;
    const make=oklch2hex;
    const first=dark?make(.25,.05,other):make(.62,base,other);
    const tones={
      air:[first,make(.82,base,h),paper,make(.83,c,a)],
      soft:[dark?palette.colors.bg:make(.77,base*.72,other),make(.89,base*.55,h),paper,make(.88,c*.65,a)],
      contrast:[dark?palette.colors.bg:make(.22,.066,other),make(.55,base*1.26,h),paper,make(.70,c*1.4,a)],
      night:[dark?palette.colors.bg:make(.15,.043,other),make(.34,base,h),make(.63,.09,h+25),make(.47,c,a)]
    };
    // Retain the exact seed as a stop when its lightness fits the chosen range.
    stops=tones[$('light').value];
    if(get('harmony')!==3 && Math.abs(L-rgb2oklch(...hex2rgb(stops[1]))[0])<.08)stops[1]=hex;
    updateStops();
  }
  // Interpolate in OKLab. A light bridge prevents a dirty midtone between opposites.
  function updateStops(){
    const labs=stops.map(hex=>{
      const [l,c,h]=rgb2oklch(...hex2rgb(hex));
      return [l,c*Math.cos(h*rad),c*Math.sin(h*rad)];
    });
    lut=new Uint8ClampedArray(1024*3);
    for(let i=0;i<1024;i++){
      const t=i/341,k=Math.min(2,Math.floor(t)),f=t-k;
      const [l,a,b]=labs[k].map((v,j)=>mix(v,labs[k+1][j],f*f*(3-2*f)));
      const rgb=hex2rgb(oklch2hex(l,Math.hypot(a,b),Math.atan2(b,a)/rad));
      for(let j=0;j<3;j++)lut[3*i+j]=255*rgb[j];
    }
    stops.forEach((hex,i)=>{
      const el=$('stops').children[i];
      el.firstChild.value=hex;el.lastChild.textContent=hex;
    });
    draw(view);
  }
  for(let i=0;i<4;i++){
    const label=put($('stops'),'label','');
    const input=put(label,'input','');input.type='color';
    input.setAttribute('aria-label','漸層色 '+(i+1));
    put(label,'span','');
    input.oninput=()=>{stops[i]=input.value.toUpperCase();updateStops()};
  }
  function draw(canvas){
    const w=canvas.width,h=canvas.height;
    const ctx=canvas.getContext('2d'), img=ctx.createImageData(w,h), buf=img.data;
    const angle=get('direction')*rad, cos=Math.cos(angle),sin=Math.sin(angle);
    const width=.55+get('blur')*.010, noise=get('grain')*.34;
    const shape=$('shape').selectedIndex;
    const drift=Math.sin(phase), breath=Math.cos(phase*.72);
    let min=1,max=0,seed=4219;
    const levels=Array.from({length:256},(_,v)=>s2l(v/255));
    for(let j=0,p=0;j<h;j++){
      const y=(j+.5)/h-.5;
      for(let i=0;i<w;i++,p+=4){
        const x=(i+.5)/w-.5;
        const u=x*cos-y*sin*.5625,v=y*cos+x*sin*1.77778;
        let z;
        if(shape===0){
          const ridge=v-.13*Math.sin(5*u+drift*.9)-.07*drift;
          z=.17+.88*Math.tanh((ridge+.10)*4)-.90*Math.tanh((ridge-.12)*5)+.32*u;
        }else if(shape===1){
          z=.48+.32*Math.sin(5*u+drift+Math.sin(4*v))+.23*Math.cos(6*v-breath-2*u)+.18*u;
        }else if(shape===2){
          const d=v-.13*drift+.025*Math.sin(5*u+breath);
          z=.14+.42*(d+.5)+.60*Math.exp(-d*d*27)+.11*u;
        }else if(shape===3){
          const d=Math.sqrt((u-.19*drift)**2+((v-.36+breath*.08)*.67)**2);
          z=.13+.84*Math.exp(-((d-.36)**2)*63)+.16*u;
        }else{
          z=.5+(x*cos+y*sin)/(Math.abs(cos)+Math.abs(sin))+.12*drift;
        }
        const idx=3*Math.round(1023*clamp(.5+(z-.5)/width));
        seed=(Math.imul(seed,1664525)+1013904223)>>>0;
        const grain=noise*((seed>>>16)/65535+(seed&65535)/65535-1);
        buf[p]=lut[idx]+grain;buf[p+1]=lut[idx+1]+grain;buf[p+2]=lut[idx+2]+grain;buf[p+3]=255;
        if(i>=.06*w && i<.46*w && j>=.22*h && j<.78*h){
          const Y=.2126*levels[buf[p]]+.7152*levels[buf[p+1]]+.0722*levels[buf[p+2]];
          min=Math.min(Y,min);max=Math.max(Y,max);
        }
      }
    }
    ctx.putImageData(img,0,0);
    const black=(min+.05)/.05,white=1.05/(max+.05),score=Math.max(black,white);
    if(canvas===view || !playing){
      $('legibility').textContent=(canvas===view?'預覽':'匯出圖')+'左側中央區域，'+(black>white?'黑字':'白字')+'最低對比 '+score.toFixed(2)+'∶1。'+
        (score>=7?'適合放正文。':score>=4.5?'適合放大標。正文可加實底。':'建議改用實底文字區。')+
        (playing?' 僅評估當前畫面。':'');
    }
  }
  function tick(t){
    if(!playing)return;
    if(t-prev>=50){
      phase+=Math.min(120,t-prev)*.00011*get('speed');
      prev=t;draw(view);
    }
    frame=requestAnimationFrame(tick);
  }
  function play(on){
    cancelAnimationFrame(frame);playing=on;
    $('run').textContent=on?'暫停':'播放';$('run').setAttribute('aria-pressed',String(on));
    if(on){prev=performance.now();frame=requestAnimationFrame(tick)}
  }
  $('run').onclick=()=>play(!playing);
  reduced.addEventListener('change',()=>{if(reduced.matches)play(false)});
  document.addEventListener('visibilitychange',()=>{if(document.hidden)play(false)});
  for(const k of ['direction','blur','grain']){
    const set=()=>{$(k+'Val').textContent=$(k).value+(k==='direction'?'°':'%')};
    set();$(k).oninput=()=>{set();draw(view)};
  }
  $('shape').onchange=()=>draw(view);
  $('light').onchange=$('resetStops').onclick=automatic;
  $('png').onclick=()=>{
    play(false);
    const canvas=document.createElement('canvas');canvas.width=1920;canvas.height=1080;
    draw(canvas);
    canvas.toBlob(blob=>{
      const a=document.createElement('a');a.download='gradient-'+$('shape').value+'-'+stops[1].slice(1)+'.png';
      a.href=URL.createObjectURL(blob);a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000);
    });
  };
  return {
    pause:()=>play(false),
    update(hex,palette){
      const key=[hex,get('harmony'),$('intensity').value,$('stock').value].join('/');
      if(source?.key!==key){source={hex,palette,key};automatic()}
    },
    recipe:()=>({stops,phase,structure:$('shape').value,light:$('light').value,
      direction:get('direction'),blur:get('blur'),grain:get('grain'),speed:get('speed')})
  };
}

  export function StreetScene({React,level,network,items,day,onEnter,entering}){
    const el=(tag,props,...children)=>React.createElement(tag,props,...children.flat().filter(x=>x!==null&&x!==undefined&&x!==false));
    const big=level>1; const x=big?85:150,w=big?335:205; const colors=['#f3c65f','#e78d73','#c2e3e6','#f5eee0','#76ae77','#d6a6e1'];
    const svg=(t,p,...c)=>el(t,p,...c);
    return svg('svg',{viewBox:'0 0 600 280',role:'img','aria-label':'Магазин, покупатели и грузовик поставщика',className:'world street-world '+(entering?'entering':'' )},
      svg('rect',{width:600,height:280,fill:'#dcebdd'}),svg('circle',{cx:525,cy:48,r:28,fill:'#f8d77b'}),
      svg('path',{d:'M0 127 Q120 57 240 127 T480 127 T720 127 V220 H0Z',fill:'#c5d9c5'}),
      svg('rect',{y:194,width:600,height:86,fill:'#c5c6b7'}),svg('path',{d:'M0 253H600',stroke:'#eeeadd',strokeWidth:3,strokeDasharray:'20 15'}),
      [40,550].map((tx,i)=>svg('g',{key:i},svg('rect',{x:tx-4,y:151,width:8,height:48,fill:'#967d65'}),svg('circle',{cx:tx,cy:142,r:24,fill:'#7ca584'}))),
      svg('rect',{x,y:83,width:w,height:113,rx:4,fill:'#f3e4bf',stroke:'#8b9074',strokeWidth:2}),
      svg('rect',{x:x-7,y:58,width:w+14,height:33,rx:4,fill:'#245b4a'}),svg('text',{x:x+w/2,y:80,textAnchor:'middle',fill:'#fff7d7',fontSize:15,fontWeight:700},network?'RETAIL EMPIRE':big?'MINI MARKET':'MY KIOSK'),
      Array.from({length:10},(_,i)=>svg('path',{key:i,d:`M${x+i*w/10} 92 h${w/10} l4 24 h${-w/10-4}Z`,fill:i%2?'#f9ebc9':'#c36d52'})),
      svg('rect',{x:x+15,y:126,width:w-76,height:53,rx:3,fill:'#9cc2bb',stroke:'#52695a',strokeWidth:3}),svg('path',{d:`M${x+15} 151h${w-76}`,stroke:'#52695a',strokeWidth:3}),
      items.slice(0,6).map((p,i)=>svg('g',{key:i,opacity:p.quantity?1:.22},svg('rect',{x:x+22+i*(w-89)/6,y:133,width:12,height:14,rx:2,fill:colors[i]}),svg('rect',{x:x+22+i*(w-89)/6,y:158,width:12,height:14,rx:2,fill:colors[i]}))),
      svg('g',{className:'store-door',role:'button',tabIndex:0,'aria-label':'Войти в магазин',onClick:onEnter,onKeyDown:e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();onEnter();}}},
        svg('rect',{x:x+w-47,y:124,width:36,height:73,rx:2,fill:'#203b32',stroke:'#f6db88',strokeWidth:2}),
        svg('g',{className:'door-leaf'},svg('rect',{x:x+w-45,y:126,width:32,height:70,fill:'#52695a'}),svg('rect',{x:x+w-40,y:131,width:22,height:41,fill:'#b4d7ce'}),svg('circle',{cx:x+w-19,cy:178,r:2.5,fill:'#f6d990'})),
        svg('text',{x:x+w-29,y:207,fontSize:9,fontWeight:700,textAnchor:'middle',fill:'#254d3b'},'ВХОД')),

      Array.from({length:big?6:3},(_,i)=>svg('g',{key:i,transform:`translate(${55+i*(big?73:121)} ${212+i%2*17})`},svg('g',{className:'street-walker',style:{animationDelay:`${-i*1.7}s`}},svg('ellipse',{cx:0,cy:13,rx:10,ry:3,fill:'#778474',opacity:.4}),svg('path',{className:'walk-leg left',d:'M-4 0v12',stroke:'#434d4b',strokeWidth:4,strokeLinecap:'round'}),svg('path',{className:'walk-leg right',d:'M4 0v12',stroke:'#434d4b',strokeWidth:4,strokeLinecap:'round'}),svg('rect',{x:-7,y:-18,width:14,height:20,rx:4,fill:colors[i]}),svg('circle',{cy:-24,r:7,fill:'#ac795a'})))),
      svg('g',{transform:'translate(435 183)'},svg('g',{className:'delivery-truck'},svg('rect',{width:94,height:38,rx:4,fill:'#f5e9cc',stroke:'#8b9074'}),svg('path',{d:'M0 13h-23l-9 11v14H0Z',fill:'#407e6b'}),svg('rect',{x:-24,y:22,width:15,height:8,fill:'#acd8d3'}),svg('circle',{cx:-14,cy:39,r:7,fill:'#35443f'}),svg('circle',{cx:74,cy:39,r:7,fill:'#35443f'}),svg('text',{x:47,y:23,textAnchor:'middle',fontSize:10,fill:'#407e6b',fontWeight:700},'SUPPLY'))),
      svg('text',{x:15,y:22,fontSize:12,fill:'#466452'},`ДЕНЬ ${day} · ${big?'МАГАЗИН':'ЛАРЁК'}`));
  }

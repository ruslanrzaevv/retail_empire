// Animated 2D shop: no graphics library or external assets required.
export function StoreInterior({React, items, waiting=0, orders=[], name='Мой магазин', flash=false}) {
  const h=React.createElement;
  const palette=['#f2c26c','#d98670','#94c8bd','#b6a2cf','#7fb486'];
  const person=(x,y,i,order=null)=>h('g',{key:order?.id??'figure-'+i,className:order?'queue-person':'',style:{transform:`translate(${x}px, ${y}px)`}},
    h('g',{className:'inside-person',style:{animationDelay:`${i*-.37}s`}},
      h('ellipse',{cy:26,rx:14,ry:4,fill:'#a69b83',opacity:.35}),
      h('path',{d:'M-5 9V23 M5 9V23',stroke:'#35483e',strokeWidth:5,strokeLinecap:'round'}),
      h('rect',{x:-10,y:-15,width:20,height:28,rx:6,fill:palette[i%palette.length]}),
      h('circle',{cy:-23,r:9,fill:['#b77d57','#e3b491','#92684f'][i%3]}),
      h('path',{d:'M-10 -24 Q-8 -37 7 -29 L10 -22 Q0 -28 -10 -24',fill:'#4b3b31'}),
      h('rect',{x:10,y:2,width:10,height:12,rx:2,fill:'#d8bd8d'}),order&&h('g',null,h('rect',{x:-30,y:32,width:60,height:17,rx:7,fill:'#fff9e8'}),h('text',{y:44,textAnchor:'middle',fontSize:9,fill:'#345846',fontWeight:700},order.name))));
  return h('svg',{viewBox:'0 0 760 290',className:'shop-interior',role:'img','aria-label':'Интерьер магазина: товары на полках, кассир и очередь покупателей'},
    h('rect',{width:760,height:290,fill:'#edf1e2'}),
    h('rect',{y:166,width:760,height:124,fill:'#ddcfb3'}),
    Array.from({length:8},(_,i)=>h('path',{key:'floor'+i,d:`M${i*115-100} 290 L${260+i*38} 166`,stroke:'#bda98d',opacity:.45})),
    [190,228,265].map(y=>h('path',{key:y,d:`M0 ${y}H760`,stroke:'#bda98d',opacity:.45})),
    h('rect',{x:26,y:20,width:220,height:24,rx:5,fill:'#2c604c'}),
    h('text',{x:136,y:37,textAnchor:'middle',fill:'#fff9df',fontWeight:700,fontSize:13},name.toUpperCase()),
    [40,226,412].map((x,j)=>h('g',{key:j},
      h('rect',{x,y:55,width:161,height:113,rx:6,fill:'#bd9b6f',stroke:'#806e52',strokeWidth:2}),
      h('rect',{x:x+7,y:62,width:147,height:98,rx:2,fill:'#fcf1d8'}),
      [94,126,158].map((y,k)=>h('g',{key:k},h('rect',{x:x+4,y,width:153,height:5,fill:'#987a55'}),
        Array.from({length:7},(_,i)=>{const item=items[(j*2+k)%Math.max(items.length,1)];return h('rect',{key:i,x:x+13+i*20,y:y-21,width:13,height:19,rx:3,fill:palette[(j+k+i)%palette.length],opacity: item?.quantity>i?1:.12});}))))),
    h('rect',{x:604,y:44,width:121,height:88,rx:5,fill:'#9bc0ba',stroke:'#6c9b8e',strokeWidth:5}),
    h('path',{d:'M664 48V128 M608 87H721',stroke:'#e7f2e2',strokeWidth:4}),
    person(675,166,0),
    h('rect',{x:593,y:181,width:139,height:54,rx:6,fill:'#2d604c'}),
    h('rect',{x:587,y:172,width:150,height:16,rx:4,fill:'#b98d61'}),
    h('rect',{x:680,y:151,width:29,height:20,rx:3,fill:'#354d43'}),
    h('rect',{x:684,y:155,width:21,height:10,rx:2,fill:flash?'#edce79':'#9ed1ac'}),
    h('text',{x:659,y:211,textAnchor:'middle',fontSize:15,fontWeight:700,fill:'#fff4dc'},'КАССА'),
    Array.from({length:Math.min(5,waiting)},(_,i)=>person(548-i*86,199+i%2*18,i+1,orders[i])),
    h('g',{transform:'translate(29 240)'},h('rect',{width:151,height:28,rx:14,fill:'#fff8e8'}),h('text',{x:75,y:18,textAnchor:'middle',fontSize:12,fill:'#37634c',fontWeight:700},`В очереди: ${waiting}`)));
}

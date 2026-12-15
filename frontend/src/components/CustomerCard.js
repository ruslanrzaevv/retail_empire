export function CustomerCard({React, order, money, icons, busy, preview=false, checkout, reject, restock}) {
  const h=React.createElement;
  const waiting=order.status==='waiting';
  const missing=order.items.filter(i=>i.available<i.quantity);
  const phrase=order.items.map(i=>`${i.name.toLowerCase()} — ${i.quantity} шт.`).join(', ');
  const colors=['#e4c68c','#b7d7c5','#e8bdb0','#c9c6e5'];
  const avatar=h('div',{className:'customer-avatar',style:{background:colors[order.id%colors.length]}},
    h('svg',{viewBox:'0 0 44 44','aria-hidden':true},h('circle',{cx:22,cy:17,r:10,fill:'#be8b6a'}),h('path',{d:'M12 16 Q11 3 22 5 Q34 6 32 17 Q22 10 12 16',fill:'#55483b'}),h('path',{d:'M5 44V36 Q5 26 22 26 Q39 26 39 36V44',fill:['#38745f','#826657','#7b749c','#c47e55'][order.id%4]})));
  return h('article',{className:'customer-card '+(waiting?'waiting':'completed')},
    h('div',{className:'customer-heading'},avatar,h('div',null,h('strong',null,order.name),h('small',null,`${order.personality} · №${order.id} · ${order.ai_generated?'AI':'NPC'}`)),h('span',{className:'order-state '+order.status},{waiting:'Ждёт',served:'Оплачено',rejected:'Ушёл',partial:'Частично'}[order.status])),
    h('p',{className:'speech'},waiting?`${order.greeting||'Здравствуйте!'} Мне, пожалуйста, ${phrase}.`:(order.status==='served'?'Спасибо за покупки!':order.status==='partial'?'Возьму то, что есть.':'Зайду в следующий раз.')),
    h('div',{className:'basket-lines'},order.items.map(i=>h('div',{key:i.product_id,className:'basket-line'},
      h('span',null,`${icons[i.product_id-1]||'📦'} ${i.name}`),h('strong',null,`${waiting?i.quantity:i.sold} / ${i.quantity} шт.`),h('small',{className:waiting&&i.available<i.quantity?'low':''},waiting?`Склад: ${i.available}`:money(i.sold*i.unit_price))))),
    h('div',{className:'basket-total'},h('span',null,waiting?'К оплате':'Оплачено'),h('strong',null,money(waiting?order.total:order.paid))),
    waiting&&!preview&&h('div',null,missing.length>0&&h('p',{className:'shortage'},`Не хватает: ${missing.map(i=>`${i.name} (${i.quantity-i.available} шт.)`).join(', ')}`),
      h('div',{className:'actions'},h('button',{disabled:busy||missing.length>0,onClick:()=>checkout(order.id)},'Обслужить'),missing.length>0&&h('button',{className:'secondary',disabled:busy,onClick:()=>restock(missing[0])},'Пополнить'),h('button',{className:'ghost',disabled:busy,onClick:()=>reject(order.id)},'Отказать'))));
}

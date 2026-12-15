import {StoreInterior} from '../components/StoreInterior.js';
import {CustomerCard} from '../components/CustomerCard.js';

export function SalesPage({React, queue, store, busy, money, icons, checkout, reject, restock, reload, finish, back}) {
  const h=React.createElement;
  const orders=queue?.orders||[];
  const waiting=orders.filter(o=>o.status==='waiting');
  const completed=orders.filter(o=>o.status!=='waiting');
  const paid=completed.reduce((total,o)=>total+o.paid,0);
  return h('div',{className:'sales-page'},
    h('section',{className:'panel'},h('div',{className:'sales-heading'},h('div',null,h('h2',null,'Торговый зал · '+store.name),h('p',{className:'muted'},'Покупатели приходят со своими списками. Обслуживайте их, чтобы заработать.')),h('button',{className:'secondary',onClick:back},'← На улицу')),
      h(StoreInterior,{React,items:store.items,waiting:waiting.length,orders:waiting,name:store.name}),
      h('div',{className:'sales-kpis'},h('div',null,h('small',null,'В очереди'),h('strong',null,waiting.length)),h('div',null,h('small',null,'Обслужено'),h('strong',null,completed.filter(o=>o.status==='served').length)),h('div',null,h('small',null,'Выручка заказов'),h('strong',null,money(paid))),h('div',null,h('small',null,'Касса'),h('strong',null,money(store.cash))))),
    h('section',{className:'panel'},h('div',{className:'sales-heading'},h('div',null,h('h2',null,'Заказы покупателей'),h('p',{className:'muted'},`День ${queue?.day??'…'} · волна ${queue?.wave??0} из ${queue?.max_waves??3}. Следующие покупатели приходят автоматически.`)),h('button',{className:'secondary',disabled:busy,onClick:reload},'Обновить очередь')),
      !queue?h('p',{className:'muted'},'Загрузка покупателей…'):waiting.length?h('div',null,h('h3',null,'Сейчас у кассы'),h('div',{className:'active-customer'},h(CustomerCard,{key:waiting[0].id,React,order:waiting[0],money,icons,busy,checkout,reject,restock})),waiting.length>1&&h('div',null,h('h3',null,`Следующие покупатели (${waiting.length-1})`),h('div',{className:'customer-grid'},waiting.slice(1).map(order=>h(CustomerCard,{key:order.id,React,order,money,icons,busy:true,preview:true,checkout,reject,restock}))))):h('div',{className:'queue-empty'},'Все волны покупателей на сегодня завершены. Начните следующий день — придут новые покупатели.'),
      h('div',{className:'sales-heading day-end'},h('p',{className:'muted'},'При завершении дня оставшихся покупателей обслужит автокасса, если есть товары.'),h('button',{disabled:busy||!queue,onClick:finish},'Следующий день →'))),
    completed.length>0&&h('section',{className:'panel'},h('h2',null,'Последние 12 обслуженных / ушедших'),h('div',{className:'customer-grid'},completed.slice(-12).map(order=>h(CustomerCard,{key:order.id,React,order,money,icons,busy,checkout,reject,restock})))));
}

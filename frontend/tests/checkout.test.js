import test from 'node:test';
import assert from 'node:assert/strict';
import {createApp} from '../src/app.js';

test('checkout updates queue and totals without navigation or reopening queue',async()=>{
  globalThis.location={hash:'#sales'};
  globalThis.sessionStorage={getItem:()=> 'test-token'};
  const calls=[];
  globalThis.history={pushState(){throw new Error('Unexpected navigation');},replaceState(){throw new Error('Unexpected navigation');}};
  class Component{setState(p,cb){this.state={...this.state,...p};cb?.();}}
  const App=createApp({Component,createElement(){}});
  const app=new App({});
  const before={day:1,stores:[{id:7,cash:1000}],alpha:.3};
  const after={...before,stores:[{id:7,cash:1200}]};
  const queue={day:1,store_id:7,orders:[{id:1,status:'served'},{id:2,status:'waiting'}]};
  app.state={...app.state,user:{id:1},data:before,storeId:7,tab:'sales'};
  app.request=async(path)=>{calls.push(path);if(path==='customers/checkout')return queue;if(path==='state')return after;throw new Error('Unexpected request: '+path);};
  await app.act('customers/checkout',{store_id:7,order_id:1},'OK');
  assert.equal(app.state.tab,'sales');assert.equal(location.hash,'#sales');assert.equal(app.state.data.stores[0].cash,1200);assert.deepEqual(app.state.queue,queue);assert.deepEqual(calls,['customers/checkout','state']);
});

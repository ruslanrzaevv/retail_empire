const TOKEN_KEY='retail.session.v3';
export const getToken=()=>sessionStorage.getItem(TOKEN_KEY);
export function setToken(token){if(token)sessionStorage.setItem(TOKEN_KEY,token);else sessionStorage.removeItem(TOKEN_KEY);}
export async function request(path,body){
  const token=getToken();
  const headers={Accept:'application/json'};
  if(token)headers.Authorization='Bearer '+token;
  if(body!==undefined)headers['Content-Type']='application/json';
  const r=await fetch('/api/'+path,{method:body===undefined?'GET':'POST',headers,...(body===undefined?{}:{body:JSON.stringify(body)})});
  const d=await r.json().catch(()=>({detail:'Сервер вернул некорректный ответ'}));
  if(!r.ok){const e=new Error(typeof d.detail==='string'?d.detail:Array.isArray(d.detail)?d.detail.map(x=>x.msg).join('; '):'Ошибка запроса');e.status=r.status;throw e;}
  return d;
}

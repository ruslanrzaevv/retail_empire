export function AuthPage({React,onAuth,busy,error}){
  const h=React.createElement;
  const [register,setRegister]=React.useState(false);
  const [username,setUsername]=React.useState('');
  const [password,setPassword]=React.useState('');
  const [display,setDisplay]=React.useState('');
  const field=(label,props)=>h('label',{className:'field'},h('span',null,label),h('input',props));
  return h('main',{className:'auth-screen'},h('section',{className:'panel auth-panel'},
    h('div',{className:'brand auth-brand'},h('span',{className:'brandmark'},'R'),h('div',null,h('b',null,'Retail Empire'),h('small',null,'БИЗНЕС-СИМУЛЯТОР'))),
    h('h1',null,register?'Создать аккаунт':'Войти в игру'),h('p',{className:'muted'},'Ваш магазин, деньги и прогресс сохраняются в аккаунте.'),
    h('form',{onSubmit:e=>{e.preventDefault();onAuth(register? 'register':'login',{username,password,...(register?{display_name:display}:{})});}},
      register&&field('Имя игрока',{value:display,onChange:e=>setDisplay(e.target.value),required:true,maxLength:80,autoComplete:'name'}),
      field('Логин (латиница, цифры, _) ',{value:username,onChange:e=>setUsername(e.target.value),required:true,minLength:3,maxLength:32,pattern:'[A-Za-z0-9_]+',autoComplete:'username'}),
      field('Пароль',{type:'password',value:password,onChange:e=>setPassword(e.target.value),minLength:8,maxLength:128,required:true,autoComplete:register?'new-password':'current-password'}),
      error&&h('p',{className:'error',role:'alert'},error),h('button',{type:'submit',disabled:busy},busy?'Подождите…':register?'Создать аккаунт':'Войти')),
    h('button',{type:'button',className:'secondary',disabled:busy,onClick:()=>setRegister(!register)},register?'Уже есть аккаунт? Войти':'Нет аккаунта? Регистрация')));
}

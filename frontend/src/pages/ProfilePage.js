export function ProfilePage({React,user,busy,onSave,onLogout}){
  const h=React.createElement;
  const [name,setName]=React.useState(user.display_name);
  return h('section',{className:'panel profile-panel'},h('h2',null,'Профиль игрока'),h('p',{className:'muted'},'Данные вашего аккаунта и сохранённая игра.'),
    h('p',null,'Логин: '+user.username),h('form',{onSubmit:e=>{e.preventDefault();onSave(name);}},h('label',{className:'field'},h('span',null,'Имя игрока'),h('input',{value:name,onChange:e=>setName(e.target.value),required:true,maxLength:80})),h('button',{type:'submit',disabled:busy},'Сохранить профиль')),
    h('button',{type:'button',className:'secondary',onClick:onLogout,disabled:busy},'Выйти из аккаунта'));
}

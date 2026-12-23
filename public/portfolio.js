// Native disclosure navigation works without JavaScript; close menus on outside click or Escape.
document.addEventListener('click', e=>{
 document.querySelectorAll('.portfolio-header details[open]').forEach(d=>{
  if(!d.contains(e.target))d.open=false;
 });
});
document.addEventListener('keydown', e=>{
 if(e.key==='Escape'){
  const open=[...document.querySelectorAll('.portfolio-header details[open]')];
  if(open.length){const last=open.at(-1);last.open=false;last.querySelector('summary')?.focus();}
 }
});
document.addEventListener('click',e=>{
 const link=e.target.closest('.portfolio-mobile a');
 if(link&&link.getAttribute('href')?.startsWith('/#'))link.closest('.portfolio-mobile').open=false;
});

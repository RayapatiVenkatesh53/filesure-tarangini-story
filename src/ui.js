const $=id=>document.getElementById(id)
$('expand').onclick=()=>{
 const expand=$('expand').textContent==='Expand all'
 document.querySelectorAll('details').forEach(d=>d.open=expand)
 $('expand').textContent=expand?'Collapse all':'Expand all'
}
function tab(id){
 document.querySelectorAll('nav button').forEach(b=>{
 const on=b.dataset.tab===id
 b.setAttribute('aria-pressed',on)
 $(b.dataset.tab).hidden=!on
 })
}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>tab(b.dataset.tab))
$('detail').onclick=()=>{
 const d=$('fy'+$('year').value)
 tab('timeline')
 d.open=true
 d.scrollIntoView({block:'center'})
 d.querySelector('summary').focus({preventScroll:true})
}
function tableMode(on){
 $('chart').hidden=on
 $('table').hidden=!on
 $('tableBtn').setAttribute('aria-pressed',on)
 $('chartBtn').setAttribute('aria-pressed',!on)
 
}
$('chartBtn').onclick=()=>tableMode(false)
$('tableBtn').onclick=()=>tableMode(true)
const plot=$('plot')
let profitOnly=false
const toggle=document.createElement('button')
toggle.className='toggle'
toggle.textContent='Profit only'
toggle.setAttribute('aria-pressed','false')
document.querySelector('.key').append(toggle)
toggle.onclick=()=>{
 profitOnly=!profitOnly
 toggle.setAttribute('aria-pressed',profitOnly)
 toggle.textContent=profitOnly?'Show both':'Profit only'
 document.querySelector('.legend span').hidden=profitOnly
 plot.classList.toggle("solo",profitOnly)
}
function choose(index){
 $('year').value=index
 document.querySelectorAll('#stats section').forEach((el,i)=>el.hidden=i!==index)
 plot.querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',i===index))
}
$('year').onchange=()=>choose(Number($('year').value))
plot.querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{
 choose(i)
 if(innerWidth<=1000)$('year').scrollIntoView({block:'center'})
})
$('download').onclick=()=>{
 const a=document.createElement('a')
 a.href='filings.json'
 a.download='filings.json'
 a.click()
}

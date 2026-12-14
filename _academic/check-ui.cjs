// Offline unit tests using DOM stubs. No browser or network needed.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const items=require('./scholar.json')
function fixture(id,data={}){
  const e={id,dataset:data,value:'',handlers:{},attributes:{},hidden:false,textContent:'',style:{},
    addEventListener(t,cb){this.handlers[t]=cb},
    fire(t){this.handlers[t]({currentTarget:this,target:this})},
    setAttribute(k,v){this.attributes[k]=v},getAttribute(k){return this.attributes[k]},removeAttribute(k){delete this.attributes[k]},
    focus(){},scrollIntoView(){},getBoundingClientRect(){return {top:20}},
    showModal(){this.open=true},close(){this.open=false;this.fire('close')},
    querySelector(s){return s==='.record:not([hidden])'?records.find(r=>r.dataset.year===this.id&&!r.hidden):object(s)}
  }
  return e
}
const map=new Map()
function object(key){if(!map.has(key))map.set(key,fixture(key.replace(/^#/,'')));return map.get(key)}
const records=items.map(row=>Object.assign(fixture('',{year:String(row.year),kind:row.kind}),{textContent:[row.title,row.authors,row.venue,row.label].join(' ')}))
const years=Array.from(new Set(records.map(r=>r.dataset.year)),x=>fixture(x))
const buttons=require('./identity.json').selected.map(r=>{let name='art-'+r.fig,thumb=object('#'+name);thumb.alt=r.caption;thumb.src=r.fig+'.webp';thumb.dataset.credit=r.source;thumb.closest=()=>object('article');return fixture('',{figure:name})})
const extras=[fixture('a'),fixture('b')]
const lists={'.record':records,'.yearblock':years,'[data-figure]':buttons,'#news .extra':extras}
global.document=Object.assign(fixture('root'),{body:{dataset:{page:'preview'}},querySelector:object,getElementById:id=>object('#'+id),querySelectorAll:q=>lists[q]||[]})
global.innerHeight=900;global.window=Object.assign(fixture('window'),{scrollTo(){}})
global.location={hash:''}
object('#count').dataset.original=String(items.length)
require('../assets/academic/site.js')
function jump(key){location.hash='#'+key;window.fire('hashchange');for(const s of ['home','cv','publications'])assert.equal(object('#'+s).hidden,s!==key)}
jump('publications')
function find(q,year='',kind=''){
  object('#query').value=q;object('#year').value=year;object('#kind').value=kind
  object('#query').fire('input')
  return records.filter(r=>!r.hidden)
}
assert.equal(find('').length,items.length)
assert.equal(find('DWM RO','2025','Preprint').length,1)
assert.equal(find('DWM RO','2025','Journal').length,0)
assert.equal(object('#empty').hidden,false)
object('#reset').fire('click')
assert.equal(object('#empty').hidden,true)
assert.equal(find('LAMeTA').length,1)
for(const year of years) for(const kind of ['Journal','Conference','Preprint']){
  assert.equal(find('',year.id,kind).length,items.filter(p=>p.kind===kind&&String(p.year)===year.id).length)
}
jump('cv');jump('home')
for(const b of buttons){
  b.fire('click')
  assert.equal(object('dialog').open,true)
  assert.equal(object('#large').src,object('#'+b.dataset.figure).src)
  object('#close-figure').onclick()
  assert.equal(object('dialog').open,false)
}
object('#more-news').fire('click');assert(extras.every(e=>!e.hidden))
object('#more-news').fire('click');assert(extras.every(e=>e.hidden))
console.log('Unit checks passed for view switching, archive search, all year and type combinations, figure dialogs and news.')

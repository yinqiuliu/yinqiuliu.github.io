// Offline unit tests using DOM stubs. No browser or network needed.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const items=require('./scholar.json')
function fixture(id,data={}){
  const e={id,dataset:data,value:'',handlers:{},attributes:{},hidden:false,textContent:'',style:{},
    addEventListener(t,cb){this.handlers[t]=cb},
    fire(t,details={}){this.handlers[t]?.({currentTarget:this,target:this,preventDefault(){},...details})},
    classList:{toggle(){},contains(){return false}},children:[],append(...els){this.children.push(...els)},replaceChildren(){this.children=[]},
    closest(){return null},select(){this.selected=true},
    get hash(){return this._hash || this.href || ''}, set hash(h){this._hash=h},
    click(){
      this.fire('click')
      if(this.href && this.href!==location.hash){location.hash=this.href;window.fire('hashchange')}
    },
    setAttribute(k,v){this.attributes[k]=v},getAttribute(k){return this.attributes[k]},removeAttribute(k){delete this.attributes[k]},
    focus(){this.focused=true},scrollIntoView(){this.scrolled=true},getBoundingClientRect(){return {top:this.top??20}},
    showModal(){this.open=true},close(){this.open=false;this.fire('close')},
    querySelector(s){return s==='.record:not([hidden])'?records.find(r=>r.dataset.year===this.id&&!r.hidden):object(s)}
  }
  return e
}
const map=new Map()
function object(key){if(key==='dialog[open]')return [object('#viewer'),object('#site-search')].find(e=>e.open);if(!map.has(key))map.set(key,fixture(key.replace(/^#/,'')));return map.get(key)}
const records=items.map(row=>Object.assign(fixture('',{year:String(row.year),kind:row.kind}),{textContent:[row.title,row.authors,row.venue,row.label].join(' ')}))
const years=Array.from(new Set(records.map(r=>r.dataset.year)),x=>fixture(x))
const buttons=require('./identity.json').selected.map(r=>{let name='art-'+r.fig,thumb=object('#'+name);thumb.alt=r.caption;thumb.src=r.fig+'.webp';thumb.dataset.credit=r.source;thumb.closest=()=>object('article');return fixture('',{figure:name})})
const extras=[fixture('a'),fixture('b')]
const papers=require('./identity.json').selected.map(r=>Object.assign(object('#paper-'+r.fig),{dataset:{venue:r.label}}))
const anchors=papers.map(p=>Object.assign(fixture(''),{hash:'#'+p.id}))
const tabs=['about','research','publications','service','honors']
const sections=tabs.map((tab,i)=>Object.assign(fixture(tab,{tab}),{top:130+i*550}))
const nav=tabs.map(tab=>fixture(tab,{for:tab}))
const lists={'.record':records,'.yearblock':years,'[data-figure]':buttons,'#news .extra':extras,
  '.paper[data-venue]':papers,'a[href^="#paper-"]':anchors,'nav a':nav,'.bodycol section[data-tab]':sections}
global.document=Object.assign(fixture('root'),{createElement:fixture,body:{dataset:{page:'preview'}},documentElement:{scrollHeight:3000},querySelector:object,getElementById:id=>object('#'+id),querySelectorAll:q=>lists[q]||[]})
global.innerHeight=900;global.window=Object.assign(fixture('window'),{scrollY:0,scrollTo(){this.scrollY=0}})
global.location={hash:''}
object('#count').dataset.original=String(items.length)
object('header').offsetHeight=90
object('#venue-control').hidden=true
object('#site-results').querySelector=()=>object('#site-results').children[0]?.children[0]
records.forEach((el,i)=>{el.id='record-'+i;map.set('#'+el.id,el)})
const siteIndex=[
  ...Array.from({length:8},(_,i)=>({title:'Section '+i,url:'#about',detail:'Home',terms:i===0?'SEED':''})),
  {title:'<b>SEED</b>',detail:'IEEE INFOCOM',terms:'café',url:'#paper-seed'},
  ...records.map((r,i)=>({title:'Archive paper '+i,detail:'By Yinqiu Liu',terms:'unique'+i+'end',url:'#'+r.id}))
]
object('#site-index').textContent=JSON.stringify(siteIndex)
require('../assets/academic/site.js')
function jump(key){location.hash='#'+key;window.fire('hashchange');for(const s of ['home','cv','publications'])assert.equal(object('#'+s).hidden,s!==key)}
function active(){return nav.filter(a=>a.getAttribute('aria-current')).map(a=>a.id)}
assert.deepEqual(active(),['about'])
sections[1].top=151
window.scrollY=10;window.fire('scroll');assert.deepEqual(active(),['about'])
sections[1].top=150
window.fire('scroll');assert.deepEqual(active(),['research'])
window.scrollY=2100;window.fire('scroll');assert.deepEqual(active(),['honors'])
window.scrollY=0;window.fire('scroll');assert.deepEqual(active(),['about'])
const venue=object('#venue-filter')
assert.equal(object('#venue-control').hidden,false)
function choose(label){
  venue.value=label;venue.fire('change')
  let count=0
  for(const p of papers){
    assert.equal(p.hidden,!!label && p.dataset.venue!==label)
    if(!p.hidden)count++
  }
  assert.equal(object('#venue-status').textContent,count+' of '+papers.length+' selected publications')
}
for(const label of new Set(papers.map(p=>p.dataset.venue)))choose(label)
choose('')
choose('JSAC')
location.hash='#paper-jsac';window.fire('hashchange')
assert.equal(venue.value,'JSAC')
const target=object('#paper-seed')
assert(target.hidden)
location.hash='#paper-seed';window.fire('hashchange')
assert(!target.hidden && target.scrolled && !venue.value)
choose('ToN');target.scrolled=false
anchors.find(a=>a.hash===location.hash).fire('click')
assert(!target.hidden && target.scrolled && !venue.value)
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
  const count=items.filter(p=>p.kind===kind&&String(p.year)===year.id).length
  assert.equal(find('',year.id,kind).length,count)
  assert.equal(find(kind,year.id,kind).length,count)
}
jump('cv');jump('home')
for(const b of buttons){
  b.fire('click')
  assert.equal(object('#viewer').open,true)
  assert.equal(object('#large').src,object('#'+b.dataset.figure).src)
  object('#close-figure').onclick()
  assert.equal(object('#viewer').open,false)
}
object('#more-news').fire('click');assert(extras.every(e=>!e.hidden))
object('#more-news').fire('click');assert(extras.every(e=>e.hidden))
const modal=object('#site-search'), input=object('#site-query'), results=object('#site-results')
const type=q=>{input.value=q;input.fire('input')}
const shortcut={key:'/',target:fixture('body')}
document.fire('keydown',{key:'/',target:{closest:()=>true}})
assert(!modal.open)
document.fire('keydown',shortcut)
assert(modal.open && input.focused && input.selected)
assert.equal(results.children.length,8)
assert.equal(object('#search-status').textContent,'Jump to a section')
type('seed')
assert.equal(results.children.length,2)
assert.equal(results.children[0].children[0].href,'#paper-seed')
assert.equal(results.children[1].children[0].href,'#about')
type('UnmatchedXYZ')
assert.equal(results.children.length,0)
input.fire('keydown',{key:'Enter'})
assert(modal.open)
type('Archive Liu')
assert.equal(results.children.length,10)
assert(object('#search-status').textContent.includes(String(items.length)))
type('cafe infocom')
assert.equal(results.children.length,1)
assert.equal(results.children[0].children[0].children[0].textContent,'<b>SEED</b>')
choose('ToN')
input.fire('keydown',{key:'Enter'})
assert(!modal.open && !target.hidden && location.hash==='#paper-seed')
object('#open-search').click()
assert.equal(input.value,'')
object('#close-search').click()
assert(!modal.open)
for(let i=0;i<2;i++){
  find('nothingMatchesThis')
  assert(records[0].hidden)
  object('#open-search').click()
  type('unique0end')
  results.children[0].children[0].click()
  assert(!modal.open && !records[0].hidden && records[0].scrolled && !object('#publications').hidden)
  assert.equal(location.hash,'#record-0')
  assert.equal(object('#query').value,'')
}
console.log('Checks passed for section navigation, venue filters, paper links, site and archive search, year/type filters, figures and news.')

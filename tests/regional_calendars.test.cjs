const test = require('node:test');
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const fs = require('node:fs');
const vm = require('node:vm');
const path = __dirname+'/../src/calendars/';
const ccCalendars = Object.fromEntries(fs.readdirSync(path).filter(f=>f.endsWith('.json'))
  .map(file => [file.slice(0,-5),JSON.parse(fs.readFileSync(path+file,'utf8'))]));
const web = vm.createContext({ccCalendars});
vm.runInContext(fs.readFileSync(__dirname + '/../scripts/holidays.js', 'utf8'),web);

const phpScript = String.raw`
require 'src/lib/Theme.php';
[$year,$cases]=json_decode(stream_get_contents(STDIN),true);
foreach($cases as [$region,$skip]) {
    $cfg=['region'=>$region,'holidaySkip'=>$skip] + \CrimsonCore\DEFAULTS;
    if(!\CrimsonCore\validate($cfg)) throw new Exception($region.$skip);
    $days=[];
    for($date=new DateTimeImmutable("$year-01-01"); (int)$date->format('Y')===$year; $date=$date->modify('+1 day')){
        $id=\CrimsonCore\loginHoliday($date,$cfg);
        if($id)$days[$date->format('Y-m-d')]=$id;
    }
    $results[]=(object)$days;
}
echo json_encode($results);`;
function parity(year, cases) {
  const login = JSON.parse(execFileSync('php',['-r',phpScript],{
    cwd:__dirname+'/..', encoding:'utf8', input: JSON.stringify([year,cases]), maxBuffer:16*1024*1024
  }));
  for (const [i,[region,skip]] of cases.entries()) {
    const days = {};
    for(let d=new Date(Date.UTC(year,0,1));d.getUTCFullYear()===year;d.setUTCDate(d.getUTCDate()+1)){
      const key = web.holidayOn(year,d.getUTCMonth()+1,d.getUTCDate(),region,skip);
      if(key) days[d.toISOString().slice(0,10)] = key;
    }
    assert.deepEqual(days,login[i],[year,region,skip].join(' '));
  }
}

test('regional calendar integrity, dates, areas and server/browser parity',()=>{
  assert.equal(Object.keys(ccCalendars).length,32);
  const national=[], local=[];
  for(const [region,data] of Object.entries(ccCalendars)){
    assert.equal(region,data.region);
    national.push([region,'']);
    for(const area of Object.keys(data.areas)) local.push([region,JSON.stringify({[region]:{area}})]);
    for(const event of data.events){
      for(const area of event.areas||[]) assert.ok(data.areas[area], area);
      for(let year=2024;year<=2050;year++){
        const date=web.holidayDate(event.date,year);
        if(date===0) continue;
        const day=new Date(Date.UTC(year,Math.floor(date/100)-1,date%100));
        assert.equal((day.getUTCMonth()+1)*100+day.getUTCDate(),date,region+' '+event.id+' '+year);
      }
    }
  }
  assert.ok(local.length>=180);
  for(const year of [2024,2027,2033,2050]) parity(year,national);
  parity(2027,local);
});

test('categories, overrides, observed dates, multiple days and priority agree',()=>{
  const select = (region, day, prefs={})=>web.holidayOn(2027,Math.floor(day/100),day%100,region,JSON.stringify({[region]:prefs}));
  assert.equal(select('us',704,{mode:'observed'}),null);
  assert.equal(select('us',705,{mode:'observed'}),'fourth');
  assert.equal(select('us',704,{mode:'both'}),'fourth');
  assert.equal(select('us',1231,{mode:'both'}),'newyear');
  assert.equal(select('us',1224,{mode:'observed'}),'christmas');
  assert.equal(select('us',1224,{mode:'observed',off:'christmas'}),'eve');
  assert.equal(select('us',422),null);
  assert.equal(select('us',422,{groups:''}),'earthday');
  assert.equal(select('us',422,{on:'earthday'}),'earthday');
  assert.equal(select('us',704,{groups:'national,international'}),null);
  assert.equal(select('us',704,{groups:'national',on:'fourth'}),'fourth');
  assert.equal(select('cn',208),'lunar');
  assert.equal(select('cn',208,{span:'first'}),null);
  assert.equal(select('us',215,{area:'CA'}),ccCalendars.us.events.find(e=>e.id==='ruscasusanbanthonyday').art);
  for (const year of [2027,2028,2033]) {
    parity(year,Object.entries(ccCalendars).flatMap(([region,data])=>
      ['observed','both'].map(mode=>[region,JSON.stringify({[region]:{
        mode,span:mode==='both'?'full':'first',groups:'seasonal,international',on:'peaceday',off:'easter',
        area:Object.keys(data.areas)[0]||''
      }})])));
  }
});
test('reject invalid calendar preferences before any mutation',()=>{
  const bad = [{xx:{}},{ca:{area:'CA'}},{us:{mode:'future'}},{cn:{span:'year'}},
    {gb:{groups:'bad'}},{us:{on:'fourth',off:'fourth'}},{us:{off:'canada'}},{us:{on:'bogus'}},
    {au:{off:'easter,easter'}},{us:{groups:true}},{us:{command:'wrong'}}];
  const check = String.raw`
    require 'src/lib/Theme.php';
    foreach(json_decode(stream_get_contents(STDIN),false) as $row) {
      if(\CrimsonCore\validate(['holidaySkip'=>json_encode($row)] + \CrimsonCore\DEFAULTS)) exit(1);
    }
  `;
  execFileSync('php',['-r',check],{cwd:__dirname+'/..',input:JSON.stringify(bad)});
});

const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
const source=fs.readFileSync(require('node:path').join(__dirname,'../studio/static/app.js'),'utf8');
const context=vm.createContext({});
vm.runInContext(source.slice(source.indexOf('function projectDownloadName('),source.indexOf('async function saveProject()')),context);

test('project filenames preserve the visible title and one extension',()=>{
  for(const [title,expected] of [['Mi estudio','Mi estudio.trazo'],['  Maniquí · sesión 2  ','Maniquí · sesión 2.trazo'],['Mi estudio.trazo','Mi estudio.trazo'],['Mi estudio.TRAZO','Mi estudio.trazo']])assert.equal(context.projectDownloadName(title),expected);
});

test('project filenames handle unsupported filename characters and empty titles',()=>{
  for(const [title,expected] of [['A/B: prueba?','A-B- prueba-.trazo'],['Nombre. ','Nombre.trazo'],['   ','Sin título.trazo'],[undefined,'Sin título.trazo'],['CON','_CON.trazo'],['com1','_com1.trazo']])assert.equal(context.projectDownloadName(title),expected);
  assert.equal(context.projectDownloadName('x'.repeat(140)),'x'.repeat(120)+'.trazo');
});

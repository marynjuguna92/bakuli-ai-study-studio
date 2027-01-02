const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');

function workspace() {
  const fields=new Map(), storage=new Map();
  const el=id=>{
    if (!fields.has(id)) fields.set(id,{value:'',hidden:true,addEventListener(){}});
    return fields.get(id);
  };
  const context=vm.createContext({
    el, localMaterialId:null, revisionMode:false, warnMemory(){},
    localStorage:{getItem:key=>storage.get(key),setItem:(key,value)=>storage.set(key,value)}
  });
  vm.runInContext(fs.readFileSync('bakuli/static/workspace-memory.js','utf8'),context);
  return {el,run:code=>vm.runInContext(code,context)};
}

test('study drafts are restored separately for each material',()=>{
  const {el,run}=workspace();
  run("localMaterialId='first'; selectWorkspaceMaterial('first')");
  el('question').value='First question'; el('goal').value='explain';
  run("saveWorkspaceDraft(); localMaterialId='second'; selectWorkspaceMaterial('second')");
  assert.equal(el('question').value,'');
  el('question').value='Second question'; run('saveWorkspaceDraft()');
  run("localMaterialId='first'; selectWorkspaceMaterial('first')");
  assert.equal(el('question').value,'First question');
  assert.equal(el('goal').value,'explain');
});

test('removing a material forgets its draft and resume selection',()=>{
  const {run}=workspace();
  run("localMaterialId='first'; selectWorkspaceMaterial('first'); saveWorkspaceDraft(); forgetWorkspaceMaterial('first')");
  assert.equal(run('readWorkspace().lastId'),null);
  assert.equal(run("readWorkspace().drafts.first"),undefined);
});

test('note revision does not overwrite the document draft',()=>{
  const {el,run}=workspace();
  run("localMaterialId='first'; selectWorkspaceMaterial('first')");
  el('question').value='Document question'; run('saveWorkspaceDraft()');
  run('revisionMode=true'); el('question').value='Notes question'; run('saveWorkspaceDraft()');
  run("selectWorkspaceMaterial('first')");
  assert.equal(el('question').value,'Document question');
});

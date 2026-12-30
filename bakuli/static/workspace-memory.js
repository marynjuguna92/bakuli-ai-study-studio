/* Resume a learner's work in this browser without copying document files. */
const workspaceKey='bakuli-workspace-v1';
function readWorkspace() {
  try {
    const saved=JSON.parse(localStorage.getItem(workspaceKey) || '{}');
    return {lastId:saved.lastId || null, drafts:saved.drafts || {}};
  } catch { warnMemory(); return {lastId:null,drafts:{}}; }
}
function writeWorkspace(workspace) {
  try { localStorage.setItem(workspaceKey,JSON.stringify(workspace)); }
  catch { warnMemory(); }
}
function selectWorkspaceMaterial(id) {
  const workspace=readWorkspace();
  const draft=workspace.drafts[id] || {};
  el('question').value=draft.question || '';
  el('goal').value=['practice','recall','explain','plan'].includes(draft.goal) ? draft.goal : 'practice';
  workspace.lastId=id;
  writeWorkspace(workspace);
  el('continue-card').hidden=true;
}
function saveWorkspaceDraft() {
  if (!localMaterialId || revisionMode) return;
  const workspace=readWorkspace();
  workspace.lastId=localMaterialId;
  workspace.drafts[localMaterialId]={question:el('question').value,goal:el('goal').value};
  writeWorkspace(workspace);
}
function forgetWorkspaceMaterial(id) {
  const workspace=readWorkspace();
  delete workspace.drafts[id];
  if (workspace.lastId===id) workspace.lastId=null;
  writeWorkspace(workspace);
  el('continue-card').hidden=true;
}
async function showWorkspaceResume() {
  const workspace=readWorkspace();
  if (!workspace.lastId) return;
  try {
    const [material,lessons,notes]=await Promise.all([
      StudyMemory.get('materials',workspace.lastId),StudyMemory.all('lessons'),StudyMemory.all('notes')
    ]);
    if (!material || currentDocument) return;
    const recent=lessons.filter(l=>l.materialId===material.id).sort((a,b)=>b.date.localeCompare(a.date))[0];
    const count=notes.filter(n=>n.materialId===material.id).length;
    el('continue-title').textContent=material.title;
    el('continue-detail').textContent=count+' notes · '+(recent ?
      'Last studied '+new Date(recent.date).toLocaleDateString() : 'No practice sessions yet');
    el('continue-study').onclick=run(()=>openMaterial(material));
    el('continue-card').hidden=false;
  } catch { warnMemory(); }
}
el('question').addEventListener('input',saveWorkspaceDraft);
el('goal').addEventListener('change',saveWorkspaceDraft);
showWorkspaceResume();

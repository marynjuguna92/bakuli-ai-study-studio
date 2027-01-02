/* Document-specific notes and revision, stored in the browser library. */
let deskView = 'document';
let editingNoteId = null;
let draftDirty = false;
let draftTimer = null;
let draftWrites = Promise.resolve();
let noteLoadVersion = 0;
let noteRecords = [];

function noteStatus(message, error=false, reveal=true) {
  showNotice('note-status',message,error,reveal);
}
function queueDraftWrite() {
  if (!localMaterialId || !draftDirty) return draftWrites;
  const id=localMaterialId, title=el('note-title').value, body=el('note-body').value;
  const editingId=editingNoteId;
  draftDirty=false;
  draftWrites=draftWrites.catch(()=>{}).then(() => StudyMemory.put('drafts',
    {id,title,body,editingId,updatedAt:new Date().toISOString()})).then(()=>{
      if (localMaterialId===id && deskView==='notes' && !draftDirty) noteStatus('Draft saved in this browser.',false,false);
    }).catch(() => {
      if (localMaterialId===id) draftDirty=true;
      warnMemory();
    });
  return draftWrites;
}
async function flushNoteDraft() {
  clearTimeout(draftTimer); draftTimer=null;
  await queueDraftWrite();
}
function scheduleDraft() {
  draftDirty=true;
  noteStatus('Saving draft…',false,false);
  clearTimeout(draftTimer);
  draftTimer=setTimeout(queueDraftWrite,400);
}
function resetEditor() {
  editingNoteId=null; draftDirty=false;
  el('note-title').value=''; el('note-body').value='';
  el('save-note').textContent='Save note'; el('cancel-note').hidden=true;
}
function setDeskVisibility(mode) {
  deskView=mode;
  const notes=mode==='notes';
  el('document-toolbar').hidden=notes;
  el('document-content').hidden=notes;
  el('notes-desk').hidden=!notes;
  el('read-tab').classList.toggle('active',!notes);
  el('notes-tab').classList.toggle('active',notes);
  el('read-tab').setAttribute('aria-pressed',String(!notes));
  el('notes-tab').setAttribute('aria-pressed',String(notes));
  if (notes) {
    el('toggle-document-format').hidden=true;
    releaseDocumentUrl();
    el('document-content').replaceChildren();
    loadNotes();
  } else {
    renderDocument();
  }
}
async function refreshNoteCount() {
  const id=localMaterialId;
  try {
    const notes=await StudyMemory.all('notes');
    if (id===localMaterialId) el('notes-count').textContent=notes.filter(n=>n.materialId===id).length;
  } catch { warnMemory(); }
}
async function loadNotes() {
  const id=localMaterialId, version=++noteLoadVersion;
  if (!id) return;
  resetEditor(); noteStatus('');
  try {
    const [all,draft]=await Promise.all([StudyMemory.all('notes'),StudyMemory.get('drafts',id)]);
    if (id!==localMaterialId || version!==noteLoadVersion || deskView!=='notes') return;
    noteRecords=all.filter(n=>n.materialId===id).sort((a,b)=>b.updatedAt.localeCompare(a.updatedAt));
    renderNotes();
    if (draft) {
      editingNoteId=draft.editingId || null;
      el('note-title').value=draft.title || ''; el('note-body').value=draft.body || '';
      if (editingNoteId) { el('save-note').textContent='Update note'; el('cancel-note').hidden=false; }
      noteStatus('Draft restored.',false,false);
    }
  } catch { warnMemory(); noteStatus('Notes could not be loaded.',true); }
}
function renderNotes() {
  const list=el('notes-list'); list.replaceChildren();
  el('notes-count').textContent=noteRecords.length;
  el('revise-notes').disabled=!noteRecords.length;
  if (!noteRecords.length) { empty(list,'No notes yet. Save your first note for this document.'); return; }
  noteRecords.forEach(note=>{
    const card=document.createElement('article'); card.className='note-card';
    const title=document.createElement('h4'); title.textContent=note.title;
    const date=document.createElement('small'); date.textContent=new Date(note.updatedAt).toLocaleDateString();
    const body=document.createElement('p'); body.textContent=note.body;
    const actions=document.createElement('div'); actions.className='note-actions';
    actions.append(action('Edit',()=>editNote(note),'text-button'),
      action('Remove',()=>removeNote(note),'text-button'));
    card.append(title,date,body,actions); list.append(card);
  });
}
async function editNote(note) {
  await flushNoteDraft();
  if ((el('note-title').value || el('note-body').value) &&
      !window.confirm('Replace the current draft with this note?')) return;
  editingNoteId=note.id; el('note-title').value=note.title; el('note-body').value=note.body;
  el('save-note').textContent='Update note'; el('cancel-note').hidden=false;
  draftDirty=true; await flushNoteDraft();
  noteStatus('Editing note.'); el('note-body').focus();
}
async function removeNote(note) {
  if (!window.confirm('Remove this note from this browser?')) return;
  await flushNoteDraft();
  await StudyMemory.remove('notes',note.id);
  if (editingNoteId===note.id) {
    await StudyMemory.remove('drafts',localMaterialId); resetEditor();
  }
  await loadNotes(); noteStatus('Note removed.');
}
el('note-title').oninput=scheduleDraft;
el('note-body').oninput=scheduleDraft;
el('read-tab').onclick=run(async()=>{ await flushNoteDraft(); setDeskVisibility('document'); });
el('notes-tab').onclick=run(async()=>{
  if (deskView==='notes') return;
  await flushNoteDraft(); setDeskVisibility('notes');
});
el('note-form').onsubmit=run(async()=>{
  const body=el('note-body').value.trim();
  if (!body) { noteStatus('Write something before saving.',true); return; }
  const id=localMaterialId;
  if (!id) return;
  await flushNoteDraft();
  const existing=noteRecords.find(n=>n.id===editingNoteId);
  const title=el('note-title').value.trim() || 'Untitled note';
  const now=new Date().toISOString();
  const note={id:existing?.id || crypto.randomUUID(),materialId:id,title,body,
              createdAt:existing?.createdAt || now,updatedAt:now};
  try {
    await StudyMemory.put('notes',note);
    await StudyMemory.remove('drafts',id);
    resetEditor(); await loadNotes(); noteStatus('Note saved.');
  } catch { warnMemory(); noteStatus('Could not save the note. Please try again.',true); }
});
el('cancel-note').onclick=run(async()=>{
  await flushNoteDraft();
  await StudyMemory.remove('drafts',localMaterialId);
  resetEditor(); noteStatus('Edit cancelled.');
});
el('revise-notes').onclick=run(async()=>{
  const current=studyContext();
  await flushNoteDraft();
  if (!current() || !noteRecords.length || !currentDocument) return;
  const text=noteRecords.map(n=>n.title+'\n'+n.body).join('\n\n');
  if (text.length>200000) throw new Error('These notes exceed the study material limit.');
  const data=await request('/api/materials/restore',json({
    title:currentDocument.title+' · Notes',text
  }));
  if (!current()) return;
  resetStudy();
  materialId=data.material_id; materialTitle=data.title; revisionMode=true;
  el('material').textContent='Revising notes · '+currentDocument.title;
  el('revision-banner').hidden=false; el('lesson').hidden=true;
  el('goal').value='practice';
  const topic=noteRecords[0].title==='Untitled note' ?
    noteRecords[0].body.split(/\s+/).slice(0,6).join(' ') : noteRecords[0].title;
  el('question').value='Explain '+topic.replace(/[.!?]+$/,'');
  el('question').focus();
});
el('exit-revision').onclick=run(async()=>{
  const current=studyContext();
  if (!currentDocument) return;
  const data=await request('/api/materials/restore',json({title:currentDocument.title,text:currentDocument.text}));
  if (!current()) return;
  resetStudy();
  materialId=data.material_id; materialTitle=currentDocument.title; revisionMode=false;
  selectWorkspaceMaterial(localMaterialId);
  el('material').textContent='Ready · '+currentDocument.title;
  el('revision-banner').hidden=true; el('lesson').hidden=true;
});
window.addEventListener('pagehide',()=>{ flushNoteDraft(); });

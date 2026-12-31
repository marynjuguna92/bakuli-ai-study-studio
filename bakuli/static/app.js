const el = id => document.getElementById(id);
let materialId = null;
let localMaterialId = null;
let materialTitle = '';
let lessonId = null;
let currentLesson = null;
let savedMaterials = [];
let currentDocument = null;
let documentUrl = null;
let textView = false;
let revisionMode = false;

async function request(path, options = {}) {
  el('error').textContent = '';
  let response, data;
  try {
    response = await fetch(path, {method:'POST', ...options});
    data = await response.json();
  } catch {
    throw new Error('No readable response from the server. Check your connection and try again.');
  }
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Please check your input.');
  return data;
}
function json(data) { return {headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)}; }
function run(action) { return async event => {
  event?.preventDefault();
  try { await action(); } catch (error) { el('error').textContent = error.message; }
}; }
function warnMemory() {
  el('memory-warning').hidden = false;
  el('memory-warning').textContent = 'Browser storage is unavailable. This session can continue, but its memory may not be saved.';
}
async function remember(store, value) {
  try { await StudyMemory.put(store, value); } catch { warnMemory(); }
}
function view(name) {
  const labels = {studio:'Study studio',library:'My library',progress:'My progress'};
  document.querySelectorAll('.view').forEach(panel => { panel.hidden = panel.id !== name+'-view'; });
  document.querySelectorAll('.nav-item').forEach(button => {
    const active = button.dataset.view === name;
    button.classList.toggle('active', active);
    if (active) button.setAttribute('aria-current','page'); else button.removeAttribute('aria-current');
  });
  el('view-label').textContent = labels[name];
  if (name === 'library') refreshLibrary();
  if (name === 'progress') refreshProgress();
}
document.querySelectorAll('[data-view]').forEach(button => {
  button.onclick = () => view(button.dataset.view);
});
document.querySelectorAll('[data-source]').forEach(button => {
  button.onclick = () => {
    const file = button.dataset.source === 'file';
    el('file-source').hidden = !file;
    el('url-source').hidden = button.dataset.source !== 'url';
    el('discover-source').hidden = button.dataset.source !== 'discover';
    document.querySelectorAll('[data-source]').forEach(tab => tab.classList.toggle('active', tab === button));
  };
});
async function setMaterial(data, savedId = null, originalFile = null) {
  const pendingQuestion=!localMaterialId ? el('question').value : '';
  const pendingGoal=el('goal').value;
  await flushNoteDraft();
  closeActiveRecall();
  el('ask-status').textContent='';
  revisionMode = false;
  el('revision-banner').hidden = true;
  materialId = data.material_id;
  materialTitle = data.title;
  localMaterialId = savedId || data.material_id;
  selectWorkspaceMaterial(localMaterialId);
  if (pendingQuestion && !savedId) {
    el('question').value=pendingQuestion; el('goal').value=pendingGoal; saveWorkspaceDraft();
  }
  el('material').textContent = 'Ready · ' + data.title;
  el('askbutton').disabled = false;
  el('lesson').hidden = true;
  currentDocument = {title:data.title, text:data.text, file:originalFile};
  el('document-original').replaceChildren();
  el('open-document').hidden = false;
  textView = false;
  if (!savedId) {
    await remember('materials', {id:localMaterialId, title:data.title, text:data.text,
      addedAt:new Date().toISOString(), characters:data.characters, file:originalFile});
    await refreshLibrary();
  }
  showDocument();
}
function releaseDocumentUrl() {
  if (documentUrl) { URL.revokeObjectURL(documentUrl); documentUrl=null; }
}
function documentFormat() {
  const file=currentDocument?.file;
  const name=(file?.name || currentDocument?.title || '').toLowerCase();
  if (file && name.endsWith('.pdf')) return 'pdf';
  if (file && /\.(png|jpe?g)$/.test(name)) return 'image';
  return 'text';
}
function renderDocument() {
  if (!currentDocument) return;
  releaseDocumentUrl();
  const content=el('document-content'); content.replaceChildren();
  const format=documentFormat();
  el('document-title').textContent=currentDocument.title;
  el('document-type').textContent=textView || format==='text' ? 'Text view' :
    (format==='pdf' ? 'PDF document' : 'Image');
  el('toggle-document-format').hidden=format==='text';
  el('toggle-document-format').textContent=textView ? 'View original' : 'Read extracted text';
  if (!textView && (format==='pdf' || format==='image')) {
    documentUrl=URL.createObjectURL(currentDocument.file);
    if (format==='pdf') {
      const frame=document.createElement('iframe');
      frame.title='PDF viewer · '+currentDocument.title; frame.src=documentUrl;
      content.append(frame);
    } else {
      const image=document.createElement('img'); image.alt=currentDocument.title;
      image.src=documentUrl; content.append(image);
    }
  } else {
    const text=document.createElement('div'); text.className='document-text';
    text.textContent=(currentDocument.text || '').replace(/\f/g,'\n\n');
    content.append(text);
  }
  content.scrollTop=0;
}
function showDocument() {
  if (!currentDocument) return;
  el('studio-grid').classList.remove('recalling');
  el('document-panel').hidden=false;
  el('studio-grid').classList.add('reading');
  document.querySelector('.source-card').classList.remove('changing');
  el('change-source').hidden=false;
  el('change-source').textContent='Change source';
  el('source-title').textContent='Current source';
  el('open-document').textContent='▤ Document open';
  setDeskVisibility('document');
  refreshNoteCount();
}
async function closeDocument() {
  await flushNoteDraft();
  el('document-panel').hidden=true;
  el('studio-grid').classList.remove('reading');
  document.querySelector('.source-card').classList.remove('changing');
  el('change-source').hidden=true;
  el('source-title').textContent='Add a source';
  el('open-document').textContent='▤ View document in studio';
  el('document-content').replaceChildren();
  releaseDocumentUrl();
}
el('open-document').onclick=() => { showDocument(); el('document-panel').scrollIntoView({behavior:'smooth',block:'nearest'}); };
el('close-document').onclick=closeDocument;
el('toggle-document-format').onclick=() => { textView=!textView; renderDocument(); };
el('change-source').onclick=() => {
  const card=document.querySelector('.source-card');
  const changing=card.classList.toggle('changing');
  el('change-source').textContent=changing ? 'Cancel change' : 'Change source';
  el('source-title').textContent=changing ? 'Add a source' : 'Current source';
};
window.addEventListener('pagehide',releaseDocumentUrl);
el('file').onchange = () => { el('upload-success').hidden = true; };
el('upload').onclick = run(async () => {
  el('upload-success').hidden = true;
  const file = el('file').files[0];
  if (!file) throw new Error('Choose a file first.');
  const body = new FormData(); body.append('file',file);
  await setMaterial(await request('/api/materials/file',{body}),null,file);
  el('upload-success').hidden = false;
});
el('addurl').onclick = run(async () => {
  await setMaterial(await request('/api/materials/url',json({url:el('url').value})));
});
el('sample').onclick = run(async () => { await setMaterial(await request('/api/sample')); });

function renderQuiz(quiz) {
  el('prompt').textContent = quiz.prompt;
  el('options').replaceChildren();
  quiz.options.forEach((option,index) => {
    const label=document.createElement('label'); const input=document.createElement('input');
    input.type='radio'; input.name='answer'; input.value=index; input.required=true;
    label.append(input,document.createTextNode(' '+option)); el('options').append(label);
  });
}
function renderSections(sections) {
  el('explanation').replaceChildren();
  sections.forEach(section => {
    const block=document.createElement('section');
    const heading=document.createElement('h4'); heading.textContent=section.title;
    const paragraph=document.createElement('p'); paragraph.textContent=section.text;
    const citation=document.createElement('span'); citation.className='citation'; citation.textContent=section.source_id;
    block.append(heading,paragraph,citation); el('explanation').append(block);
  });
}
const activityMessages = {
  explain:'Preparing your explanation...',
  practice:'Generating your practice question...',
  plan:'Preparing your learning recommendation...',
  recall:'Preparing your active recall prompt...',
  answer:'Evaluating your answer...',
  compare:'Comparing your answer with the source...'
};
let processing = false;
function agentSubmit(activity, errorId, action) {
  return run(async () => {
    if (processing) return;
    processing = true;
    const status = el('processing');
    const controls = document.querySelectorAll('#ask :enabled, #quiz :enabled, #recall-submit:enabled');
    try {
      el(errorId).textContent = '';
      status.textContent = 'Mariposa · ' + activityMessages[activity || el('goal').value];
      controls.forEach(control => { control.disabled = true; });
      await action();
    } catch (error) {
      el(errorId).textContent = error.message;
    } finally {
      controls.forEach(control => { control.disabled = false; });
      status.textContent = '';
      processing = false;
    }
  });
}

el('ask').onsubmit = agentSubmit(null, 'ask-status', async () => {
  if (!materialId) {
    el('ask-status').textContent='Add a study source first, or choose Try sample material. Your question will be kept.';
    el('source-title').scrollIntoView({behavior:'smooth',block:'center'});
    return;
  }
  el('quiz-error').textContent = '';
  const question=el('question').value, goal=el('goal').value;
  closeActiveRecall();
  if (goal==='recall') { await startActiveRecall(question); return; }
  let prior={prior_attempts:0,prior_correct:0};
  try {
    const records=await StudyMemory.all('lessons');
    records.filter(l=>l.materialId===localMaterialId && Boolean(l.revisionMode)===revisionMode).forEach(l=>{
      prior.prior_attempts+=l.attempts; prior.prior_correct+=l.correct;
    });
  } catch { warnMemory(); }
  const data=await request('/api/learn',json({material_id:materialId,question,goal,...prior}));
  lessonId=data.lesson_id;
  renderSections(data.sections);
  document.querySelector('.source-details').open=false;
  el('sources').replaceChildren();
  data.sources.forEach(source => {
    const div=document.createElement('div');
    div.textContent=source.id+' · '+source.title+(source.page ? ' · Page '+source.page : '')+' — '+source.text;
    el('sources').append(div);
  });
  el('quiz-area').hidden=!data.quiz; el('quiz').hidden=false;
  if (data.quiz) renderQuiz(data.quiz);
  el('plan-result').hidden=!data.next_activity;
  el('plan-next').textContent=data.next_activity || '';
  el('plan-reason').textContent=data.recommendation_reason || '';
  el('result').hidden=true; el('lesson').hidden=false;
  currentLesson={id:lessonId,materialId:localMaterialId,materialTitle,question,goal,revisionMode,
    date:new Date().toISOString(),attempts:0,correct:0,complete:!data.quiz,nextActivity:data.next_activity || ''};
  await remember('lessons',currentLesson);

});
el('quiz').onsubmit = agentSubmit('answer', 'quiz-error', async () => {
  const selected=document.querySelector('input[name=answer]:checked');
  if (!selected) throw new Error('Choose an answer first.');
  const data=await request('/api/answer',json({lesson_id:lessonId,answer:Number(selected.value)}));
  el('feedback').textContent=data.feedback;
  el('feedback').className=data.correct ? 'feedback-correct' : 'feedback-incorrect';
  el('next').textContent=data.next_activity; el('result').hidden=false;
  if (data.follow_up) {
    renderQuiz(data.follow_up); el('next').textContent='Complete the follow-up question to continue.';
  } else if (data.correct) { el('quiz').hidden=true; }
  else { document.querySelectorAll('input[name=answer]').forEach(input => { input.checked=false; }); }
  if (currentLesson) {
    currentLesson.attempts += 1;
    if (data.correct) currentLesson.correct += 1;
    currentLesson.complete = !data.follow_up && data.correct;
    currentLesson.nextActivity = data.next_activity;
    await remember('lessons',currentLesson);
  }
});

function empty(container, message) {
  const p=document.createElement('p'); p.className='empty'; p.textContent=message; container.append(p);
}
function item(title, detail) {
  const card=document.createElement('article'); card.className='collection-item';
  const heading=document.createElement('h3'); heading.textContent=title;
  const p=document.createElement('p'); p.textContent=detail;
  card.append(heading,p); return card;
}
function action(label, handler, style='soft') {
  const button=document.createElement('button'); button.className=style; button.textContent=label;
  button.onclick=run(handler); return button;
}
async function openMaterial(record, question=null) {
  const restored=await request('/api/materials/restore',json({title:record.title,text:record.text}));
  await setMaterial(restored,record.id,record.file || null);
  if (record.sourceUrl) el('document-original').append(resourceLink(record.sourceUrl,'View original source'));
  el('upload-success').hidden=true;
  if (question!==null) { el('question').value=question; saveWorkspaceDraft(); }
  view('studio');
}
async function refreshLibrary() {
  try {
    const [materials,notes]=await Promise.all([StudyMemory.all('materials'),StudyMemory.all('notes')]);
    savedMaterials=materials.sort((a,b)=>b.addedAt.localeCompare(a.addedAt));
    el('library-count').textContent=savedMaterials.length;
    const list=el('library-list'); list.replaceChildren();
    if (!savedMaterials.length) { empty(list,'Your library is empty. Add a study source in the Study studio.'); return; }
    savedMaterials.forEach(record => {
      const count=notes.filter(note=>note.materialId===record.id).length;
      const card=item(record.title,'Saved '+new Date(record.addedAt).toLocaleDateString()+' · '+count+' notes'+
        (record.sourceKind ? ' · '+record.sourceKind : ''));
      const actions=document.createElement('div'); actions.className='item-actions';
      actions.append(action('Open in studio',()=>openMaterial(record),'primary'),
        action('Open notes',async()=>{ await openMaterial(record); setDeskVisibility('notes'); }),
        action('Remove',async () => {
          if (!window.confirm('Remove this material and its notes from this browser’s library?')) return;
          const notes=await StudyMemory.all('notes');
          for (const note of notes.filter(n=>n.materialId===record.id)) await StudyMemory.remove('notes',note.id);
          await StudyMemory.remove('drafts',record.id);
          await StudyMemory.remove('materials',record.id);
          forgetWorkspaceMaterial(record.id);
          await refreshLibrary();
        }));
      const details=document.createElement('details');
      const summary=document.createElement('summary'); summary.textContent='Read saved text';
      const text=document.createElement('p'); text.className='saved-text'; text.textContent=record.text;
      details.append(summary,text);
      if (record.sourceUrl) details.append(resourceLink(record.sourceUrl,'View original source'));
      card.append(actions,details); list.append(card);
    });
  } catch { warnMemory(); }
}
async function refreshProgress() {
  try {
    const lessons=(await StudyMemory.all('lessons')).sort((a,b)=>b.date.localeCompare(a.date));
    const materials=await StudyMemory.all('materials');
    const attempts=lessons.reduce((sum,l)=>sum+l.attempts,0);
    const correct=lessons.reduce((sum,l)=>sum+l.correct,0);
    const stats=el('progress-stats'); stats.replaceChildren();
    [['Sessions',lessons.length],['Completed',lessons.filter(l=>l.complete).length],
      ['Answer accuracy',attempts ? Math.round(100*correct/attempts)+'%' : '—']].forEach(([label,value]) => {
      const card=document.createElement('div');card.className='stat';
      const strong=document.createElement('strong');strong.textContent=value;
      const caption=document.createElement('span');caption.textContent=label;card.append(strong,caption);stats.append(card);
    });
    const list=el('progress-list');list.replaceChildren();
    if (!lessons.length) { empty(list,'Your study sessions will appear here as you learn.'); return; }
    lessons.forEach(lesson => {
      const detail=lesson.materialTitle+' · '+new Date(lesson.date).toLocaleDateString()+
        (lesson.attempts ? ' · '+lesson.correct+'/'+lesson.attempts+' answers correct' : '');
      const card=item(lesson.question,detail);
      const actions=document.createElement('div');actions.className='item-actions';
      const material=materials.find(m=>m.id===lesson.materialId);
      if (material) actions.append(action('Revisit',async()=>{
        await openMaterial(material,lesson.question);
        if (lesson.goal==='recall') { el('goal').value='recall'; saveWorkspaceDraft(); }
      },'primary'));
      if (lesson.selfAssessment) {
        const detail=document.createElement('details');
        const summary=document.createElement('summary'); summary.textContent='Your recall · '+lesson.selfAssessment;
        const answer=document.createElement('p'); answer.textContent=lesson.recallAnswer || '';
        detail.append(summary,answer); card.append(detail);
      }
      actions.append(action('Remove record',async () => {
        if (!window.confirm('Remove this session record from this browser?')) return;
        await StudyMemory.remove('lessons',lesson.id); await refreshProgress();
      }));
      card.append(actions);list.append(card);
    });
  } catch { warnMemory(); }
}
refreshLibrary();

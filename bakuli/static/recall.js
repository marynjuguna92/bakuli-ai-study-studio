let recallSession=null;
function closeActiveRecall() {
  recallSession=null;
  if (el('studio-grid').classList.contains('recalling')) {
    el('studio-grid').classList.remove('recalling');
    if (currentDocument) showDocument();
  }
  el('recall-panel').hidden=true;
  el('recall-plan').hidden=true;
  el('recall-continue').hidden=true;
  el('recall-feedback').hidden=true;
  el('recall-form').hidden=false;
  el('recall-answer').value='';
  el('recall-status').textContent='';
  el('recall-understood').disabled=false; el('recall-review').disabled=false;
}
async function startActiveRecall(question) {
  el('lesson').hidden=true;
  currentLesson=null; lessonId=null;
  const current=studyContext();
  const data=await request('/api/recall/start',json({material_id:materialId,question}));
  if (!current()) return;
  recallSession={id:data.recall_id,question,materialId:localMaterialId,materialTitle,revisionMode};
  el('document-panel').hidden=true;
  el('studio-grid').classList.remove('reading');
  el('studio-grid').classList.add('recalling');
  el('open-document').textContent='▤ View document';
  el('recall-prompt').textContent=data.prompt;
  el('recall-panel').hidden=false;
  el('recall-answer').focus();
}
el('recall-form').onsubmit=agentSubmit('compare', 'recall-status', async ()=>{
  if (!recallSession) return;
  const answer=el('recall-answer').value.trim();
  if (answer.length<10) { showNotice('recall-status','Write a little more first.',true); return; }
  const session=recallSession;
  const data=await request('/api/recall/answer',json({recall_id:recallSession.id,answer}));
  if (session!==recallSession) return;
  session.feedback=data;
  showNotice('recall-verdict','Mariposa’s feedback · '+data.verdict,data.verdict!=='Correct',false);
  el('recall-response').textContent='Your answer · '+answer;
  el('recall-guidance').textContent=data.feedback;
  const list=el('recall-ideas'); list.replaceChildren();
  data.ideas.forEach(idea=>{
    const card=document.createElement('div'); card.className='recall-idea';
    const label=document.createElement('small');
    label.textContent=idea.source_id;
    const text=document.createElement('p'); text.textContent=idea.text;
    card.append(label,text); list.append(card);
  });
  recallSession.answer=answer;
  el('recall-form').hidden=true;
  el('recall-feedback').hidden=false;
  el('recall-verdict').focus();
  el('recall-status').textContent='';
});
async function finishRecall(rating) {
  if (!recallSession || !recallSession.answer || recallSession.saved) return;
  const entry={id:recallSession.id,materialId:recallSession.materialId,
    materialTitle:recallSession.materialTitle,question:recallSession.question,goal:'recall',
    revisionMode:recallSession.revisionMode,date:new Date().toISOString(),attempts:0,correct:0,
    complete:true,selfAssessment:rating,recallAnswer:recallSession.answer,recallFeedback:recallSession.feedback};
  recallSession.saved=true;
  try {
    await StudyMemory.put('lessons',entry);
    if (recallSession?.id!==entry.id) return;
    el('recall-continue').hidden=false;
    el('recall-plan').hidden=false;
    el('recall-plan').onclick=()=>startActivity(entry.question,'plan');
    showNotice('recall-status','Recall reflection saved to My progress.');
    el('recall-understood').disabled=true; el('recall-review').disabled=true;
  } catch {
    if (recallSession?.id!==entry.id) return;
    recallSession.saved=false; warnMemory();
    showNotice('recall-status','Could not save your reflection. Please try again.',true);
  }
}
el('recall-understood').onclick=()=>finishRecall('Could explain it');
el('recall-review').onclick=()=>finishRecall('Needs more practice');

el('recall-continue').onclick=()=>{
  closeActiveRecall();
  el('question').value='';
  saveWorkspaceDraft();
  el('question').focus();
};

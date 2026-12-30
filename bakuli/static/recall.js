let recallSession=null;
function closeActiveRecall() {
  recallSession=null;
  if (el('studio-grid').classList.contains('recalling')) {
    el('studio-grid').classList.remove('recalling');
    if (currentDocument) showDocument();
  }
  el('recall-panel').hidden=true;
  el('recall-feedback').hidden=true;
  el('recall-form').hidden=false;
  el('recall-answer').value='';
  el('recall-status').textContent='';
  el('recall-understood').disabled=false; el('recall-review').disabled=false;
}
async function startActiveRecall(question) {
  el('lesson').hidden=true;
  currentLesson=null; lessonId=null;
  const data=await request('/api/recall/start',json({material_id:materialId,question}));
  recallSession={id:data.recall_id,question,materialId:localMaterialId,materialTitle,revisionMode};
  el('document-panel').hidden=true;
  el('studio-grid').classList.remove('reading');
  el('studio-grid').classList.add('recalling');
  el('open-document').textContent='▤ View document';
  el('recall-prompt').textContent=data.prompt;
  el('recall-panel').hidden=false;
  el('recall-answer').focus();
}
el('recall-form').onsubmit=async event=>{
  event.preventDefault();
  if (!recallSession) return;
  const answer=el('recall-answer').value.trim();
  if (answer.length<10) { el('recall-status').textContent='Write a little more first.'; return; }
  el('recall-submit').disabled=true;
  try {
    const data=await request('/api/recall/answer',json({recall_id:recallSession.id,answer}));
    el('recall-guidance').textContent=data.feedback;
    const list=el('recall-ideas'); list.replaceChildren();
    data.ideas.forEach(idea=>{
      const card=document.createElement('div'); card.className='recall-idea';
      const label=document.createElement('small');
      label.textContent=idea.source_id+' · '+(idea.word_match ? 'Some shared wording' : 'Check this idea');
      const text=document.createElement('p'); text.textContent=idea.text;
      card.append(label,text); list.append(card);
    });
    recallSession.answer=answer;
    el('recall-form').hidden=true;
    el('recall-feedback').hidden=false;
    el('recall-status').textContent='';
  } catch (error) { el('recall-status').textContent=error.message; el('ask-status').textContent=error.message; }
  finally { el('recall-submit').disabled=false; }
};
async function finishRecall(rating) {
  if (!recallSession || !recallSession.answer || recallSession.saved) return;
  const entry={id:recallSession.id,materialId:recallSession.materialId,
    materialTitle:recallSession.materialTitle,question:recallSession.question,goal:'recall',
    revisionMode:recallSession.revisionMode,date:new Date().toISOString(),attempts:0,correct:0,
    complete:true,selfAssessment:rating,recallAnswer:recallSession.answer};
  recallSession.saved=true;
  try {
    await StudyMemory.put('lessons',entry);
    el('recall-status').textContent='Recall reflection saved to My progress.';
    el('recall-understood').disabled=true; el('recall-review').disabled=true;
  } catch {
    recallSession.saved=false; warnMemory();
    el('recall-status').textContent='Could not save your reflection. Please try again.';
  }
}
el('recall-understood').onclick=()=>finishRecall('Could explain it');
el('recall-review').onclick=()=>finishRecall('Needs more practice');

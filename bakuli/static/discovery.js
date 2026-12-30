/* Resource discovery keeps search results separate from the learner's library. */
function resourceLink(url,label) {
  const link=document.createElement('a');
  try {
    const parsed=new URL(url);
    if (!['https:','http:'].includes(parsed.protocol)) throw new Error('Unsupported link');
    link.href=parsed.href;
  } catch { link.textContent=label; return link; }
  link.textContent=label; link.target='_blank'; link.rel='noopener noreferrer';
  return link;
}
function discoveryStatus(message) { el('discover-status').textContent=message; }
async function saveDiscoveredResource(resource, page) {
  const materials=await StudyMemory.all('materials');
  if (materials.some(m=>m.sourceUrl===resource.url)) return 'Already in your library.';
  let text=resource.summary;
  if (page) {
    const data=await request('/api/materials/url',json({url:resource.url}));
    text=data.text;
  }
  const data=await request('/api/materials/restore',json({title:resource.title,text}));
  await StudyMemory.put('materials',{id:data.material_id,title:resource.title,text,
    characters:text.length,addedAt:new Date().toISOString(),sourceUrl:resource.url,
    sourceKind:page ? 'Web page text' : 'Search summary'});
  await refreshLibrary();
  return page ? 'Page text saved to your library.' : 'Summary saved to your library.';
}
function renderDiscoveredResource(resource) {
  const card=document.createElement('article'); card.className='discovery-result';
  const title=document.createElement('h3'); title.textContent=resource.title;
  const meta=document.createElement('small');
  meta.textContent=[resource.source,resource.authors,resource.published].filter(Boolean).join(' · ');
  const reason=document.createElement('p'); reason.textContent=resource.reason;
  const summary=document.createElement('p'); summary.className='resource-summary'; summary.textContent=resource.summary;
  const actions=document.createElement('div'); actions.className='item-actions';
  const status=document.createElement('p'); status.setAttribute('role','status');
  const buttons=[];
  for (const [label,page] of [['Save summary',false],['Save page text',true]]) {
    const button=document.createElement('button'); button.className='soft'; button.textContent=label;
    button.onclick=async()=>{
      buttons.forEach(b=>b.disabled=true); status.textContent='Saving…';
      try { status.textContent=await saveDiscoveredResource(resource,page); }
      catch (error) { status.textContent=error.message || 'Could not save this resource.'; buttons.forEach(b=>b.disabled=false); }
    };
    buttons.push(button); actions.append(button);
  }
  card.append(title,meta,reason,summary,resourceLink(resource.url,'View original source'),actions,status);
  return card;
}
el('discover-form').onsubmit=async event=>{
  event.preventDefault();
  el('discover-search').disabled=true; el('discover-results').replaceChildren();
  discoveryStatus('Searching for study resources…');
  try {
    const data=await request('/api/discover',json({topic:el('discover-topic').value.trim()}));
    const results=data.resources;
    discoveryStatus((data.notice || '')+' '+(results.length ? results.length+' resources found. Review before saving.' :
      'No matching resources found. Try a broader topic.'));
    results.forEach(resource=>el('discover-results').append(renderDiscoveredResource(resource)));
  } catch (error) { discoveryStatus(error.message || 'Search could not finish. Please try again.'); }
  finally { el('discover-search').disabled=false; }
};

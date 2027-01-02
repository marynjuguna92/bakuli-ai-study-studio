/* Study memory stays in this browser on this device. */
const StudyMemory = (() => {
  const connections = new Map();
  function open(store) {
    const notes = store==='notes' || store==='drafts';
    const name = notes ? 'mimi-document-notes' : 'mimi-study-memory';
    if (!connections.has(name)) connections.set(name, new Promise((resolve,reject) => {
      const request=indexedDB.open(name);
      request.onupgradeneeded=()=>{
        const db=request.result;
        (notes ? ['notes','drafts'] : ['materials','lessons']).forEach(table=>{
          if (!db.objectStoreNames.contains(table)) db.createObjectStore(table,{keyPath:'id'});
        });
      };
      request.onsuccess=()=>{
        const db=request.result;
        db.onversionchange=()=>{db.close();connections.delete(name);};
        resolve(db);
      };
      request.onerror=()=>{connections.delete(name);reject(request.error);};
    }));
    return connections.get(name);
  }
  async function run(store, mode, operation) {
    const db=await open(store);
    return new Promise((resolve,reject)=>{
      const transaction=db.transaction(store,mode);
      const request=operation(transaction.objectStore(store));
      transaction.oncomplete=()=>resolve(request.result);
      transaction.onerror=()=>reject(transaction.error);
      transaction.onabort=()=>reject(transaction.error || new Error('Storage transaction ended.'));
    });
  }
  // Check and insert in one transaction so simultaneous tabs cannot save two copies.
  async function addMaterial(record) {
    const db=await open('materials');
    const normalize=text=>text.trim().replace(/\s+/g,' ');
    const content=normalize(record.text);
    return new Promise((resolve,reject)=>{
      const tx=db.transaction('materials','readwrite');
      const table=tx.objectStore('materials');
      const cursor=table.openCursor();
      let duplicate=null;
      cursor.onsuccess=()=>{
        const row=cursor.result;
        if (!row) table.add(record);
        else if (normalize(row.value.text)===content) duplicate=row.value;
        else row.continue();
      };
      tx.oncomplete=()=>resolve(duplicate);
      tx.onabort=()=>reject(tx.error);
    });
  }
  return {
    addMaterial,
    all: store=>run(store,'readonly',table=>table.getAll()),
    get: (store,id)=>run(store,'readonly',table=>table.get(id)),
    put: (store,value)=>run(store,'readwrite',table=>table.put(value)),
    remove: (store,id)=>run(store,'readwrite',table=>table.delete(id))
  };
})();

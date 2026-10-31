// // app/static/js/patch_client.js
// // Minimal optimistic, debounced patch batching client.

// export const UT = {};
// UT.PC = (function () {
//   let datasetId = null;
//   let api = null;
//   let debounceMs = 200;

//   /** queue keyed by rid|col -> last value */
//   const queue = new Map();
//   let t = null;

//   function init(id, opts = {}) {
//     datasetId = id;
//     if (typeof opts.debounceMs === 'number') debounceMs = opts.debounceMs;
//   }

//   function setGridApi(gridApi) {
//     api = gridApi;
//   }

//   function enqueue({ rid, col, value }) {
//     if (!datasetId || !col) return;
//     queue.set(String(rid) + '|' + String(col), { rid, col, value });
//     schedule();
//   }

//   function schedule() {
//     if (t) clearTimeout(t);
//     t = setTimeout(() => flush(), debounceMs);
//   }

//   async function flush() {
//     if (!datasetId) return;
//     if (queue.size === 0) return;
//     const patches = Array.from(queue.values());
//     queue.clear();
//     t = null;

//     try {
//       window.dispatchEvent(new CustomEvent('ut:saving'));
//       const res = await fetch(`/api/grid/${datasetId}/patch_batch`, {
//         method: 'POST',
//         headers: { 'Content-Type': 'application/json' },
//         body: JSON.stringify({ patches }),
//       });
//       if (!res.ok) {
//         const body = await res.text().catch(() => '');
//         console.error('[UT] patch_batch failed', res.status, body);
//       }
//       window.dispatchEvent(new CustomEvent('ut:saved'));
//     } catch (err) {
//       console.error('[UT] patch_batch error', err);
//       window.dispatchEvent(new CustomEvent('ut:saved'));
//     }
//   }

//   return { init, setGridApi, enqueue, flush };
// })();





// app/public/js/patch_client.js
// Minimal optimistic, debounced patch batching client.

const PC = (function () {
  let datasetId = null;
  let api = null;
  let debounceMs = 200;
  let version = 1;

  const queue = new Map();
  let t = null;

  function init(id, opts = {}) {
    datasetId = id;
    if (typeof opts.debounceMs === 'number') debounceMs = opts.debounceMs;
    
    console.log('[UT.PC] Initializing for dataset:', id);
    
    // Fetch initial version
    fetch(`/api/grid/${id}/rows?start=0&end=1`)
      .then(res => res.json())
      .then(data => {
        version = data.version || 1;
        console.log('[UT.PC] Initialized with version:', version);
      })
      .catch(err => {
        console.error('[UT.PC] Failed to get initial version:', err);
        version = 1;
      });
  }

  function setGridApi(gridApi) {
    api = gridApi;
    console.log('[UT.PC] Grid API set');
  }

  function enqueue({ rid, col, value }) {
    if (!datasetId || !col) return;
    queue.set(String(rid) + '|' + String(col), { rid, col, value });
    console.log('[UT.PC] Enqueued:', { rid, col, value }, 'Queue size:', queue.size);
    schedule();
  }

  function schedule() {
    if (t) clearTimeout(t);
    t = setTimeout(() => flush(), debounceMs);
  }

  async function flush() {
    if (!datasetId) return;
    if (queue.size === 0) return;
    
    const patches = Array.from(queue.values());
    queue.clear();
    t = null;

    console.log('[UT.PC] Flushing', patches.length, 'patches with version', version);

    try {
      window.dispatchEvent(new CustomEvent('ut:saving'));
      
      const res = await fetch(`/api/grid/${datasetId}/patch_batch`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          version: version,
          patches: patches 
        }),
      });
      
      if (!res.ok) {
        const body = await res.text().catch(() => '');
        console.error('[UT.PC] patch_batch failed', res.status, body);
      } else {
        const result = await res.json();
        console.log('[UT.PC] Server response:', result);
        
        if (result.ok) {
          version = result.version;
          console.log('[UT.PC] ✅ Success! New version:', version);
        } else {
          console.warn('[UT.PC] ❌ Server rejected patches');
          version = result.version;
          if (api) {
            console.log('[UT.PC] Refreshing grid due to conflict...');
            api.refreshInfiniteCache();
          }
        }
      }
      
      window.dispatchEvent(new CustomEvent('ut:saved'));
    } catch (err) {
      console.error('[UT.PC] patch_batch network error:', err);
      window.dispatchEvent(new CustomEvent('ut:saved'));
    }
  }

  return { init, setGridApi, enqueue, flush };
})();

// ✅ PROPER EXPORT - export after everything is defined
export const UT = { PC };
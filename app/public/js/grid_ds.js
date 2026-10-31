// Minimal infinite datasource for AG Grid. The Python side should set rowModelType='infinite'.
export function makeDatasource(datasetId) {
  return {
    getRows: async function(params) {
      try {
        const start = params.startRow || 0;
        const end = params.endRow || start + 200;
        const q = new URLSearchParams({ start: String(start), end: String(end) });
        const res = await fetch(`/api/grid/${encodeURIComponent(datasetId)}/rows?` + q);
        const json = await res.json();
        params.successCallback(json.rows, json.lastRow);
      } catch (e) {
        console.error(e);
        params.failCallback();
      }
    }
  };
}

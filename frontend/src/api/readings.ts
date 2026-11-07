// A scan's readings, decoded from the API's binary response (api/readings.py
// describes the layout). The readings are viewed in place as a Float64Array,
// row by row; NaN is no reading. Nothing here may compute engineering
// values: it only unpacks what the backend sent.

export type Readings = {
  nRows: number;
  nCols: number;
  rowLabels: string[];
  columnLabels: string[];
  fingerprint: string;
  /** values[row * nCols + col], in mm; NaN where there is no reading. */
  values: Float64Array;
};

const MAGIC = "TWR1";
const LITTLE_ENDIAN = new Uint8Array(new Uint16Array([1]).buffer)[0] === 1;

type Header = { n_rows: number; n_cols: number; row_labels: string[]; column_labels: string[]; fingerprint: string };

export function decodeReadings(buffer: ArrayBuffer): Readings {
  const bytes = new Uint8Array(buffer);
  if (bytes.length < 8 || new TextDecoder().decode(bytes.subarray(0, 4)) !== MAGIC) {
    throw new Error("not a Tower readings response");
  }
  const view = new DataView(buffer);
  const headerLength = view.getUint32(4, true);
  const start = 8 + headerLength;
  const header = JSON.parse(new TextDecoder().decode(bytes.subarray(8, start))) as Header;
  const count = header.n_rows * header.n_cols;
  if (buffer.byteLength - start !== count * 8) {
    throw new Error(`expected ${count} readings, got ${(buffer.byteLength - start) / 8}`);
  }

  let values: Float64Array;
  if (LITTLE_ENDIAN) {
    values = new Float64Array(buffer, start, count); // no copy
  } else {
    values = new Float64Array(count);
    for (let i = 0; i < count; i++) values[i] = view.getFloat64(start + i * 8, true);
  }
  return {
    nRows: header.n_rows,
    nCols: header.n_cols,
    rowLabels: header.row_labels,
    columnLabels: header.column_labels,
    fingerprint: header.fingerprint,
    values,
  };
}

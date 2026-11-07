// Compile-time checks that the generated types say what the API does.
// Never run; `npm run typecheck` fails if any of these stop type-checking.

import { api, data, type AssessmentInputs, type Scan } from "./client";

export async function scanNames(): Promise<string[]> {
  const scans: Scan[] = await data(api.GET("/api/scans"));
  return scans.map((scan) => scan.name);
}

export async function nominalWall(scanId: string): Promise<number | null> {
  const inputs = await data(api.GET("/api/scans/{scan_id}/inputs", { params: { path: { scan_id: scanId } } }));
  return inputs ? inputs.nominal_wall_in : null;
}

export async function replaceInputs(scanId: string, inputs: AssessmentInputs): Promise<AssessmentInputs> {
  return data(api.PUT("/api/scans/{scan_id}/inputs", { params: { path: { scan_id: scanId } }, body: inputs }));
}

// @ts-expect-error: a misspelled path does not compile
api.GET("/api/scan");

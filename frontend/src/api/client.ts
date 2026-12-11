// The typed client for Tower's API. Paths, parameters, bodies and responses
// all come from schema.d.ts, generated from the Python models
// (`python -m api.contract`), so a route or model change that the frontend
// doesn't follow fails the type check.

import createClient from "openapi-fetch";

import type { components, paths } from "./schema";
import { decodeReadings, type Readings } from "./readings";

export type { Readings };

export type Schemas = components["schemas"];
export type ApiError = Schemas["ApiError"];
export type Scan = Schemas["Scan"];
export type AssessmentInputs = Schemas["AssessmentInputs"];

export const api = createClient<paths>({ baseUrl: "" });

/** Thrown for every non-2xx response, carrying the API's one error shape. */
export class ApiFailure extends Error {
  constructor(
    readonly status: number,
    readonly body: ApiError,
  ) {
    super(`${body.error}: ${body.detail}`);
  }
}

/** The response's data, or an ApiFailure. */
export async function data<T>(
  request: Promise<{ data?: T; error?: unknown; response: Response }>,
): Promise<T> {
  const { data: value, error, response } = await request;
  if (!response.ok) {
    throw new ApiFailure(response.status, error as ApiError);
  }
  return value as T;
}

/** Upload a measurement file as a new scan. The schema types a file as a string; it is sent as form data. */
export function importScan(file: File): Promise<Scan> {
  return data(
    api.POST("/api/scans/import", {
      body: { file: file as unknown as string },
      bodySerializer: () => {
        const form = new FormData();
        form.append("file", file, file.name);
        return form;
      },
    }),
  );
}

/** A scan's readings in one binary response (see readings.ts). */
export async function fetchReadings(scanId: string, signal?: AbortSignal): Promise<Readings> {
  const buffer = await data(
    api.GET("/api/scans/{scan_id}/readings", {
      params: { path: { scan_id: scanId } },
      parseAs: "arrayBuffer",
      ...(signal ? { signal } : {}),
    }),
  );
  return decodeReadings(buffer as unknown as ArrayBuffer);
}

export type ReadingSummary = Schemas["ReadingSummary"];
export type ReadingLimits = Schemas["ReadingLimits"];
/** Limits to try instead of the scan's own; nothing is saved. minimum_real_value_mm 0 means none. */
export type PreviewLimits = Partial<Pick<ReadingLimits, "nominal_wall_in" | "minimum_real_value_mm" | "upper_reading_limit">>;

function previewQuery(preview: PreviewLimits | null) {
  return Object.fromEntries(Object.entries(preview ?? {}).filter(([, v]) => v !== null && v !== undefined));
}

/** How the readings stand against the scan's reading limits (or the preview's). */
export function fetchReadingSummary(scanId: string, preview: PreviewLimits | null, signal?: AbortSignal) {
  return data(
    api.GET("/api/scans/{scan_id}/reading-summary", {
      params: { path: { scan_id: scanId }, query: previewQuery(preview) },
      ...(signal ? { signal } : {}),
    }),
  );
}

/** One class code per reading, row by row (engine/corrosion/bands.py; names in ReadingSummary.class_names). */
export async function fetchReadingClasses(scanId: string, preview: PreviewLimits | null, signal?: AbortSignal) {
  const buffer = await data(
    api.GET("/api/scans/{scan_id}/reading-classes", {
      params: { path: { scan_id: scanId }, query: previewQuery(preview) },
      parseAs: "arrayBuffer",
      ...(signal ? { signal } : {}),
    }),
  );
  return new Uint8Array(buffer as unknown as ArrayBuffer);
}

export type EditOutcome = Schemas["EditOutcome"];
export type ReadingsEdit = Schemas["ReadingsEdit"];
export type ReadingsVersion = Schemas["ReadingsVersion"];
export type AssessmentState = Schemas["AssessmentState"];
export type AssessmentResults = Schemas["AssessmentResults"];
export type CheckAnswer = Schemas["CheckAnswer"];
export type AlongScan = Schemas["AlongScan"];
export type RemainingLifeLimits = Schemas["RemainingLifeLimits"];
export type RemainingLifeLevel = NonNullable<CheckAnswer["level"]>;
export type WhatChanged = Schemas["WhatChanged"];
export type WindowView = Schemas["WindowView"];
export type WindowReadings = Schemas["WindowReadings"];
export type CheckName = "collapse" | "burst" | "cf_bottom" | "cf_top";
export type ExportStatus = Schemas["ExportStatus"];
export type ExportOrder = Schemas["ExportOrder"];

/** Save edited readings from their base version; the answer says saved, unchanged or conflict. */
export function saveReadingsEdit(scanId: string, edit: ReadingsEdit, keepalive = false) {
  return data(
    api.POST("/api/scans/{scan_id}/readings/edits", {
      params: { path: { scan_id: scanId } },
      body: edit,
      ...(keepalive ? { keepalive: true } : {}),   // a save sent as the screen closes still arrives
    }),
  );
}

export function fetchReadingsVersions(scanId: string) {
  return data(api.GET("/api/scans/{scan_id}/readings/versions", { params: { path: { scan_id: scanId } } }));
}

export function fetchAssessmentStates(scanId: string) {
  return data(api.GET("/api/scans/{scan_id}/assessments", { params: { path: { scan_id: scanId } } }));
}

/** An assessment's headline answer, remaining life along the scan, and what has changed since it was made. */
export function fetchAssessmentResults(assessmentId: string) {
  return data(api.GET("/api/assessments/{assessment_id}/results", { params: { path: { assessment_id: assessmentId } } }));
}

/** One window's detail, rebuilt: 409 DetailUnavailable when it can't be. */
export function fetchWindow(assessmentId: string, check: CheckName, windowNum: number) {
  return data(
    api.GET("/api/assessments/{assessment_id}/windows/{check}/{window_num}", {
      params: { path: { assessment_id: assessmentId, check, window_num: windowNum } },
    }),
  );
}


/** Start an Excel export in the background; follow it with fetchExport. */
export function startExport(scanId: string, order: ExportOrder) {
  return data(api.POST("/api/scans/{scan_id}/exports", { params: { path: { scan_id: scanId } }, body: order }));
}

export type Compression = Schemas["Compression"];
export type CompressPlan = Schemas["CompressPlan"];
export type CompressRun = Schemas["CompressRun"];
export type CompressOrder = Schemas["CompressOrder"];

/** What compress would do to each scan, or why it can't; nothing is written. */
export function previewCompress(scanIds: string[]) {
  return data(api.POST("/api/compress/preview", { body: { scan_ids: scanIds } }));
}

/** Compress the scans that can be, in the background; follow it with fetchCompress. */
export function startCompress(order: CompressOrder) {
  return data(api.POST("/api/compress", { body: order }));
}

export function fetchCompress(jobId: string) {
  return data(api.GET("/api/compress/{job_id}", { params: { path: { job_id: jobId } } }));
}

/** Start writing a batch as v1's Excel workbook in the background; follow it with fetchExport. */
/** Start writing one scan's results as the batch export's workbook; follow it with fetchExport. */
export function startScanExport(scanId: string) {
  return data(api.POST("/api/scans/{scan_id}/result-exports", { params: { path: { scan_id: scanId } } }));
}

export function startBatchExport(batchId: string) {
  return data(api.POST("/api/batches/{batch_id}/exports", { params: { path: { batch_id: batchId } } }));
}

export type ShareOrder = Schemas["ShareOrder"];

/** Start writing a batch or scans as a .corr package in the background; follow it with fetchExport. */
export function startShare(order: ShareOrder) {
  return data(api.POST("/api/packages", { body: order }));
}

export type ReceivedPackage = Schemas["ReceivedPackage"];
export type PackagePreview = Schemas["PackagePreview"];
export type ScanPreview = Schemas["ScanPreview"];
export type ImportOrder = Schemas["ImportOrder"];
export type ImportRun = Schemas["ImportRun"];

/** Send a .corr or .flaw package to be checked and compared with this machine; follow it with fetchReceived. Nothing is imported. */
export function receivePackage(file: File): Promise<ReceivedPackage> {
  return data(
    api.POST("/api/packages/received", {
      body: { file: file as unknown as string },
      bodySerializer: () => {
        const form = new FormData();
        form.append("file", file, file.name);
        return form;
      },
    }),
  );
}

export function fetchReceived(receivedId: string) {
  return data(api.GET("/api/packages/received/{received_id}", { params: { path: { received_id: receivedId } } }));
}

/** Import a checked package, as copies or merged; follow it with fetchImport. */
export function startImport(receivedId: string, order: ImportOrder) {
  return data(api.POST("/api/packages/received/{received_id}/import", { params: { path: { received_id: receivedId } }, body: order }));
}

export function fetchImport(jobId: string) {
  return data(api.GET("/api/packages/imports/{job_id}", { params: { path: { job_id: jobId } } }));
}

export type FlawShareOrder = Schemas["FlawShareOrder"];
export type FlawPackagePreview = Schemas["FlawPackagePreview"];
export type FlawPreview = Schemas["FlawPreview"];
export type FlawImportOrder = Schemas["FlawImportOrder"];
export type FlawImportRun = Schemas["FlawImportRun"];

/** Start writing a flaw batch or flaws as a .flaw package in the background; follow it with fetchExport. */
export function startFlawShare(order: FlawShareOrder) {
  return data(api.POST("/api/packages/flaws", { body: order }));
}

/** Import a checked .flaw, as copies or merged; follow it with fetchFlawImport. */
export function startFlawImport(receivedId: string, order: FlawImportOrder) {
  return data(api.POST("/api/packages/received/{received_id}/import-flaws", { params: { path: { received_id: receivedId } }, body: order }));
}

export function fetchFlawImport(jobId: string) {
  return data(api.GET("/api/packages/flaw-imports/{job_id}", { params: { path: { job_id: jobId } } }));
}

export function fetchExport(jobId: string) {
  return data(api.GET("/api/exports/{job_id}", { params: { path: { job_id: jobId } } }));
}

export function exportFileUrl(jobId: string): string {
  return `/api/exports/${encodeURIComponent(jobId)}/file`;
}

export type ScanInputs = Schemas["ScanInputs"];
export type DerivedInputs = Schemas["DerivedInputs"];
export type InputsChange = Schemas["InputsChange"];
export type Preset = Schemas["Preset"];
export type AutoCorrosionRate = Schemas["AutoCorrosionRate"];

/** A scan's inputs as the inputs screen shows them: the defaults until set, its preset, derived values. */
export function fetchInputSheet(scanId: string) {
  return data(api.GET("/api/scans/{scan_id}/input-sheet", { params: { path: { scan_id: scanId } } }));
}

/** Save some inputs' new values; a 422's problems say which were refused and why (nothing is saved then). */
export function changeInputs(scanId: string, change: InputsChange, keepalive = false) {
  return data(
    api.PATCH("/api/scans/{scan_id}/inputs", {
      params: { path: { scan_id: scanId } },
      body: change,
      ...(keepalive ? { keepalive: true } : {}),
    }),
  );
}

export function applyPreset(scanId: string, presetId: string) {
  return data(
    api.POST("/api/scans/{scan_id}/inputs/preset", { params: { path: { scan_id: scanId } }, body: { preset_id: presetId } }),
  );
}

export function fetchPresets() {
  return data(api.GET("/api/presets"));
}

/** The rate the scan's thinnest valid reading implies with its saved inputs; a 409 says why there is none. */
export function fetchAutoCorrosionRate(scanId: string) {
  return data(api.GET("/api/scans/{scan_id}/auto-corrosion-rate", { params: { path: { scan_id: scanId } } }));
}

/** A 422's problems by the input they are about (the last name in each location). */
export function problemsByInput(failure: ApiFailure): Record<string, string> {
  const found: Record<string, string> = {};
  for (const problem of failure.body.problems ?? []) {
    const key = [...problem.loc].reverse().find((part) => typeof part === "string");
    if (typeof key === "string" && !(key in found)) found[key] = problem.msg;
  }
  return found;
}

export type SingleRun = Schemas["SingleRun"];
export type AssessOrder = Schemas["AssessOrder"];

/** Assess the scan as shown, in the background (or join the run of it already going); follow it with fetchSingleRun. */
export function startSingleRun(scanId: string, order: AssessOrder) {
  return data(api.POST("/api/scans/{scan_id}/single-runs", { params: { path: { scan_id: scanId } }, body: order }));
}

export function fetchLatestSingleRun(scanId: string) {
  return data(api.GET("/api/scans/{scan_id}/single-runs/latest", { params: { path: { scan_id: scanId } } }));
}

export function fetchSingleRun(jobId: string) {
  return data(api.GET("/api/single-runs/{job_id}", { params: { path: { job_id: jobId } } }));
}

export function cancelSingleRun(jobId: string) {
  return data(api.POST("/api/single-runs/{job_id}/cancel", { params: { path: { job_id: jobId } } }));
}

// ---------------------------------------------------------------- batches
export type Batch = Schemas["Batch"];
export type BatchDraft = Schemas["BatchDraft"];
export type BatchDeletion = Schemas["BatchDeletion"];

export function fetchBatches() {
  return data(api.GET("/api/batches"));
}

export function createBatch(draft: BatchDraft) {
  return data(api.POST("/api/batches", { body: draft }));
}

export function renameBatch(batchId: string, draft: BatchDraft) {
  return data(api.PUT("/api/batches/{batch_id}", { params: { path: { batch_id: batchId } }, body: draft }));
}

/** Move scans into the batch, last and in the order given, out of any other batch; the batch's scans after. */
export function moveScans(batchId: string, scanIds: string[]) {
  return data(api.POST("/api/batches/{batch_id}/scans", { params: { path: { batch_id: batchId } }, body: { scan_ids: scanIds } }));
}

/** Take scans out of the batch (they stay, in no batch); the batch's scans after. */
export function removeScans(batchId: string, scanIds: string[]) {
  return data(
    api.POST("/api/batches/{batch_id}/scans/remove", { params: { path: { batch_id: batchId } }, body: { scan_ids: scanIds } }),
  );
}

export function reorderScans(batchId: string, scanIds: string[]) {
  return data(
    api.PUT("/api/batches/{batch_id}/scans/order", { params: { path: { batch_id: batchId } }, body: { scan_ids: scanIds } }),
  );
}

export function fetchBatchDeletion(batchId: string) {
  return data(api.GET("/api/batches/{batch_id}/deletion", { params: { path: { batch_id: batchId } } }));
}

export function deleteBatch(batchId: string, withScans: boolean) {
  return data(
    api.DELETE("/api/batches/{batch_id}", { params: { path: { batch_id: batchId }, query: { with_scans: withScans } } }),
  );
}

/** Upload a measurement file as a new scan, last in the batch. */
export function importIntoBatch(batchId: string, file: File): Promise<Scan> {
  return data(
    api.POST("/api/batches/{batch_id}/import", {
      params: { path: { batch_id: batchId } },
      body: { file: file as unknown as string },
      bodySerializer: () => {
        const form = new FormData();
        form.append("file", file, file.name);
        return form;
      },
    }),
  );
}

export type BatchOverview = Schemas["BatchOverview"];
export type BatchRow = Schemas["BatchRow"];
export type BatchSummary = Schemas["BatchSummary"];
export type ScanQuality = Schemas["ScanQuality"];

export function fetchBatchOverview(batchId: string) {
  return data(api.GET("/api/batches/{batch_id}/overview", { params: { path: { batch_id: batchId } } }));
}

/** Each scan's valid readings; the first time, the backend reads every scan's readings (a few seconds for hundreds). */
export function fetchBatchQuality(batchId: string) {
  return data(api.GET("/api/batches/{batch_id}/quality", { params: { path: { batch_id: batchId } } }));
}

// ---------------------------------------------------------------- batch runs
export type BatchRun = Schemas["BatchRun"];
export type BatchRunStart = Schemas["BatchRunStart"];

/** Assess what needs it, or exactly the scans named; a run of the batch already going is joined. */
export function startBatchRun(batchId: string, scanIds?: string[]) {
  return data(
    api.POST("/api/batches/{batch_id}/runs", { params: { path: { batch_id: batchId } }, body: scanIds ? { scan_ids: scanIds } : {} }),
  );
}

export function fetchLatestBatchRun(batchId: string) {
  return data(api.GET("/api/batches/{batch_id}/runs/latest", { params: { path: { batch_id: batchId } } }));
}

export function fetchBatchRun(jobId: string) {
  return data(api.GET("/api/batch-runs/{job_id}", { params: { path: { job_id: jobId } } }));
}

export function cancelBatchRun(jobId: string) {
  return data(api.POST("/api/batch-runs/{job_id}/cancel", { params: { path: { job_id: jobId } } }));
}

// ---------------------------------------------------------------- inputs for many scans
export type BulkSheet = Schemas["BulkSheet"];
export type BulkChange = Schemas["BulkChange"];
export type BulkOutcome = Schemas["BulkOutcome"];
export type ScanRate = Schemas["ScanRate"];
export type RatesUsed = Schemas["RatesUsed"];

export function fetchBulkSheet(scanIds: string[]) {
  return data(api.POST("/api/scan-inputs/sheet", { body: { scan_ids: scanIds } }));
}

/** What the change would do, or a 422 naming what it refuses; nothing saved. */
export function previewBulkChange(change: BulkChange) {
  return data(api.POST("/api/scan-inputs/preview", { body: change }));
}

export function applyBulkChange(change: BulkChange) {
  return data(api.POST("/api/scan-inputs", { body: change }));
}

// ---------------------------------------------------------------- one input for a whole batch through a sheet
export type SheetRead = Schemas["SheetRead"];
export type EachChange = Schemas["EachChange"];

/** The batch's sheet for the input: a row per scan with the value it has now, an .xlsx to fill in. */
export function inputSheetUrl(batchId: string, key: string): string {
  return `/api/batches/${encodeURIComponent(batchId)}/input-sheets/${encodeURIComponent(key)}`;
}

/** A filled-in sheet (or text pasted from one, as a file) matched to the batch's scans; nothing saved. */
export function readInputSheet(batchId: string, key: string, file: File) {
  return data(
    api.POST("/api/batches/{batch_id}/input-sheets/{key}/read", {
      params: { path: { batch_id: batchId, key } },
      body: { file: file as unknown as string },
      bodySerializer: () => {
        const form = new FormData();
        form.append("file", file, file.name);
        return form;
      },
    }),
  );
}

/** What setting each scan's own value would do, or a 422 naming what it refuses; nothing saved. */
export function previewEachChange(change: EachChange) {
  return data(api.POST("/api/scan-inputs/each/preview", { body: change }));
}

export function applyEachChange(change: EachChange) {
  return data(api.POST("/api/scan-inputs/each", { body: change }));
}

export function fetchAutoRates(scanIds: string[]) {
  return data(api.POST("/api/scan-inputs/auto-corrosion-rates", { body: { scan_ids: scanIds } }));
}

export function applyAutoRates(scanIds: string[]) {
  return data(api.POST("/api/scan-inputs/auto-corrosion-rates/use", { body: { scan_ids: scanIds } }));
}

// ---------------------------------------------------------------- managing presets
export type PresetDraft = Schemas["PresetDraft"];
export type PresetsOverview = Schemas["PresetsOverview"];
export type PresetUse = Schemas["PresetUse"];

export function fetchPresetsOverview() {
  return data(api.GET("/api/presets/overview"));
}

export function createPreset(draft: PresetDraft) {
  return data(api.POST("/api/presets", { body: draft }));
}

export function updatePreset(presetId: string, draft: PresetDraft) {
  return data(api.PUT("/api/presets/{preset_id}", { params: { path: { preset_id: presetId } }, body: draft }));
}

/** Adds v1's riser presets (FT-H, HMF, MR-6) that aren't here yet; returns those added. */
export function addRiserPresets() {
  return data(api.POST("/api/presets/riser-models"));
}

export function deletePreset(presetId: string) {
  return data(api.DELETE("/api/presets/{preset_id}", { params: { path: { preset_id: presetId } } }));
}

// ---------------------------------------------------------------- flaws
export type FlawRow = Schemas["FlawRow"];
export type FlawState = Schemas["FlawRow"]["state"];
export type FlawSheet = Schemas["FlawSheet"];
export type FlawBatch = Schemas["FlawBatch"];

export function fetchFlaws() {
  return data(api.GET("/api/flaws"));
}

export function fetchFlaw(flawId: string) {
  return data(api.GET("/api/flaws/{flaw_id}", { params: { path: { flaw_id: flawId } } }));
}

/** A new flaw with no inputs or histogram yet, last in the flaw batch when one is given. */
export function createFlaw(name: string, batchId: string | null) {
  return data(api.POST("/api/flaws", { body: { name, batch_id: batchId } }));
}

export function fetchFlawBatches() {
  return data(api.GET("/api/flaw-batches"));
}

export type FlawInputsChange = Schemas["FlawInputsChange"];
export type FatiguePreset = Schemas["FatiguePreset"];
export type HistogramSource = Schemas["HistogramSource"];
export type SourceDepth = Schemas["SourceDepth"];
export type SourceCheck = Schemas["SourceCheck"];
export type HistogramChoice = Schemas["HistogramChoice"];
export type StressHistogram = Schemas["StressHistogram"];

/** Save some of a flaw's inputs; a 422's problems say which were refused and why (nothing is saved then). */
export function changeFlawInputs(flawId: string, change: FlawInputsChange, keepalive = false) {
  return data(
    api.PATCH("/api/flaws/{flaw_id}/inputs", {
      params: { path: { flaw_id: flawId } },
      body: change,
      ...(keepalive ? { keepalive: true } : {}),
    }),
  );
}

export function renameFlaw(flawId: string, name: string) {
  return data(api.PUT("/api/flaws/{flaw_id}/name", { params: { path: { flaw_id: flawId } }, body: { name } }));
}

export function deleteFlaw(flawId: string) {
  return data(api.DELETE("/api/flaws/{flaw_id}", { params: { path: { flaw_id: flawId } } }));
}

export function fetchFatiguePresets() {
  return data(api.GET("/api/fatigue-presets"));
}

/** Fill the inputs the preset holds and link it; its water depth, if any, chooses the histogram (note says when it couldn't). */
export function applyFatiguePreset(flawId: string, presetId: string) {
  return data(api.POST("/api/flaws/{flaw_id}/inputs/preset", { params: { path: { flaw_id: flawId } }, body: { preset_id: presetId } }));
}

export function fetchHistogramSources() {
  return data(api.GET("/api/histogram-sources"));
}

export function addHistogramSource(name: string, folder: string) {
  return data(api.POST("/api/histogram-sources", { body: { name, folder } }));
}

/** A new name for the source here; flaws keep the name their histogram was chosen under. */
export function renameHistogramSource(sourceId: string, name: string) {
  return data(api.PUT("/api/histogram-sources/{source_id}", { params: { path: { source_id: sourceId } }, body: { name } }));
}

/** Forget the source on this machine; flaws keep their histograms. */
export function removeHistogramSource(sourceId: string) {
  return data(api.DELETE("/api/histogram-sources/{source_id}", { params: { path: { source_id: sourceId } } }));
}

/** The depths a source's files offer, shallowest first, each with its zones; 409 when it can't be read. */
export function fetchSourceDepths(sourceId: string) {
  return data(api.GET("/api/histogram-sources/{source_id}/depths", { params: { path: { source_id: sourceId } } }));
}

export function chooseHistogram(flawId: string, choice: HistogramChoice) {
  return data(api.PUT("/api/flaws/{flaw_id}/histogram", { params: { path: { flaw_id: flawId } }, body: choice }));
}

/** Whether the flaw's source still gives the bins it holds, read again now; nothing changes. */
export function checkHistogramSource(flawId: string) {
  return data(api.GET("/api/flaws/{flaw_id}/source-check", { params: { path: { flaw_id: flawId } } }));
}

export function takeSourceHistogram(flawId: string) {
  return data(api.POST("/api/flaws/{flaw_id}/histogram/from-source", { params: { path: { flaw_id: flawId } } }));
}

// ---------------------------------------------------------------- assessing a flaw
export type FatigueRun = Schemas["FatigueRun"];
export type FatigueAssessOrder = Schemas["FatigueAssessOrder"];
export type FatigueResults = Schemas["FatigueResults"];
export type GrowthHistory = Schemas["GrowthHistory"];
export type HistogramBins = Schemas["HistogramBins"];
export type FlawV1Answer = Schemas["FlawV1Answer"];

/** Assess the flaw as shown, in the background (or join the run of it already going). */
export function startFatigueRun(flawId: string, order: FatigueAssessOrder) {
  return data(api.POST("/api/flaws/{flaw_id}/fatigue-runs", { params: { path: { flaw_id: flawId } }, body: order }));
}

export function fetchLatestFatigueRun(flawId: string) {
  return data(api.GET("/api/flaws/{flaw_id}/fatigue-runs/latest", { params: { path: { flaw_id: flawId } } }));
}

export function fetchFatigueRun(jobId: string) {
  return data(api.GET("/api/fatigue-runs/{job_id}", { params: { path: { job_id: jobId } } }));
}

export function cancelFatigueRun(jobId: string) {
  return data(api.POST("/api/fatigue-runs/{job_id}/cancel", { params: { path: { job_id: jobId } } }));
}

/** The flaw's assessments, newest first, each saying whether it still describes the flaw. */
export function fetchFlawAssessments(flawId: string) {
  return data(api.GET("/api/flaws/{flaw_id}/fatigue-assessments", { params: { path: { flaw_id: flawId } } }));
}

/** The crack's growth and FAD path, rebuilt; 409 HistoryUnavailable when it no longer reproduces the stored results. */
export function fetchGrowth(assessmentId: string) {
  return data(api.GET("/api/fatigue-assessments/{assessment_id}/growth", { params: { path: { assessment_id: assessmentId } } }));
}

export function fetchHistogramBins(fingerprint: string) {
  return data(api.GET("/api/histograms/{fingerprint}", { params: { path: { fingerprint } } }));
}

export function fetchV1Answer(flawId: string) {
  return data(api.GET("/api/flaws/{flaw_id}/v1-result", { params: { path: { flaw_id: flawId } } }));
}

// ---------------------------------------------------------------- managing fatigue presets
export type FatiguePresetDraft = Schemas["FatiguePresetDraft"];
export type FatiguePresetUse = Schemas["FatiguePresetUse"];

export function fetchFatiguePresetsOverview() {
  return data(api.GET("/api/fatigue-presets/overview"));
}

export function createFatiguePreset(draft: FatiguePresetDraft) {
  return data(api.POST("/api/fatigue-presets", { body: draft }));
}

export function updateFatiguePreset(presetId: string, draft: FatiguePresetDraft) {
  return data(api.PUT("/api/fatigue-presets/{preset_id}", { params: { path: { preset_id: presetId } }, body: draft }));
}

export function deleteFatiguePreset(presetId: string) {
  return data(api.DELETE("/api/fatigue-presets/{preset_id}", { params: { path: { preset_id: presetId } } }));
}

// ---------------------------------------------------------------- flaw batches
export type FlawBatchRun = Schemas["FlawBatchRun"];
export type FlawBatchRunStart = Schemas["FlawBatchRunStart"];
export type FlawBulkSheet = Schemas["FlawBulkSheet"];
export type FlawBulkChange = Schemas["FlawBulkChange"];
export type FlawBulkOutcome = Schemas["FlawBulkOutcome"];
export type FlawSourceCheck = Schemas["FlawSourceCheck"];
export type FlawBatchDeletion = Schemas["FlawBatchDeletion"];

export function fetchFlawBatch(batchId: string) {
  return data(api.GET("/api/flaw-batches/{batch_id}", { params: { path: { batch_id: batchId } } }));
}

export function createFlawBatch(name: string, description: string | null) {
  return data(api.POST("/api/flaw-batches", { body: { name, description } }));
}

export function renameFlawBatch(batchId: string, name: string, description: string | null) {
  return data(api.PUT("/api/flaw-batches/{batch_id}", { params: { path: { batch_id: batchId } }, body: { name, description } }));
}

/** The flaw batch's flaws in its order, each as the flaw list shows it. */
export function fetchFlawBatchRows(batchId: string) {
  return data(api.GET("/api/flaw-batches/{batch_id}/flaws", { params: { path: { batch_id: batchId } } }));
}

/** Move flaws into the flaw batch, last, out of any other. */
export function moveFlaws(batchId: string, flawIds: string[]) {
  return data(api.POST("/api/flaw-batches/{batch_id}/flaws", { params: { path: { batch_id: batchId } }, body: { flaw_ids: flawIds } }));
}

/** Take flaws out of the flaw batch; they stay, in none. */
export function removeFlaws(batchId: string, flawIds: string[]) {
  return data(api.POST("/api/flaw-batches/{batch_id}/flaws/remove", { params: { path: { batch_id: batchId } }, body: { flaw_ids: flawIds } }));
}

export function fetchFlawBatchDeletion(batchId: string) {
  return data(api.GET("/api/flaw-batches/{batch_id}/deletion", { params: { path: { batch_id: batchId } } }));
}

export function deleteFlawBatch(batchId: string, withFlaws: boolean) {
  return data(api.DELETE("/api/flaw-batches/{batch_id}", { params: { path: { batch_id: batchId }, query: { with_flaws: withFlaws } } }));
}

export function startFlawBatchRun(batchId: string, flawIds?: string[]) {
  return data(api.POST("/api/flaw-batches/{batch_id}/runs", { params: { path: { batch_id: batchId } }, body: { flaw_ids: flawIds ?? null } }));
}

export function fetchLatestFlawBatchRun(batchId: string) {
  return data(api.GET("/api/flaw-batches/{batch_id}/runs/latest", { params: { path: { batch_id: batchId } } }));
}

export function fetchFlawBatchRun(jobId: string) {
  return data(api.GET("/api/flaw-batch-runs/{job_id}", { params: { path: { job_id: jobId } } }));
}

export function cancelFlawBatchRun(jobId: string) {
  return data(api.POST("/api/flaw-batch-runs/{job_id}/cancel", { params: { path: { job_id: jobId } } }));
}

export function fetchFlawBulkSheet(flawIds: string[]) {
  return data(api.POST("/api/flaw-inputs/sheet", { body: { flaw_ids: flawIds } }));
}

/** What the change would do, or a 422 naming what it refuses; nothing saved. */
export function previewFlawBulkChange(change: FlawBulkChange) {
  return data(api.POST("/api/flaw-inputs/preview", { body: change }));
}

export function applyFlawBulkChange(change: FlawBulkChange) {
  return data(api.POST("/api/flaw-inputs", { body: change }));
}

export function checkFlawSources(flawIds: string[]) {
  return data(api.POST("/api/flaw-inputs/source-checks", { body: { flaw_ids: flawIds } }));
}

export function takeSourceHistograms(flawIds: string[]) {
  return data(api.POST("/api/flaw-inputs/histograms/from-source", { body: { flaw_ids: flawIds } }));
}

// ---------------------------------------------------------------- joint lists
export type JointListPreview = Schemas["JointListPreview"];
export type JointListImported = Schemas["JointListImported"];
export type JointListAsk = { file: File; sourceId: string; waterDepthFt: number; presetId: string | null };

function jointListForm({ file, sourceId, waterDepthFt, presetId }: JointListAsk, batchName?: string): FormData {
  const form = new FormData();
  form.append("file", file, file.name);
  form.append("source_id", sourceId);
  form.append("water_depth_ft", String(waterDepthFt));
  if (presetId) form.append("preset_id", presetId);
  if (batchName !== undefined) form.append("batch_name", batchName);
  return form;
}

/** What importing the joint list would make, and the rows refused with why; nothing is made. */
export function previewJointList(ask: JointListAsk) {
  return data(
    api.POST("/api/joint-lists/preview", {
      body: { file: "", source_id: ask.sourceId, water_depth_ft: ask.waterDepthFt },
      bodySerializer: () => jointListForm(ask),
    }),
  );
}

/** A new flaw batch of the joint list's readable rows. */
export function importJointList(ask: JointListAsk, batchName: string) {
  return data(
    api.POST("/api/joint-lists/import", {
      body: { file: "", source_id: ask.sourceId, water_depth_ft: ask.waterDepthFt, batch_name: batchName },
      bodySerializer: () => jointListForm(ask, batchName),
    }),
  );
}

/** Start writing the flaw batch's workbook in the background; follow it with fetchExport. */
export function startFlawBatchExport(batchId: string) {
  return data(api.POST("/api/flaw-batches/{batch_id}/exports", { params: { path: { batch_id: batchId } } }));
}

export type V1ImportOffer = Schemas["V1ImportOffer"];
export type V1ImportRun = Schemas["V1ImportRun"];

/** What bringing in a v1 data folder would do (v1's own on this machine when no folder is given). Writes nothing. */
export function fetchV1Offer(folder?: string | null) {
  return data(api.GET("/api/v1-import", { params: { query: folder ? { folder } : {} } }));
}

/** Bring a v1 folder's work in; follow it with fetchV1Import. */
export function startV1Import(folder?: string | null) {
  return data(api.POST("/api/v1-import", { body: { folder: folder ?? null } }));
}

export function fetchV1Import(jobId: string) {
  return data(api.GET("/api/v1-import/{job_id}", { params: { path: { job_id: jobId } } }));
}

export type UpdateNews = Schemas["UpdateNews"];
export type Update = Schemas["Update"];

/** Whether the shared update file names a newer version than this one. An unreachable file is no news. */
export function fetchUpdate() {
  return data(api.GET("/api/update"));
}

/** Show the newer version's installer in Explorer (a web address opens in the browser). */
export function showInstaller() {
  return data(api.POST("/api/update/installer"));
}

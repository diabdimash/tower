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

export function fetchLatestAssessmentStates() {
  return data(api.GET("/api/assessments/latest"));
}

/** Start an Excel export in the background; follow it with fetchExport. */
export function startExport(scanId: string, order: ExportOrder) {
  return data(api.POST("/api/scans/{scan_id}/exports", { params: { path: { scan_id: scanId } }, body: order }));
}

export function fetchExport(jobId: string) {
  return data(api.GET("/api/exports/{job_id}", { params: { path: { job_id: jobId } } }));
}

export function exportFileUrl(jobId: string): string {
  return `/api/exports/${encodeURIComponent(jobId)}/file`;
}

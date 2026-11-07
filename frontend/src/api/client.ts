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

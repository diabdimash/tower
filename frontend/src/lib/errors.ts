// What a failed request or action says to the engineer, the same in every dialog and panel.
import { ApiFailure } from "@/api/client";

/** The backend's own words for a refusal; a request that never got an answer as such; anything else by its message. */
export function errorText(e: unknown): string {
  if (e instanceof ApiFailure) return e.body.detail;
  if (e instanceof TypeError && /fetch/i.test(e.message)) return "the app's server didn't answer";
  return e instanceof Error ? e.message : String(e);
}

/** As errorText, but inputs the backend rejected field by field are told problem by problem. */
export function problemsText(e: unknown): string {
  const problems = e instanceof ApiFailure ? e.body.problems?.map((p) => p.msg).filter(Boolean) : undefined;
  return problems?.length ? problems.join("; ") : errorText(e);
}

/**
 * Inputs refused for some batch members: each input's reasons (an input refused for members with
 * different values gets each one), and the sentence under the panel. Anything else as errorText.
 */
export function refusal(e: unknown): { refused: Record<string, string>; text: string } {
  if (e instanceof ApiFailure && e.body.problems?.length) {
    const refused: Record<string, string> = {};
    for (const p of e.body.problems) {
      const key = String(p.loc[p.loc.length - 1]);
      refused[key] = refused[key] ? `${refused[key]}; ${p.msg}` : p.msg;
    }
    return { refused, text: `Not possible: ${e.body.problems.length === 1 ? e.body.problems[0]!.msg : "see the inputs marked above"}. Nothing would be saved.` };
  }
  return { refused: {}, text: errorText(e) };
}

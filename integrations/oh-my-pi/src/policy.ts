import { readFile, realpath, lstat } from "node:fs/promises";
import { isAbsolute, relative } from "node:path";
import { safePath } from "./scope.ts";
import type { Json, Scope } from "./types.ts";

/** Only the developer's launch configuration can provide standing authority.
 * This is a trust boundary, not OS sandboxing or identity authentication. */
export async function loadProjectPolicy(cwd: string): Promise<Json | undefined> {
  const file = process.env.AGAD_POLICY_FILE;
  if (!file) return undefined;
  if (!isAbsolute(file)) throw new Error("AGAD_POLICY_FILE must be an absolute developer-controlled path");
  const root = await realpath(cwd);
  const actual = await realpath(file);
  const rel = relative(root, actual);
  if (!rel || (!rel.startsWith("../") && rel !== ".." && !isAbsolute(rel)))
    throw new Error("AGAD_POLICY_FILE must be outside the project");
  const policy = JSON.parse(await readFile(actual, "utf8"));
  if (policy.project !== root) throw new Error("Standing policy belongs to a different project");
  return policy;
}

export async function bindPolicyScope(cwd: string, contract: Json, scope: Scope) {
  if (!contract.policy_assessment) return;
  // Only exact files, not directories. Documentation participating in automatic
  // acceptance must be fingerprinted with production, not an advisory pass.
  if (scope.documentation?.length || scope.rustdoc?.length)
    throw new Error("Policy gates need all edited files in fingerprinted production/test scope");
  const paths = [...scope.production, ...scope.tests];
  for (const path of paths) {
    const actual = await safePath(cwd, path);
    const stat = await lstat(actual).catch((e: any) => {
      if (e.code !== "ENOENT") throw e;
      return undefined;
    });
    if (stat && !stat.isFile()) throw new Error("Policy requires exact file scopes, not directories");
    // Normative instructions, credentials, infrastructure and policy files are
    // not classified as non-semantic by file extension.
    if (/(^|\/)(AGENTS\.md|CLAUDE\.md|\.env[^/]*|\.github|\.codex|\.omp)(\/|$)/i.test(path))
      throw new Error("Governance/configuration paths require human checkpoints");
  }
  contract.policy_assessment = {
    ...contract.policy_assessment,
    paths,
    checks: structuredClone(scope.checks),
  };
}

import { afterEach, expect, test } from "bun:test";
import { mkdtemp, writeFile, realpath, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { Controller } from "../src/controller.ts";
import { fingerprint } from "../src/scope.ts";
import { bindPolicyScope, loadProjectPolicy } from "../src/policy.ts";
import { validate } from "../src/core.ts";
import type { ExtensionAPI, ExtensionContext } from "@oh-my-pi/pi-coding-agent";

const fixture = await Bun.file(new URL("../../../examples/policy-accepted.json", import.meta.url)).json();
const oldEnv = process.env.AGAD_POLICY_FILE;
const dirs: string[] = [];
afterEach(async () => {
  if (oldEnv === undefined) delete process.env.AGAD_POLICY_FILE;
  else process.env.AGAD_POLICY_FILE = oldEnv;
  for (const dir of dirs.splice(0)) await rm(dir, { recursive: true, force: true });
});

async function workspace() {
  const outer = await mkdtemp(join(tmpdir(), "agad-policy-"));
  dirs.push(outer);
  const cwd = await realpath(await mkdtemp(join(outer, "project-")));
  const policyFile = join(outer, "policy.json");
  const record = structuredClone(fixture);
  record.policy.project = cwd;
  await writeFile(join(cwd, "README.md"), "original");
  await writeFile(policyFile, JSON.stringify(record.policy));
  process.env.AGAD_POLICY_FILE = policyFile;
  const scope = { production: ["README.md"], tests: [], checks: record.policy.rules.documentation.checks };
  return { record, cwd, policyFile, scope, ctx: { cwd } as ExtensionContext };
}

test("scope binds actual paths and checks, never model-supplied paths", async () => {
  const { record, cwd, scope } = await workspace();
  record.contracts[0].policy_assessment.paths = ["invented"];
  await bindPolicyScope(cwd, record.contracts[0], scope);
  expect(record.contracts[0].policy_assessment.paths).toEqual(["README.md"]);
  await expect(bindPolicyScope(cwd, record.contracts[0], {
    ...scope, documentation: ["separate.md"],
  })).rejects.toThrow("fingerprinted");
});

test("configured policy is external, project-specific and revocable", async () => {
  const { record, cwd, policyFile } = await workspace();
  expect(await loadProjectPolicy(cwd)).toEqual(record.policy);
  await writeFile(policyFile, JSON.stringify({ ...record.policy, project: "/another" }));
  await expect(loadProjectPolicy(cwd)).rejects.toThrow("different project");
  const localFile = join(cwd, "policy.json");
  await writeFile(localFile, JSON.stringify(record.policy));
  process.env.AGAD_POLICY_FILE = localFile;
  await expect(loadProjectPolicy(cwd)).rejects.toThrow("outside the project");
});

test("host policy authorizes clean reviewed candidate without synthesizing Developer decision", async () => {
  const { record, cwd, scope, ctx, policyFile } = await workspace();
  const candidate = await fingerprint(cwd, scope.production);
  record.events = record.events.slice(0, 3);
  for (const event of record.events) if (event.candidate) event.candidate = candidate;
  const controller = new Controller({ appendEntry() {} } as unknown as ExtensionAPI, "openai-codex");
  controller.state = { record, scope, phase: await validate(record) };
  const event = { type: "authorize_tests_under_policy", evidence: "current impact", dispositions: {},
    protected_impact: false, architecture_change: false, preserves_behavior: true };
  await controller.applyPolicy(ctx, event);
  expect(controller.state.phase).toBe("test_authorized");
  expect(controller.state.record!.events.at(-1)).toMatchObject({ actor: "architect", candidate });
  expect(controller.state.record!.events.at(-1).decision).toBeUndefined();
  await rm(policyFile);
  await expect(controller.checkPolicyAuthority(ctx, "testing")).rejects.toThrow();
});

test("host rejects policy authorization on stale production", async () => {
  const { record, cwd, scope, ctx } = await workspace();
  record.events = record.events.slice(0, 3);
  const controller = new Controller({ appendEntry() {} } as unknown as ExtensionAPI, "openai-codex");
  controller.state = { record, scope, phase: await validate(record) };
  await expect(controller.applyPolicy(ctx, { type: "authorize_tests_under_policy", evidence: "impact",
    dispositions: {}, protected_impact: false, architecture_change: false, preserves_behavior: true }))
    .rejects.toThrow("Production changed");
  expect(controller.state.phase).toBe("reviewed");
});

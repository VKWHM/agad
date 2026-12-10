import { guardIdentity } from "./roles.ts";
import { Effort } from "@oh-my-pi/pi-ai";
import type { ExtensionAPI, ExtensionContext } from "@oh-my-pi/pi-coding-agent";
import { Controller, architectTools } from "./controller.ts";
import { assertIdentity, resolveModel, type Role } from "./roles.ts";
import { rolePrompt } from "./prompts.ts";
import type { Json, Scope } from "./types.ts";
import {
  formatWorkerReferences,
  latestWorkerReferences,
} from "./worker-history.ts";
import { parseJsonArg } from "./contract-normalization.ts";
import { bindEvent, buildEvent } from "./guidance.ts";

export default function agad(pi: ExtensionAPI) {
  const provider = process.env.AGAD_OMP_PROVIDER ?? "openai-codex";
  let refreshPanel = () => {};
  const controller = new Controller(pi, provider, () => refreshPanel());
  const z = pi.zod;
  const result = (value: unknown) => ({
    content: [
      {
        type: "text" as const,
        text: typeof value === "string" ? value : JSON.stringify(value),
      },
    ],
    details: {},
  });
  async function exclusive<T>(fn: () => Promise<T>) {
    if (controller.busy) throw new Error("An AGAD operation is already active");
    controller.busy = true;
    try {
      return await fn();
    } finally {
      controller.busy = false;
    }
  }
  async function bind(ctx: ExtensionContext) {
    refreshPanel = () => {
      if (!ctx.hasUI) return;
      const { phase, pending, record } = controller.state;
      const revision = pending?.revision ?? record?.contracts.at(-1)?.revision;
      ctx.ui.setWidget(
        "agad",
        [
          `AGAD · ${phase}${typeof revision === "number" ? ` · r${revision}` : ""}`,
          pending
            ? "Next: /agad-question — answer or consult Decision Partner"
            : phase === "dialogue"
              ? "Next: discuss your change with Architect"
              : "Next: follow Architect guidance · /agad-status",
        ],
        { placement: "aboveEditor" },
      );
    };
    if (ctx.hasUI) ctx.ui.setStatus("agad", undefined);
    controller.restore(ctx);
    await controller.checkRecord();
    const model = await resolveModel(ctx, provider, "architect");
    if (!(await pi.setModel(model)))
      throw new Error("Cannot activate Architect model");
    pi.setThinkingLevel(Effort.High);
    await pi.setActiveTools(architectTools);
  }
  pi.on("session_before_switch", () =>
    controller.busy || controller.activeDocumentation ? { cancel: true } : undefined,
  );
  pi.on("session_before_branch", () =>
    controller.busy || controller.activeDocumentation ? { cancel: true } : undefined,
  );
  pi.on("session_before_tree", () =>
    controller.busy || controller.activeDocumentation ? { cancel: true } : undefined,
  );
  pi.on("session_start", async (_event, ctx) => {
    await bind(ctx);
  });
  pi.on("session_switch", async (_e, ctx) => {
    await bind(ctx);
  });
  pi.on("session_branch", async (_e, ctx) => {
    await bind(ctx);
  });
  pi.on("session_tree", async (_e, ctx) => {
    await bind(ctx);
  });
  pi.on("before_agent_start", async (event, ctx) => {
    guardIdentity(ctx, pi.getThinkingLevel(), provider, "architect");
    await pi.setActiveTools(architectTools);
    const prompt = await rolePrompt("architect");
    return {
      systemPrompt: event.systemPrompt.includes(prompt)
        ? event.systemPrompt
        : [...event.systemPrompt, prompt],
    };
  });
  pi.on("before_provider_request", (_event, ctx) => {
    guardIdentity(ctx, pi.getThinkingLevel(), provider, "architect");
  });
  pi.on("before_subagent_spawn", () => ({
    block: true,
    reason:
      "Native task/eval delegation is disabled in AGAD mode; use agad_delegate with strict mapping and gates.",
  }));
  pi.on("tool_call", (event, ctx) => {
    try {
      assertIdentity(ctx.model, pi.getThinkingLevel(), provider, "architect");
    } catch (e) {
      return { block: true, reason: String(e) };
    }
    if (!architectTools.includes(event.toolName))
      return {
        block: true,
        reason: "Architect may only use read, search, shell, IRC (write agent://<id>) and governed AGAD tools.",
      };
    if (event.toolName === "write") {
      const path =
        event.input && typeof event.input === "object" && "path" in event.input
          ? String(event.input.path ?? "")
          : "";
      const trimmed = path.trim();
      const xdMatch = trimmed.match(/^xd:\/\/([^/?#]+)/i);
      if (xdMatch) {
        const targetTool = xdMatch[1].toLowerCase();
        const allowedXdTools = [
          ...architectTools,
          "bash",
          "sh",
          "shell",
          "report_issue",
          "resolve",
          "reject",
          "propose",
        ];
        if (!allowedXdTools.includes(targetTool))
          return {
            block: true,
            reason: `Architect cannot invoke '${targetTool}'; Architect may only use read, search, shell, IRC (write agent://<id>) and governed AGAD tools.`,
          };
      } else if (!/^(agent|local):\/\//i.test(trimmed)) {
        return {
          block: true,
          reason:
            "Architect cannot write repository files directly; use `write` only for IRC (`agent://<id>`) or `local://` scratch, and delegate file edits via `agad_delegate`.",
        };
      }
    }
    if (controller.state.pending) {
      const isStatusCall =
        event.toolName === "agad_status" ||
        (event.toolName === "write" &&
          /^xd:\/\/agad_status([/?#]|$)/i.test(
            String((event.input as any)?.path ?? "").trim(),
          ));
      if (!isStatusCall)
        return {
          block: true,
          reason:
            "A developer question is pending. Resume with /agad-question; no dependent work may continue.",
        };
    }
  });
  pi.registerTool({
    name: "agad_status",
    label: "AGAD status",
    description:
      "Inspect the current contract, phase, scope and pending developer question.",
    approval: "read",
    parameters: z.object({}),
    async execute() {
      return result(controller.publicState());
    },
  });
  pi.registerTool({
    name: "agad_contract",
    label: "Propose Living Domain Contract",
    description:
      "Present a complete versioned core contract and exact role scopes/check argv for explicit developer approval. Contract JSON includes teach_back. No execution until human approval or validated standing policy.",
    approval: "read",
    parameters: z.object({
      change_id: z
        .string()
        .describe("Unique kebab-case change identifier, e.g. 'checkout-redeem-handoff'"),
      contract_json: z
        .string()
        .describe(
          "Living Domain Contract JSON string: { revision: number, intent: string, rationale: string, vocabulary: Record<string, string>, architecture: string[], risk: 'trivial'|'routine'|'standard'|'critical', change_type: 'business'|'technical', requirements: Array<{ id: string, statement: string, source: string, in_scope: boolean, kind: 'confirmed'|'existing'|'delegated'|'unknown' }>, invariant_ids: string[], required_checks: string[], teach_back: string, policy_assessment?: { category: \"documentation\"|\"formatting\"|\"mechanical\"|\"domain\"|\"technical\", evidence: string, protected_impact: boolean, architecture_change: boolean, preserves_behavior: boolean } }",
        ),
      scope_json: z
        .string()
        .describe(
          "Scope JSON string: { production: string[], tests: string[], documentation?: string[] (Markdown-only, disjoint), rustdoc?: string[] (exact .rs paths inside production for pre-submission doc-comment pass), checks: Record<string, string[]> } where checks maps each check ID from required_checks to its exact command argv array, e.g. { \"test\": [\"bunx\", \"nx\", \"test\", \"@birbase/checkout\"] }",
        ),
    }),
    async execute(_id, args, signal, _update, ctx) {
      return exclusive(async () =>
        result(
          await controller.contract(
            ctx,
            (args as { change_id: string }).change_id,
            parseJsonArg((args as any).contract_json, "contract_json"),
            parseJsonArg((args as any).scope_json, "scope_json"),
            signal,
          ),
        ),
      );
    },
  });
  pi.registerTool({
    name: "agad_question",
    label: "Ask developer",
    description:
      "Ask one concrete question with 2–5 options. Native free text and Chat about this are available. Consultation stays private; only the final human answer returns to Architect.",
    approval: "read",
    parameters: z.object({
      question: z.string().describe("The decision question to ask the developer"),
      options: z
        .array(z.string())
        .describe("2–5 distinct concrete options for the developer to select from"),
      context: z
        .string()
        .describe("Concise context explaining why this question is being asked"),
    }),
    async execute(_id, args, signal, _update, ctx) {
      return exclusive(async () => {
        const input = args as {
          question: string;
          options: string[];
          context: string;
        };
        if (
          input.options.length < 2 ||
          input.options.length > 5 ||
          new Set(input.options).size !== input.options.length ||
          input.options.some((o) => !o.trim())
        )
          throw new Error("Provide 2–5 distinct nonempty choices");
        return result(
          await controller.question(
            ctx,
            {
              question: input.question,
              options: input.options.map((label) => ({ label })),
              context: input.context,
              revision: controller.currentOrDraft()?.revision,
            },
            signal,
          ),
        );
      });
    },
  });
  pi.registerTool({
    name: "agad_checkpoint",
    label: "Developer checkpoint",
    description:
      "Propose a core human checkpoint event. Actor, decision and statement source are supplied only by the human UI. Supports provisional approval, exact trivial waiver, test gap, acceptance and cancellation.",
    approval: "read",
    parameters: z.object({
      type: z
        .enum(["provisionally_approve", "accept", "waive_business_review", "approve_test_gap", "cancel"])
        .describe("Which human checkpoint to put to the Developer"),
      reason: z.string().optional().describe("waive_business_review, approve_test_gap, cancel"),
      dispositions: z
        .record(
          z.string(),
          z.object({
            action: z.enum(["resolved", "excluded", "accepted_risk"]),
            reason: z.string(),
            evidence: z.string().optional().describe("required when action=resolved"),
            revisit: z.string().optional().describe("required when action is excluded or accepted_risk"),
          }),
        )
        .optional()
        .describe("provisionally_approve: one entry per review finding ID; omit or {} if the review had no findings"),
      code_review: z.string().optional().describe("accept: what the Developer reviewed"),
      no_business_change: z.boolean().optional().describe("waive_business_review: must be true"),
      no_architecture_change: z.boolean().optional().describe("waive_business_review: must be true"),
      outcomes: z.array(z.string()).optional().describe("approve_test_gap: non-invariant outcome IDs"),
      impact: z.string().optional().describe("approve_test_gap"),
      revisit: z.string().optional().describe("approve_test_gap: revisit trigger"),
    }),
    async execute(_id, args, signal, _update, ctx) {
      return exclusive(async () => {
        const input = args as Json;
        try {
          const event = buildEvent(input, [
            "provisionally_approve",
            "accept",
            "waive_business_review",
            "approve_test_gap",
            "cancel",
          ]);
          return result(await controller.checkpoint(ctx, event, signal));
        } catch (error) {
          throw controller.explain(error, input.type);
        }
      });
    },
  });
  pi.registerTool({
    name: "agad_policy_checkpoint",
    label: "Apply standing developer policy",
    description: "Apply prior developer-controlled policy after a fresh clean independent review, or after complete fresh verification. Never creates policy or human approval. Rejection requires ordinary human checkpoint or repair.",
    approval: "read",
    parameters: z.object({
      type: z.enum(["authorize_tests_under_policy", "accept_under_policy"]),
      evidence: z.string().describe("Fresh candidate-specific risk/impact evidence and policy justification"),
      equivalence_evidence: z.string().optional().describe("Required for acceptance: evidence of behavior preservation"),
      protected_impact: z.literal(false).describe("Actual candidate does not affect protected invariants"),
      architecture_change: z.literal(false).describe("Actual candidate does not alter architecture"),
      preserves_behavior: z.boolean().describe("Actual candidate preserves behavior for documentation, formatting and mechanical changes"),
    }),
    async execute(_id, args, _signal, _update, ctx) {
      return exclusive(async () => {
        const input = args as Json;
        return result(await controller.applyPolicy(ctx, {
          type: input.type,
          evidence: input.evidence,
          protected_impact: input.protected_impact,
          architecture_change: input.architecture_change,
          preserves_behavior: input.preserves_behavior,
          ...(input.type === "authorize_tests_under_policy" ? { dispositions: {} } : { equivalence_evidence: input.equivalence_evidence }),
        }));
      });
    },
  });
  pi.registerTool({
    name: "agad_plan_tests",
    label: "Plan tests early",
    description:
      "Read-only Test Engineer scenario planning against approved outcomes. Requires an approved contract first. Does not write or execute tests or authorize testing.",
    approval: "read",
    parameters: z.object({
      task: z.string().describe("Specific scenario planning task description"),
      outcomes: z
        .array(z.string())
        .describe(
          "List of approved requirement outcome IDs (e.g. ['R1']) from the approved contract",
        ),
    }),
    async execute(_id, args, signal, _update, ctx) {
      const input = args as { task: string; outcomes: string[] };
      return exclusive(async () =>
        result(await controller.plan(ctx, input.task, input.outcomes, signal)),
      );
    },
  });
  pi.registerTool({
    name: "agad_delegate",
    label: "Delegate governed task",
    description:
      "Run scout, implementer, business_reviewer, test_engineer or documentation_steward on the exact assigned model/effort. The Steward maintains scoped Markdown from the implemented candidate without provisional approval; a scoped Rustdoc pass can run before the candidate is frozen. No new core state. Phase gates: implementer needs 'authorized'; business_reviewer 'implemented'; test_engineer 'test_authorized'. Implementer, Business Reviewer and Test Engineer sessions stay alive across follow-up calls (registered as `agad-implementer`, `agad-business-reviewer`, `agad-test-engineer` on OMP IRC); choose `fresh: true` when a clean worker session is more useful; the host binds current authority and context.",
    approval: "exec",
    parameters: z.object({
      role: z.enum([
        "scout",
        "implementer",
        "business_reviewer",
        "test_engineer",
        "documentation_steward",
      ]),
      task: z
        .string()
        .describe("What to do/examine, with relevant outcome IDs. Do not restate JSON format."),
      fresh: z
        .boolean()
        .optional()
        .describe("Set true only to discard the kept-alive worker session for this role and spawn a clean session."),
    }),
    async execute(_id, args, signal, _update, ctx) {
      const { role, task, fresh } = args as {
        role: Role;
        task: string;
        fresh?: boolean;
      };
      const run = async () => {
        try {
          return result(await controller.delegate(ctx, role, task, signal, fresh === true));
        } catch (error) {
          throw controller.explain(error, undefined, role);
        }
      };
      // Advisory documentation work can overlap the gated Test Engineer.
      // It never commits a core transition or edits production/test paths.
      return role === "documentation_steward" ? run() : exclusive(run);
    },
  });
  pi.registerTool({
    name: "agad_event",
    label: "Record Architect coordination",
    description:
      "Record only an Architect control event: revise, request_repair, request_test_correction, block, resume. Never supplies human or worker reports. The host binds revision and candidate. Pass typed fields directly (no JSON string). Rejections explain the fix: correct it, do not resend unchanged.",
    approval: "read",
    parameters: z.object({
      type: z.enum(["revise", "request_repair", "request_test_correction", "block", "resume"]),
      reason: z.string().describe("Why this event is recorded"),
      changes_business_semantics: z
        .boolean()
        .optional()
        .describe("request_repair/request_test_correction: must be false; business changes use revise"),
      outcomes: z
        .array(z.string())
        .optional()
        .describe("request_repair/request_test_correction: nonempty approved in-scope outcome IDs, e.g. ['R1']"),
      evidence: z
        .string()
        .optional()
        .describe("request_repair/request_test_correction: concrete defect or stale-candidate evidence"),
      owner: z.string().optional().describe("block: who unblocks"),
      next_action: z.string().optional().describe("block: what happens next"),
    }),
    async execute(_id, args) {
      return exclusive(async () => {
        const input = args as Json;
        try {
          const event = buildEvent(input, [
            "revise",
            "request_repair",
            "request_test_correction",
            "block",
            "resume",
          ]);
          await controller.commit(
            bindEvent({ ...event, actor: "architect" }, controller.facts()),
          );
        } catch (error) {
          throw controller.explain(error, input.type);
        }
        return result({ phase: controller.state.phase });
      });
    },
  });
  pi.registerCommand("agad-status", {
    description: "Show AGAD state without starting a model turn",
    handler: async (_args, ctx) => {
      ctx.ui.notify(JSON.stringify(controller.state, null, 2), "info");
    },
  });
  pi.registerCommand("agad-question", {
    description:
      "Resume the unchanged pending Architect question, with Decision Partner consultation",
    handler: async (_args, ctx) => {
      const answer = await exclusive(() => controller.resume(ctx));
      if (answer.status === "answered") {
        if (answer.error) {
          ctx.ui.notify(`Approval was blocked: ${answer.error}`, "error");
        }
        pi.sendMessage(
          {
            customType: "agad.human-answer",
            content: JSON.stringify(answer),
            display: true,
          },
          { triggerTurn: true },
        );
      }
    },
  });
  pi.registerCommand("agad-cancel", {
    description: "Dismiss the pending developer question without approving",
    handler: async (_args, ctx) => {
      const cancelled = controller.cancelPending();
      if (!cancelled) {
        ctx.ui.notify("No pending question to cancel", "info");
        return;
      }
      ctx.ui.notify("Pending question cancelled", "info");
      pi.sendMessage(
        {
          customType: "agad.human-answer",
          content: JSON.stringify({
            status: "cancelled",
            question_id: cancelled.id,
            approved: false,
          }),
          display: true,
        },
        { triggerTurn: true },
      );
    },
  });
  pi.registerCommand("agad-workers", {
    description: "List persisted AGAD worker sessions for this OMP history",
    handler: async (_args, ctx) => {
      const workers = latestWorkerReferences(ctx.sessionManager.getEntries());
      const inspection =
        workers.length === 0
          ? ""
          : "\n\nLoad an exact JSONL with the OMP SDK's `SessionManager.open(path)` or select it in OMP's session-history UI. " +
            "Opening/resuming is interactive and does not restore AGAD's temporary role restrictions.";
      ctx.ui.notify(`${formatWorkerReferences(workers)}${inspection}`, "info");
    },
  });
}

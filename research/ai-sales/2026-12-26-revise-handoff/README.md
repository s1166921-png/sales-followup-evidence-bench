# AI sales handoff: a correct "wait" can become the wrong decision

**2026-12-26 | Original offline synthetic control.**

A sales handoff says “wait for the approved checklist.” At that moment it is correct. Later, a matching approval arrives; a preferred layout remains unresolved. Should the next agent still wait? A summary carrying only yesterday's state may stall the work; a flat list can also turn a preference into a requirement.

## Try it

From this directory, with Node.js 18+ (standard library only):

```sh
node replay.mjs
```

We use one fictional approved requirements list (mandatory approval revision 2; optional layout revision 1), a fixed opportunity scope, and the same hour-24 evidence in paired rules. As of h8 neither had been approved. The later evidence is independently assumed source-linked, in scope, current revision, with complete coverage where stated.

- **Frozen decision** inherits the earlier hold without revisiting the reason.
- **Flat pending list** rechecks current evidence but treats both requirements and preferences as blocking.
- **Typed current gate** checks mandatory items against current as-known evidence; preserves separate optional status. Conflicting mandatory approval or incomplete coverage triggers manual review; no approval is inferred from received files or another case. A non-blocking preference must have been established as optional by an authorized requirements source, never by the model guessing.

| Named synthetic case | Frozen | Flat | Typed |
|---|---|---|---|
| Mandatory approval pending | hold | hold | hold |
| Required approved, optional pending | hold | hold | ready for review |
| Both approved | hold | ready | ready |
| Only optional approved | hold | hold | hold |
| Other case, old revision, or late approval (3) | hold | hold | hold |
| Approval later revoked | hold | hold | hold |
| Conflicting mandatory state | hold | needs review | needs review |
| Coverage unknown | hold | needs review | needs review |
| Optional conflict with required approved | hold | needs review | ready (optional conflict retained) |

**Correct authored decisions: 6/11, 9/11, 11/11.** The typed gate is also invariant to reversing record order. These deliberately selected cases exercise differences between policies; they are not estimates of model quality or real sales productivity. The latest status rule is toy-specific and assumes source-authorized states; no claim about actual authority or completeness. Ready means ready for human review, not customer contact, delivery acceptance, or permission to make commitments.

## Research context

The Dec 26 Hugging Face Daily Papers endpoint was unavailable at check time (HTTP 400); the Dec 25 list included [State in Plain Words: How Language Reshapes Work Across LLM Agent Handoffs, Sun et al., arXiv:2612.40097v1](https://arxiv.org/abs/2612.40097v1), submitted Dec 24. Sections 3.2 and 7 distinguish factual content, how claims are qualified and conditions for revising judgments. This note applies that idea to an independently constructed business-readiness example. No verified author-linked implementation was located at check time; we did not run the paper's tasks, methods, or models. This is a rule replay inspired by the paper, not its reproduction.

## 中文

销售交接不仅要保存“现在是否能继续”，还要保存**为什么不能继续、哪些是硬条件、什么新证据能解除阻塞**。11 个虚构场景中，沿用旧决定 6/11，全部待办当成阻塞 9/11，区分必需/可选并重新核对证据 11/11。旧版本、不同商机、迟到、撤销、冲突与覆盖不足不会被当成有效批准。所有可选项仍单独呈现，本例未接入任何实际 CRM。

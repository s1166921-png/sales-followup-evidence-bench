# A top-3 sales handoff can miss an in-scope low-ranked constraint
## AI 销售研究：客户交接问“所有已记录的限制条件”，只搜前三条够吗？

2026-12-24 · ID: 2026-12-24-ai-sales-scope-complete

A ranked preview and an exhaustive request have different success criteria. In a handoff, if an authorized opportunity has four recorded constraints, a perfectly ordered top three cannot answer “all four.”

## Reproduce

From the repository root, Node.js 18+ (no installation or network):

```sh
node research/ai-sales/2026-12-24-scope-complete/replay.mjs
```

Both policies receive the same fictional authorized records, known exact opportunity O1 and type constraint, cutoff hour 24, stable ID equivalence and externally specified coverage indicator. Both return `unknown` if coverage is unavailable. Top-3 ranks and returns at most three unique eligible records; scope-all enumerates the eligible IDs in this fixed inventory.

| Policy | Exact expected set or correct unknown |
|---|---:|
| Fixed top-3 | 5/9 |
| Scope-complete enumeration | 9/9 |

Results are unchanged under reversed input order. Four deliberately designed cases contain more than three eligible records, including a low-ranked constraint and duplicate replays. A higher-scoring other-opportunity record or a later-recorded constraint is excluded by the same scope/time filter in both policies. These are nine authored controls, not independent real-world observations or a model quality comparison. Fixed top-k cannot return all items when the required cardinality exceeds k; this is not a ranking-quality failure.

### Separate boundary: even collecting all pages is not enough

A fictional offset list is initially A/B/C/D, total four. Page one yields A/B. Before page two, the source becomes B/C/D/E, still total four. Offset 2 now yields D/E. Four distinct IDs A/B/D/E match neither view; using the pinned first view instead returns A/B/C/D. The script checks this list-slicing control separately; it is **not** included in the 5/9 and 9/9 figures. A retrieval snapshot and report-time cutoff are distinct, and stable count is not evidence of coherent source coverage.

## Application boundary

For requests that truly ask for all recorded constraints, use a bounded scoped enumeration with coherent authorized source coverage, not an arbitrary full scan or unqualified ranked preview. If the source cannot establish completeness, label the list partial or unknown; verified items stay verified. This toy assumes stable same-ID equivalence and known authorized coverage; it does not test conflicting IDs, record corrections, current validity, permissions, source completeness, extraction quality, actual time saving, or any production system. No live CRM or model was run.

中文：交接清单不能因为前三条排名都正确，就把第四条已记录限制遗漏。按商机、记录类型和截止时间筛选后，只有能证明范围内记录查全时才能称为“全部”；分页还必须来自同一可信视图。9 个虚构样例中固定前三条 5/9，按范围枚举 9/9；这仅是确定性规则对照，并非模型准确率或真实业务效果。

## Reading references

Today's 2026-12-24 Hugging Face Daily Papers endpoint was not available at the check (HTTP 400); the latest accessible [2026-12-23 Daily Papers](https://huggingface.co/papers/date/2026-12-23) list included RepeatMem. [RepeatMem v1](https://arxiv.org/abs/2612.34253v1), dated Dec 21 and under review, describes scope-aware candidate selection over reusable access paths, followed by ranking and fusion. [Author repository, inspected revision](https://github.com/asmath472/RepeatMem/tree/a6ad88ec50b136aae7d6ed665120b2012a7bd349). The present experiment borrows the scope-complete query distinction; it does not reproduce RepeatMem's method, runtime, benchmarks or results.

[Elasticsearch pagination documentation](https://www.elastic.co/docs/reference/elasticsearch/rest-apis/paginate-search-results) describes refresh-driven page inconsistency and point-in-time search. It is a design reference for coherent views, not a test of Elasticsearch.

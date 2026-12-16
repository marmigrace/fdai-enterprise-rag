# Idea Research: Secure enterprise RAG with verified citations

- **Slug**: secure-cited-rag
- **Created**: 2026-12-17
- **Evidence confidence (overall)**: low

Confidence is low on demand, because nobody has been asked. It is medium to high on prior art and technical constraints. `cited` means the source below says it. `assumption` means no source.

## Users & Demand

- The owner wants to practise Forward Deployed Engineer skills. [source: owner, pilot approval] (cited, high)
- Enterprise staff need policy answers they can check against the source. [ASSUMPTION] (low). The README states this problem but gives no interview, ticket or usage data.
- A hiring or client audience values a small, measured, secure RAG more than a chat demo. [ASSUMPTION] (low)

## Prior Art

- Azure-Samples/azure-search-openai-demo (MIT) is a public RAG chat app on Azure AI Search and Azure OpenAI. It renders citations and has optional sign-in with document-level access control. Its README warns against production use without more security work. A second basic cited chat on Azure would add little. [S1] (cited, high)
- onyx-dot-app/onyx and infiniflow/ragflow are large, active open-source RAG platforms. Their feature depth was not reviewed. [S2, S3] (cited for activity, high)
- vibrantlabsai/ragas (Apache-2.0) is an existing RAG evaluation library. [S4] (cited, medium)
- The sibling repository `fdai-llm-evaluation` is described as an evaluation harness for RAG applications. Building a second harness here would duplicate it. [S5] (cited, medium)
- Not checked: whether any of the above verifies that a quoted passage exists in the source text. [NEEDS CLARIFICATION]

## Market & Context

- Azure AI Search offers managed document-level access control: native permission filtering and an application-managed security filter. [S6, S7] (cited, high)
- With the security filter pattern, the application must authenticate users, apply the filter to every query and prevent bypasses. [S7] (cited, high)
- Cost of not building it: the owner loses the practice and the portfolio evidence. No business cost is known. [ASSUMPTION] (medium)

## Data & Constraints

- The repository allows synthetic data only, and treats documents and retrieved text as untrusted input. [S8] (cited, high)
- The standard asks for hybrid search, permission filtering before ranking, and a golden set of 30 to 50 questions. [S9] (cited, high)
- pgvector: an approximate index with a `WHERE` filter can return fewer rows than asked. Iterative index scans address this and are on by default from 1.0, with possible performance cost for distance filters. The local adapter needs a test where the caller may read only a small share of chunks. [S10] (cited, high)
- Azure AI Search: semantic ranker runs on the Free tier but is not recommended for large workloads. Managed identity for outbound access is not available on Free. [S11] (cited, medium). The standard notes that Microsoft pages disagree on semantic ranking on Free. [S9]
- Azure AI Search, Azure OpenAI and hosting can incur charges. [S1] (cited, high). No budget is set. [NEEDS CLARIFICATION]
- A matching quote proves the text exists in the source. It does not prove the passage supports the claim. The README promise needs a separate faithfulness measure. [ASSUMPTION: reasoning, not sourced] (high)

## Evidence Against the Idea

- A maintained public sample already covers cited RAG chat with access control on Azure. [S1]
- The managed search service already does hybrid retrieval and permission filtering, so hand-building them is learning value, not product value. [S6, S7]
- There is no observed user demand. [ASSUMPTION]
- The planned stack is wide for one learner: two retrieval adapters, identity, Bicep, evaluation and observability. The first slice could stall before anything runs. [ASSUMPTION] [S8]
- Two retrieval backends can behave differently under filters, which doubles security testing. [ASSUMPTION] [S7, S10]

## Gaps & Open Questions

- [NEEDS CLARIFICATION: Primary skill to practise, and the audience for the evidence.]
- [NEEDS CLARIFICATION: Business scenario and user persona.]
- [NEEDS CLARIFICATION: First-slice boundary and time available.]
- [NEEDS CLARIFICATION: Azure and model budget.]
- [NEEDS CLARIFICATION: Success measures and thresholds.]

## Sources

Read on 2026-12-17. GitHub sources are on an allowlisted host (`github.com`). S6, S7 and S11 came from the Microsoft Learn documentation search connector, not from a direct page fetch, so the assess URL Trust Policy was not applied to them. S9 is the owner's own standard, read from its GitHub repository.

- S1: https://github.com/Azure-Samples/azure-search-openai-demo (README and `docs/login_and_acl.md`)
- S2: https://github.com/onyx-dot-app/onyx
- S3: https://github.com/infiniflow/ragflow
- S4: https://github.com/vibrantlabsai/ragas
- S5: https://github.com/marmigrace/fdai-llm-evaluation (private, description only)
- S6: https://learn.microsoft.com/azure/search/search-document-level-access-overview
- S7: https://learn.microsoft.com/azure/search/search-security-trimming-for-azure-search
- S8: `README.md`, `docs/architecture/solution-overview.md`, `docs/threat-model/README.md`
- S9: https://github.com/marmigrace/engineering-standards/blob/main/docs/ai/rag.md
- S10: https://github.com/pgvector/pgvector
- S11: https://learn.microsoft.com/azure/search/search-sku-tier

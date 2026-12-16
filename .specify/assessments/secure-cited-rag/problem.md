# Problem Definition: Trusted policy answers, shown as a measured case study

- **Slug**: secure-cited-rag
- **Created**: 2026-12-17
- **Inputs used**: intake.md, research.md, and the owner's answers of 2026-12-17

`Fact` means the owner said it or `research.md` cites it. `Assumption` means neither does.

## Problem Statement

The owner needs evidence, for Forward Deployed Engineer hiring reviewers, that they can take a vague customer problem to a measured answer (fact: owner). The stand-in customer problem is that staff cannot trust policy answers that may be out of date, quote the source wrongly or expose what they may not read (assumption: no real customer or user has been asked).

## Affected Users & Stakeholders

- **Users**: an employee and a manager at a fictional company, with different access to HR and IT policies (fact: owner chose the scenario; both people are fictional).
- **Stakeholders**: the repository owner, who decides and does the work. FDE hiring reviewers, who judge the evidence (fact: owner). No reviewer has been asked what they look for (assumption).

## Goals

- A reviewer can follow the path from the vague problem to the measures and the result.
- Each person gets answers only from policies they may read.
- A reader can check every quoted passage against its source.
- A superseded policy does not reach an answer.

## Non-Goals

- A user interface.
- Azure resources, or any spend.
- Real, personal or client data.
- A production service.
- A general evaluation harness. The sibling `fdai-llm-evaluation` repository covers that (fact: its description).

## Success Metrics

Baseline for all: none, because nothing is built.

- 30 golden questions, kept in Git (fact: owner).
- Zero unauthorised passages returned or passed to a model, across all of them (fact: owner; "passed to a model" comes from the constitution).
- Every quote shown is found in its source (fact: owner).
- recall@5 of 0.8 or higher, as a starting target (fact: owner). The figure is not from a benchmark.
- Faithfulness reported separately, with no target yet (fact: owner).
- Zero superseded passages returned (proposed here, not yet agreed).

## Cost of Inaction

The owner has no worked evidence of this skill from this project (assumption: other projects may supply it). No business loses anything, because the company is fictional.

## Open Questions

- [NEEDS CLARIFICATION: How much time can the owner give, and by what date?]
- [NEEDS CLARIFICATION: What do the intended reviewers look for?]
- [NEEDS CLARIFICATION: How is faithfulness judged at no cost: by hand, or by a local model?]
- [NEEDS CLARIFICATION: Do superseded passages count as a pass or fail measure?]

---
title: "{{title}}"
created: {{date}}
updated: {{date}}
tags:
  - kind/paper-review
project:
aliases: []
author: []
year:
venue:
doi:
arxiv:
url:
code:
citekey:
keywords: []
related: []
---


## TL;DR
[In 2–5 Korean sentences, give the problem, mechanism or design, headline result and takeaway. Prioritize method novelty when space is limited.]

## 한 줄 기여
1. [기여 1]
2. [기여 2]
3. [기여 3]

## 문제 설정
- **Task**: [What does the method predict, generate or optimize?]
- **Inputs/outputs**: [Notation and shapes where needed]
- **Assumptions**: [Data, constraints and priors]
- **왜 필요한가 / 기존 방식은 어디서 깨지는가**: [Failure mode or gap]
- **이 논문의 핵심 method claim**: [What changes in the method’s structure?]

## 방법 개요
[Describe the pipeline in about 5–10 lines. Show each stage as `input -> module -> output` where useful. Add a small text diagram if needed.]

## 방법 상세
### 핵심 구성요소
- [Module A: input, output, core operation or equation, and purpose]
- [Module B: difference from prior methods]
- [Module C: connections to other components]

### 데이터 흐름 / 입출력
- **Representation**: [e.g., tokens, graphs, 3D coordinates or latent variables]
- **Per-stage I/O**: [Shape or structure of the tensor or object at each stage]
- **Information bottleneck / inductive bias**: [Where the method imposes a constraint]

### 학습 / 최적화
- **Objective**: [loss, regularizer]
- **Training signal**: [e.g., self-supervised, supervised, reinforcement or contrastive learning]
- **Data**: [dataset, preprocessing]
- **Compute**: [GPU or TPU, step count and batch size, when reported]
- **Hyperparameters**: [Key settings only]

### 추론 / 샘플링
- **Inference procedure**: [test-time pipeline, refinement, reranking]
- **Sampling / decoding**: [e.g., beam search, diffusion steps or autoregressive rollout]
- **Failure mode**: [Inputs on which the method struggles]

## 지표 (수식 + 의미)
<!-- Repeat the following block for each key metric used in Methods or Results. Give its mathematical definition, how the paper calculates it, and pitfalls in interpretation. -->

### Metric: [Name]
- **정의**:
  $$[Put the formula here]$$
- **이 논문에서는 이렇게 계산**:
  - [Averaging: per-sample / per-class / micro vs macro]
  - [Threshold, matching rule, postprocessing]
  - [Confidence interval / seed / repeat]
- **해석**:
  - [Meaning of high and low values]
  - [Factors that affect the metric]
  - [When the metric can mislead]

## 실험
### 실험 설정
- **Datasets**: [Name, size and split]
- **Baselines**: [Why the baseline matters]
- **Evaluation protocol**: [single-run / multi-run / tuning rule]

### 핵심 결과
#### Claim 1
[중요한 claim을 plain language로 쓴다.] (Ref: Figure 3b (page 5), Table 2 (page 6); reported number = [absolute number], delta = [vs baseline])
- **Visual**: [[#Figure 3]] (focus: panels b,d)
- **method 연결**: [Design choice or component effect the result supports]

<!-- Repeat for each claim. Put a same-note visual pointer directly below the explanation without repeating the full embed. -->

### Ablation 및 추가 분석
[State the change, the expected effect and the observed effect.] (Ref: Figure/Table X (page Y))
- **Visual**: [[#Figure X]] (focus: panels [letter])

### 정성 분석
[Describe what the figure shows and what to look for.] (Ref: Figure X (page Y))
- **Visual**: [[#Figure X]] (focus: panels [letter])

## 본문 그림 모음
<!-- Include every numbered main-text figure in paper order. Upload each PNG as <paper-slug>-fig-N.png and embed the exact wikilink returned by attachment_upload. Label supplementary or appendix figures separately when needed. -->

### Figure 1
[Insert the exact wikilink returned by `attachment_upload`, for example `![[Attachments/<paper-slug>-fig-1--<sha12>.png]]`]
- **출처**: Paper Figure 1 (page Y)
- **Panel map**:
  - a) [What this panel shows]
  - b) [What this panel shows]
  - c) [What this panel shows]
- **왜 중요한가**: [Method or result claim supported]
- **어떻게 읽는가**: [Axes, legend and the key comparison for each panel]
- **본문 연결**: [First mention in the relevant method or experiment]

### Figure 2
[Insert the exact wikilink returned by `attachment_upload`, for example `![[Attachments/<paper-slug>-fig-2--<sha12>.png]]`]
- **출처**: Paper Figure 2 (page Y)
- **Panel map**:
  - a) [What this panel shows]
  - b) [What this panel shows]
  - c) [What this panel shows]
- **왜 중요한가**: [Method or result claim supported]
- **어떻게 읽는가**: [Axes, legend and the key comparison for each panel]
- **본문 연결**: [First mention in the relevant method or experiment]

<!-- Continue for Figures 3 through N. For a missing figure, give its number and reason using the Korean omission marker specified in the workflow. -->

## 재사용 가능한 그림 / 표
<!-- Select the figures and tables worth citing from other notes. The full main-text figure collection appears above. -->

### 그림
[Insert the exact wikilink returned by `attachment_upload`, for example `![[Attachments/<paper-slug>-fig-X--<sha12>.png]]`]
- **출처**: Paper Figure X (page Y)
- **Panel map**:
  - a) [What this panel shows]
  - b) [What this panel shows]
- **왜 중요한가**: [Conclusion supported]
- **어떻게 읽는가**: [Axes, legend and key comparison]

### 표
#### Table X (paper)
- **출처**: Paper Table X (page Y)
- **왜 중요한가**: [Conclusion supported]
- **본문 연결**: [First mention in the relevant claim or analysis]

<!-- For a simple table, use Markdown. -->
| Column | Column | Column |
|---|---|---|
| ... | ... | ... |

<!-- For a complex table, use its uploaded image. -->
[Insert the exact wikilink returned by `attachment_upload`, for example `![[Attachments/<paper-slug>-table-X--<sha12>.png]]`]

## 한계와 해석상 주의점
- [Limitations the authors identify]
- [What was left untested]
- [Where the claim may not generalize]

## 재현 메모
- **Code**: [Repository and commit or release]
- **Config**: [Entry point or configuration setting]
- **Gotchas**: [Implementation details that are easy to miss]
- **Method-sensitive knobs**: [Objective, schedule, sampler or threshold that materially affects performance]

## 연결점
- **관련 논문 / 노트**: [[...]], [[...]]
- **내 가설**: [mechanism-level guess]
- **다음에 볼 것**: [Specific next action]

## Checklist
- [ ] TL;DR과 기여가 method novelty를 우선 전달한다
- [ ] 각 핵심 module의 입력/출력/역할이 드러난다
- [ ] objective와 inference 절차가 빠지지 않았다
- [ ] 핵심 metric에 수식과 해석이 들어가 있다
- [ ] 주요 claim이 specific figure/table에 연결되어 있다
- [ ] claim 바로 아래에 same-note visual pointer가 있고, panel-level focus가 적혀 있다
- [ ] main paper body의 Figure 1..N이 업로드되어 반환된 wikilink로 note에 모두 embed되어 있고, 모든 embed가 `attachment_preview`로 열린다
- [ ] 누락된 body figure가 있으면 번호와 이유가 적혀 있다
- [ ] 재사용 가능한 figure/table anchor가 남아 있다

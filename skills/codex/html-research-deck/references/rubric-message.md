# Research seminar message rubric (100 points)

Use `scripts/score_message.py` to measure wording (50 points) and a separate model run to judge the narrative (50 points). For an improvement run, both message and design must score at least 90/100 and both scores must be valid. Use a fresh design judgment for every message iteration.

Content slides exclude the cover and final summary. The summary enters M4, M7, M10 and the deck-level N3 and N5. Visible copy consists of the kicker, title, lane headers (24 px scene text at weight 650), other visible text and closing line. Citation lines are excluded from visible-copy checks. They carry source locators and attribution.

## Measured criteria (50 points)

For each row scored by slide fraction, multiply the passing fraction by the listed points. For M1–M3, measure widths in Hangul character units. Each Latin letter or digit counts as 0.6 and math counts at its rendered width. Banned visible tokens are rubric codes `CR1`, `CR2`, `CR3`, `ED1`, `RQ1`, `DU1` and paper locators `§`, `Table n`, `Fig. n`, `Appendix`, `Observation n`.

| Code | Criterion | Points | Measurement |
|---|---|---:|---|
| M1 | Title conveys the point | 6 | Per content slide, the title has at most 34 width units, fewer than 3 number groups, fewer than 2 multiplication signs (`×`) and no banned token. It has no Korean section-name prefix followed by an optional number and a colon. The matched section names appear below. |
| M2 | Kicker forms an outline | 4 | Per content slide, use exactly one spaced middle dot in `section · subtopic`, with section width ≤ 14 and subtopic width ≤ 24. Cap the total at 2 points if there are more than 6 distinct valid sections. |
| M3 | Closing line gives a lesson or evidential number | 6 | Per content slide, the closing line is present, spans 12–48 width units, uses at most 2 number groups, contains no banned token and has token-set Jaccard similarity < 0.6 with the title. |
| M4 | Terminology | 10 | (a) Multiply 4 by the fraction of non-cover slides free of banned tokens. (b) Multiply 6 by the fraction of glossary entries whose `avoid` forms never appear in visible copy across the deck. Each caller-owned `work/storyline-v1.json` glossary entry gives one `use` and its `avoid` forms. Builders cannot edit it. Without a glossary, score the fraction of terms in the fixed fallback list below that never appear. Use the paper's English for field terms and ordinary words for setup-specific names. |
| M5 | Number budget | 4 | Per content slide, at most 3 number groups across the kicker, title, closing line and lane headers. Exclude chart ticks. |
| M6 | Early promise and audience connection | 4 | Award 2 for a visible talk promise beginning with `이 발표` or `오늘` on slides 2–4, including a lane header or closing line. Award 2 for an audience-hook token on slides 2–3. See the token list below. |
| M7 | Evidence qualifiers in the citation line | 4 | On every applicable non-cover slide, when notes identify a schematic, coordinate reading or presenter interpretation, hypothesis, translation, framing, opinion or analogy, disclose it in the citation line. Multiply 4 by the compliant fraction, or award 4 if none apply. The literal detection and citation terms are listed below. |
| M8 | Colon-free headings and closing lines | 4 | Per content slide, no `:` or `：` in the title, closing line or lane headers. Kicker middle dots and chart ticks are outside this check. |
| M9 | No parenthetical glosses or tags | 4 | Per content slide, check the title, closing line, lane headers and visible text for parentheses with no number. Exempt numeric information, unit-only parentheses, the citation line, chart ticks and mathematical notation. |
| M10 | Attribution confined to citation lines and notes | 4 | Per non-cover slide, no `저자`, `발표자`, `모식` or `번역` in the kicker, title, lane headers, other visible text or closing line. |

Literal inputs for the Korean checks:

- M1 section names: `결과`, `배경`, `방법`, `분석`, `사례`, `발견`, `정리`, `프로토콜`, `평가`, `게임 설정`, `실험 설정`, `요약`, `한 장 요약`.
- M4 fallback list: `DEF`, `HP`, `EMI`, `openapi`, `hardened`, `pp`, `루브릭`, `스캐폴딩`, `베이스라인`, `문턱`, `궤적`, `세션`, `가족`, `탐색 격차`, `균형 표본`, `반사실`. Keep academic terms such as SCM, ICC, Spearman and Pareto in English.
- M6 audience hook: `우리`, `연구실`, `신약`, `스크리닝`, `실험 데이터`, `구조 데이터`, `여러분`, `우리 데이터`.
- M7 detects `모식`, `좌표에서`, or `발표자` followed by `해석`, `가설`, `번역`, `프레이밍` or `의견` in notes. A citation mark contains `모식`, `좌표` or `발표자`. Disclose presenter analogies in the citation line as well.

Set equations in KaTeX with `.fx` blocks or `$…$`. In `deck_copy.py`, the TeX source is stored as `math`. M4 terminology, M5 numbers and M9 parentheses operate on `visible` prose with math removed.

## Judged criteria

Use the copy dump, paper abstract and scope, and a single contact sheet. The independent judge did not build the deck. For cross-builder comparisons, keep the judge fixed at `claude-opus-5-5` with `max` effort. On each content slide, N1, N2 and N4 receive 2 for meeting the criterion, 1 for one noticeable defect, or 0 for two or more defects or for missing the point. Multiply each criterion's mean by its weight divided by 2. Judge N3 and N5 once for the entire deck, including the summary.

| Code | Criterion | Points | Evidence |
|---|---|---:|---|
| N1 | Title and closing line serve distinct purposes | 12 | The title joins the topic to the point in the audience's language. Avoid section-name headings, variable lists and label–colon constructions. The closing line states the lesson or an evidential number, adds to the title and has no attribution or talk-promise prefix. |
| N2 | Terms and numbers | 8 | Use context-dependent academic terms in the paper's original English spelling. Deduct for forced translations or metaphors. Use plain language for names private to one setup and consistent terms throughout. Avoid parenthetical glosses, parenthetical tags and rubric codes. Keep source locators and author/presenter attribution in the citation line, where they are appropriate and required by the relevant criteria. Show few numbers, in comparison. |
| N3 | Narrative flow | 10 | Score 0–10. A familiar situation opens the talk, its relevance leads to the method or setting, discoveries build in order of surprise and the final insight returns to the audience. Kickers form an outline and closing lines carry the story forward. Cite evidence. |
| N4 | Memorable phrasing | 8 | Each slide has one restrained, memorable phrase such as a balanced pair, a reversal, a concrete number or an analogy. |
| N5 | Scope and attribution | 12 | Start at 12. Deduct 3 per overstatement, claim beyond the measured subjects, data or conditions, or confusion between the paper's claims and the presenter's own interpretation. Check that interpretations, schematics and translations are marked. Quote each occurrence and its slide number. Floor 0. |

Require a slide number and a quotation for each deduction. Unsupported judgments are invalid. Write the judge's evidence and summary in Korean.

## Scoring integrity

1. Freeze SHA-256 for this file, `judge-message-prompt.md`, `score_message.py` and `deck_copy.py` in `deck/qa/rubric-message-frozen.json`. A mismatch invalidates the score. Obtain user approval before changing any criterion, weight or threshold and freeze the approved version again.
2. Preserve the raw independent result in `deck/qa/judge-msg-<timestamp>.json`. The builder may neither write nor edit judge or score files, and the judge has no access to builder materials or earlier judgments.
3. Preserve the slide count and approved `id`, `role` and `evidence` in `work/storyline-v1.json`. Messages, titles, closing lines and transitions may change in a message iteration. Keep slides separate and leave slides with `owner: user` to the user.
4. Preserve the design hashes in `deck/qa/rubric-frozen.json`. Re-evaluate design with a fresh judgment on every message iteration. Require valid scores of at least 90 on both dimensions.
5. Use the paper's printed numbers, add no new values during copy revision and rerun `fact_check.py` each iteration. Preserve who made each claim.
6. User review is the final approval.

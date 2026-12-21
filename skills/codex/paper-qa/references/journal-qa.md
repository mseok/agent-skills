# Journal pre-submission QA checklist

Pre-submission checklist for Nature-family journals and general scientific journals. Official instructions for the specific target journal always take precedence.

## 1. Budgets and display-item caps

- **Main-text word count.** Check the estimated main-text word count (excluding abstract, Methods, references and captions, per journal rule) against the target journal's cap (for example, *Nature* ~3,000 words; *Nature Methods* / *Nature Machine Intelligence* / *Nature Biotechnology* typically 3,500–5,000 words).
- **Abstract / summary paragraph.** Verify format matches the target (unlabeled ~200-word summary paragraph for *Nature*; labeled ~150-word abstract for most sister journals) and contains no raw LaTeX macros when pasted into submission portals.
- **Display items.** Verify main-text figure + table count fits the journal cap (often 4–6) and **Extended Data** figures/tables fit the cap (typically at most 10 in *Nature*). Confirm every Extended Data item directly supports a main-text claim, while long protocols, derivations and exhaustive parameter tables sit in **Supplementary Information (SI)**.
- **Reference budget.** Check main-text reference count against journal limits (often ~50–70 for main text, with additional references allowed in Methods).

## 2. Structure and journal prose compliance

- **Methods placement and self-containment.** When Methods sit at the end, verify Results gives enough high-level setup context to follow each comparison without duplicating protocol details, and Methods re-expands acronyms at first use and specifies exact repeats, statistical tests, paired vs. unpaired design and error-bar definitions.
- **Results headings and prose.** Verify Results subsection headings are full-sentence declarative findings with their scope (not generic labels), paragraphs contain continuous prose without bold run-in labels (`\paragraph{}` or `**Label.**`), and figures are cited inline in parentheses (`(Fig. 2a)`), never in headings.
- **Captions and cross-file sync.** Proofread every Main, Extended Data and Supplementary caption to main-text standards; verify every `Fig.`, `Extended Data Fig./Table` and `Supplementary Note/Table/Fig.` pointer resolves to an existing item with matching numbers, units and method names.

## 3. Mandatory declarations and ethics

- Verify all journal-required end-matter statements exist and are non-placeholder: **Data Availability** (accession codes/repositories), **Code Availability** (public repo + archival DOI/release tag where required), **Author Contributions**, **Competing Interests**, **Funding/Acknowledgments** and **Ethics / IRB / Animal approval** (where applicable).
- Cross-check numerical claims, sample sizes (*n*), exclusion criteria and statistical methods against the **Reporting Summary** (if supplied).

## 4. Citations and BibTeX (journal style)

- Confirm citation style matches the target journal (numbered superscripts by default in Nature-family; flag accidental author-year `\citet`/`\citep` unless the journal uses author-year).
- Verify `.bib` entries preserve required journal fields (**journal abbreviation, volume, pages or article number, year, DOI**); never strip volume/pages on journal bibliographies.
- Flag duplicate keys, duplicate titles, missing cited keys and arXiv preprints that have since been published (verified in Phase 5 via `reference-verification`).

## 5. Compiled PDF visual and original figure QA

- **Print-size legibility.** Inspect every original figure file from `\includegraphics` and every compiled PDF page: text and tick labels remain readable at final column width (typically >= 5–7 pt), curves and markers are vector or >= 300–600 dpi raster, and no axis labels, legends or error bars are clipped or overlapping.
- **Panel consistency.** Panel letters (`a, b, c`) match exact style, case and order across figure artwork, captions and main-text callouts.
- **Tables and submission formatting.** Check table alignment, units, metric directions, ± definitions and clean page breaks; confirm initial-review formatting requirements (such as line numbers or double spacing, when requested by the target journal) and confirm all author comment macros and internal `%` notes are stripped before upload.

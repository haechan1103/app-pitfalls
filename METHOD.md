# How to read the numbers

The [catalog](skills/app-pitfalls/references/index.md) helps you choose tests. The frequency of a phrase in this sample cannot tell you how often a particular app will fail. The [published counts](skills/app-pitfalls/data/stats.json) and [snapshot history](skills/app-pitfalls/data/history.json) contain aggregates. The DailyBite sample and its 30 practice reviews are fictional and excluded from these numbers.

## App Store reviews

The December 26, 2026 snapshot includes 46,387 distinct one- to three-star reviews from 3,058 charted iOS apps in Brazil, France, Japan, South Korea, Spain and the US. Posting dates run from October 29 through December 24, 2026. We kept reviews that passed the intake filter and removed flagged duplicates, withdrawn or expired entries, and entries flagged for personal information. We also deduplicated by content hash and by review ID across storefronts.

- **Phrase survey** — [12 sets of expressions](skills/app-pitfalls/scripts/review_signals.py) in English, French, Japanese, Korean, Portuguese and Spanish matched 4,546 of those 46,387 reviews. Each review contributes at most once per topic. A reference to notifications can be neutral. A negation can also match. A paraphrase can be missed.
- **Malfunction ranking** — 1,688 reviews in that same sample had a malfunction classification and an English problem summary. These cover 440 apps and November 2–30, 2026. We applied pattern rules to the summaries. Of these, 1,354 matched at least one pattern. All 1,688 remain in the denominator. The two samples overlap, so do not add them.

A local review export uses a simpler deduplication rule. It counts identical normalized texts once, considering the first 8,000 characters of each entry. The export stays separate from the published samples.

## Public issue trackers

The [34 repositories](skills/app-pitfalls/data/stats.json) supplied up to 500 recently updated closed issues each, using the project's bug label. We sampled 13,495 issues. Of those, 10,925 were closed as completed. We set aside 225 titles matching exclusions such as build problems or feature requests. The 10,700 remaining issues closed between September 22, 2013 and December 25, 2026.

We matched normalized issue titles against pattern rules. A total of 6,571 matched one or more patterns. The denominator includes the 4,129 unmatched issues. For 4,009 issues, at least one of the first five linked closing pull requests was public and merged. The link alone cannot establish that a fix reached users. Public trackers favor open-source clients, and the cap limits the influence of any one project.

## From samples to tests

The index sorts by the larger of the two sample shares for each pattern. A single item can match several patterns. The percentages in a column need not sum to 100%. App-type tables require at least 40 classified reviews for that type. The raw review texts, issue titles and private classification pipeline are excluded, so the ranking cannot be reconstructed from this repository alone.

The [first pass](skills/app-pitfalls/scripts/first_run.py) looks for recognizable code in up to 2,500 source files or 48 MiB and skips files larger than 512 KiB. It prioritizes matching topics from your own review export, then uses a fixed order that puts high-impact flows first. Suggested scenarios are written by the maintainers. They are prompts for investigation. They do not run your app, confirm a defect or award points.

Only a [graded checkup](skills/app-pitfalls/references/checkup.md) has a score. Divide passing checks by the sum of passing, partial and failing checks. Unknown and inapplicable checks get separate counts. Rechecks compare the intersection of judged IDs, so dropping a failing item cannot count as a fix.

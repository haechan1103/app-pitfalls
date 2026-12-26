# App Pitfalls

**What would make someone leave your app a one-star review?**<br>
**내 앱에 별점 1점이 달린다면 어디에서 막혔을까?**

App Pitfalls helps Codex, Claude Code and Cursor trace potential bugs in your code. See the file, line and steps to reproduce each issue right in your terminal or chat.

Codex, Claude Code, Cursor에서 앱 코드를 따라가며 사용자가 막힐 만한 곳을 찾습니다. 파일과 줄 번호, 재현 방법을 터미널이나 대화창에서 바로 확인하세요.

[🇺🇸 English guide](#english-guide) · [🇰🇷 한국어 사용법](README.ko.md) · [Download ZIP · ZIP 받기](https://github.com/haechan1103/app-pitfalls/releases/latest/download/app-pitfalls.zip)

## Quick start · 바로 시작하기

Run this command in your project folder, choose your tools and open a new chat.<br>
프로젝트 폴더에서 아래 명령을 실행하고 사용할 도구를 선택한 뒤 새 대화를 여세요.

```sh
npx skills add haechan1103/app-pitfalls --skill app-pitfalls
```

**Codex** `$app-pitfalls` · **Claude Code** `/app-pitfalls`

> Find three things that could earn this app a one-star review. Show me how to reproduce each one. Leave the code unchanged.
>
> 이 앱에 별점 1점이 달릴 만한 문제 3개를 찾아줘. 각각 어떻게 재현하는지 알려줘. 코드는 고치지 마.

## English guide

Here’s an example from DailyBite, a fictional ordering app.

> **1. A newer build can get stuck on the update screen.**
>
> [src/update/versionGate.ts:10](skills/app-pitfalls/evals/checkup-finds-planted-gaps/files/dailybite/src/update/versionGate.ts#L10) compares version strings. In a text comparison, `1.10` sorts before `1.9`.
>
> **Reproduce**　Set the minimum version to `1.9` and launch `1.10`.
>
> **Expected**　The app opens. Compare numeric segments and keep this pair as a regression test.

Continue the conversation with **“Write a test for #1.”**

### With your project open

After installing with the [skills CLI](https://github.com/vercel-labs/skills), try a prompt for your tool. Add a review export to prioritize the problems your users mention most.

| Tool | Try this in the conversation |
|---|---|
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `$app-pitfalls What three things could earn this app a one-star review? Show the file, line and a way to reproduce each one. Leave my code unchanged.` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `/app-pitfalls Trace what happens if the app closes immediately after payment. Can the order be lost?` |
| [Cursor](https://cursor.com/docs/context/skills), [Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/), [GitHub Copilot](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) | `Use the app-pitfalls skill to review the sign-in flow I just changed. Which failure should I test first?` |

For a manual installation, extract the [skill ZIP](https://github.com/haechan1103/app-pitfalls/releases/latest/download/app-pitfalls.zip) and copy the entire `app-pitfalls` folder into the project's `.agents/skills/`. For Claude Code use `.claude/skills/`. Check for an older personal installation if you see the wrong version. Some agents require a trusted workspace to enable project skills. The helpers use Python 3.9+ and the standard library.

### In a chat with a review export

[Download the skill ZIP](https://github.com/haechan1103/app-pitfalls/releases/latest/download/app-pitfalls.zip) · [Inspect the skill first](skills/app-pitfalls)

- **[Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)** — enable code execution and upload the ZIP via **Plugins → Add → Upload plugin**. If you see **Customize**, use **Skills → + → Create skill → Upload a skill**.
- **[ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)** — if your workspace supports skill uploads, use **Plugins → Skills → Add → Upload from your computer**. Type `@` to select the skill in chat.

Installing a skill gives a chat no automatic access to your local project. Attach a redacted review export or source files you are allowed to share. Try “Group the two most common complaints and show where to look in the attached code.” When scripts or external connections are unavailable, use the supplied material for a manual review.

## Try it before sharing any code

From a clone of this repository, run the offline scenario picker. It prints three tests for payment, notifications and updates in your terminal. The fictional app needs no installation or real payment.

```sh
python3 skills/app-pitfalls/scripts/first_run.py --demo
```

The [payment flow](skills/app-pitfalls/evals/checkup-finds-planted-gaps/files/dailybite/src/checkout/pay.ts#L16) calls the server after the payment sheet closes. Stop the app before that call. Does the order still appear? The client tells you where the request could be lost. It takes server evidence to establish what actually happened to the order.

Try the [30 synthetic reviews](skills/app-pitfalls/evals/reviews-to-code/files/reviews.txt). Seven texts mention sign-in failures, so the sign-in test moves to the top.

```sh
SK=skills/app-pitfalls
python3 "$SK/scripts/first_run.py" --demo --reviews "$SK/evals/reviews-to-code/files/reviews.txt"
```

## Choose your next check

| Goal | Ask your agent |
|---|---|
| Review a change | “Check the flows changed since main. Which regression should I test first?” |
| Make sense of reviews | “Group this review export by problem. Map the top two to my code. Keep pricing and missing features separate.” |
| Check before launch | “Trace the main journey, rank findings by impact and show the score and any missing evidence here. Leave my code unchanged.” |
| Verify a fix | “Recheck the same items as my last saved checkup. Show newly passing checks, regressions and anything you could no longer verify.” |
| Plan a product | “I’m building a meal pickup app. Which payment, coupon and notification decisions should I make before coding?” |

The checkup records **pass, partial, gap, unknown and not applicable**. Only the first three enter the score. An unknown server behavior stays unknown. To compare the same checks later, ask the agent to save a local record. Results appear in the conversation by default. Ask for an HTML export if you want to select items and copy a test plan or repair request.

### Use the tools directly

From a clone of this repository, point `APP` at your project. These commands print suggestions without grading or editing the app.

```sh
SK=skills/app-pitfalls
APP=/path/to/your/app
python3 "$SK/scripts/first_run.py" --project "$APP"
python3 "$SK/scripts/first_run.py" --project "$APP" --base main
python3 "$SK/scripts/first_run.py" --project "$APP" --reviews feedback.csv
python3 "$SK/scripts/review_signals.py" feedback.csv
```

Read a saved checkup with `python3 "$SK/scripts/report.py" --project "$APP"`. Append `--details` for all check IDs and passing items.

Use `--changed` for local changes since HEAD, `--base <ref>` to compare against a branch or commit, or `--lang ko` for Korean. [Review formats and examples](skills/app-pitfalls/references/feedback.md) · [How scoring works](skills/app-pitfalls/references/checkup.md)

## What the numbers mean

[Browse the 53 patterns](skills/app-pitfalls/references/index.md) · [How the samples were counted](METHOD.md)

- **46,387** one- to three-star reviews across **3,058** charted iOS apps were screened for phrases in six languages. A smaller subset of **1,688** reviews classified as malfunctions supplies the review ranking.
- **10,700** bug-labelled reports closed as completed across **34** public repositories supply a separate ranking. **4,009** link to a merged pull request.
- **440 checks** and **26 hands-on scenarios** turn these observations into engineering questions. The sample guides test selection. Only project evidence can establish a defect.

The scanner and scorecard run locally. A coding agent uses its own configured data policy. Optional store searches, public review fetching and an explicitly authorized latency check contact their respective services. Reports can contain file paths and private notes. Keep `.app-pitfalls/` out of public commits.

[MIT license](LICENSE) · Maintained by [Lodeary](https://lodeary.com)

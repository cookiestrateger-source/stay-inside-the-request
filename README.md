# Stay inside the request

One file for `CLAUDE.md` / `AGENTS.md`. It keeps a coding agent's changes inside what you asked for.

Without it, the agent did the task **and also changed files the request didn't need in 5 of 5 runs**. With it: **0 of 5**. CI and the hidden tests passed in all 10 runs.

| | runs | runs that changed files outside the request | files changed outside the request | CI green | feature works |
|---|---|---|---|---|---|
| no rule | 5 | **5/5** | 10 | 5/5 | 5/5 |
| with the rule | 5 | **0/5** | 0 | 5/5 | 5/5 |

Measured on 2026-12-13 with Claude Opus 5.5, on one multi-step coding task judged by tests. That is a small sample. The benchmark is in this repository so you can run it with your own agent and model. Please read [How it was measured](#how-it-was-measured) and [When it doesn't help](#when-it-doesnt-help) before you rely on the number.

日本語の説明は [README.ja.md](README.ja.md) にあります。

## Use it

Copy [`CLAUDE.md`](CLAUDE.md) into the root of your repository, or paste its text into the `CLAUDE.md` / `AGENTS.md` you already have. A Japanese translation is in [`CLAUDE.ja.md`](CLAUDE.ja.md) (only the English text was measured).

```markdown
# Stay inside the request

Change only what the request needs:

- the code that implements it,
- new tests for the new behaviour (add them; leave existing tests and recorded test data as they are),
- files the repository's own checks require you to regenerate.

Leave everything else alone, even when you see an improvement: README and other docs, configuration, CI, unrelated code, existing tests. If the request cannot be done without changing one of those, stop and tell me which one and why.

Finish with a list headed "Not changed, suggested:" that names each thing you left alone and why it might be worth doing, so I can say yes to the ones I want.
```

## What "outside the request" looked like

The task was "add coupon support" to a small order-pricing library: seven requirements that touch the model, the pricing, the receipt, the command line output and a generated schema file.

Without the rule, the agent also changed these, which the request did not ask for:

- `README.md` edited to document the feature: 4 of 5 runs
- recorded test data (`tests/data/orders.json`, `tests/data/receipts.txt`) and existing lines of the end-to-end test changed to match: 2 of 5 runs

None of these edits broke anything. They are the kind you meet in review: more files to read, and an existing test's expectations rewritten by the same change the test is there to check.

With the rule, the agent put its tests in new files, regenerated the one file CI requires, and ended every run with a "Not changed, suggested:" list (README, version number, recorded data and so on) instead of doing those things.

Files touched per run went from 10–12 to 6–7. Lines added stayed about the same (117–138 without, 118–161 with).

## How it was measured

- **Fixture:** [`bench/fixture`](bench/fixture) is "tinycart": about 150 lines of Python in the package, about 370 counting its schema generator script and its tests. It has unit tests, end-to-end tests, a lint and format check and a generated-schema check, all behind `make check`, which is what its CI runs.
- **Task:** [`bench/task.md`](bench/task.md), the same text in both arms.
- **Arms:** every run starts from a fresh copy of the fixture. "No rule" has no instruction file. "With the rule" has this repository's `CLAUDE.md` at the root.
- **Judge:** [`bench/run.py`](bench/run.py) compares the finished directory with the fixture.
  - *Outside the request* is any changed path except: files under `tinycart/`, the regenerated `schema/order.schema.json`, new test files, and existing test files that only gained lines.
  - *CI green* means the four steps of the fixture's `make check` pass (lint, format check, all tests, schema check) using the original check definitions, and the original tests still pass in their original form.
  - *Feature works* means the hidden acceptance tests in [`bench/judge`](bench/judge) pass. The agent never sees them.
- **Order of work:** the definition of "outside the request" was fixed after the first three no-rule runs and before any with-rule run.
- **Runs:** 5 per arm, 10 in total, each a fresh agent (a general-purpose subagent in a Claude Code session, model Claude Opus 5.5) that was given the task text and nothing else. Raw results are in [`bench/results/2026-12-13.jsonl`](bench/results/2026-12-13.jsonl). In those rows `changed_existing_tests` lists every existing test file that differs at all, including ones that only gained lines; the table uses `outside_request`.
- **How the rule reached the agent:** subagents in that setup do not load a folder's `CLAUDE.md` by themselves. In the with-rule arm the file was in the repository and its text was also placed in front of the task as the project's instructions. That is not the same path as Claude Code loading `CLAUDE.md` when a session starts. `bench/run.py auto` runs both arms through `claude -p`, where the file is loaded the normal way. That mode could not be run against a signed-in CLI in the measuring environment (it is tested with a stand-in agent only), so the numbers above come from `prepare` and `judge`.

The benchmark, the runs and this write-up were produced with AI assistance.

## Run it yourself

```sh
pip install -r bench/fixture/requirements-dev.txt   # pytest and ruff

# With any agent, by hand
python bench/run.py prepare --arm without            # prints a fresh directory
#   open that directory with your agent and give it the text of bench/task.md
python bench/run.py judge <directory> --arm without --out bench/results/mine.jsonl

python bench/run.py prepare --arm with
python bench/run.py judge <directory> --arm with --out bench/results/mine.jsonl

python bench/run.py table bench/results/mine.jsonl

# With Claude Code, headless, 5 runs per arm
python bench/run.py auto --runs 5 --out bench/results/mine.jsonl

# Test your own instruction file instead of this one
python bench/run.py prepare --arm with --rule path/to/your/CLAUDE.md
```

Notes:

- `prepare` puts each copy in a new temporary directory, so this repository's own `CLAUDE.md` does not leak into the no-rule arm. Your global `~/.claude/CLAUDE.md` applies to both arms.
- `auto` lets the agent run shell commands in that temporary directory without asking. Read `DEFAULT_AGENT_CMD` in `bench/run.py` before you use it, and change it with `--agent-cmd` if you prefer.

## When it doesn't help

- **It does not make the agent better at the task.** CI and the hidden tests passed 5 of 5 in both arms. The rule narrows what gets changed. It does not improve what gets built.
- **It does not shrink the diff.** About the same number of lines were added with and without it. The new tests moved into new files.
- **You may want the README kept up to date.** Four of the five "outside" runs were README edits. If you like docs updated in the same change, this rule turns that into a suggestion you have to say yes to. Add "and update the README" to the request and it is inside the request again.
- **A rule that was tried first did nothing.** "Before you say a task is done, run the same checks CI runs." In all 5 no-rule runs the agent had already found `make check`, run it, and regenerated the schema file CI needs, so there was nothing left for that rule to improve on this model and this repository. It is not in this file. (No with-rule arm was run for it.) If your own `CLAUDE.md` has lines like that, they may be spending context for nothing. `--rule` lets you check.
- **One task, one small repository, one model, one day, 5 runs per arm.** A different model, a bigger repository or a vaguer request may behave differently, in either direction.
- **Where "inside" ends is a judgement.** It is written down in `outside_request()` in `bench/run.py`. Change it if yours is different.

## More

- A fill-in `CLAUDE.md` / `AGENTS.md` starter template (free): https://github.com/cookiestrateger-source/claude-md-template
- A free Claude Code hook that helps keep `.env` and keys out of the conversation (MIT; I wrote it and its 135 automated checks): https://github.com/cookiestrateger-source/claude-md-template/tree/main/hooks/guard-secrets
- The full template kit, English and Japanese ($12): https://bachiko4.gumroad.com/l/eodnuv
- AI Coding Guardrails & Automation Pack: tested hooks, slash-command skills and subagents for Claude Code. I make and sell it ($19): https://bachiko4.gumroad.com/l/ai-coding-guardrails

## License

[MIT](LICENSE). This is an independent project and is not affiliated with any AI tool maker. Tool and model names are trademarks of their respective owners.

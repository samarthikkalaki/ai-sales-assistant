# AI Workflow Rules — AI Sales Assistant

## Workflow for every spec

1. Read `project-overview.md`, `architecture-context.md`,
   `code-standards.md`, this file, and the current feature spec
2. Propose a short plan: files to change, tests to add, open questions
3. Wait for the human to approve the plan
4. Write the tests, then the code
5. Run Ruff and pytest, and fix failures
6. Check the work against each acceptance criterion, with proof (test name or
   command output)
7. Summarise each changed file: what it does and why
8. Stop for human review. Do not start the next spec.

## Never do

- Never read, write, print, copy or delete `.env`. Only `.env.example` is
  touched. The app may load `.env` when it runs.
- Never run `git commit` or `git push`, and never merge a branch or pull request. The human does all of these.
- Never write or edit code in `app/sql_safety/`. The human writes it. The
  agent may write its tests and point out problems.
- Never weaken, skip or delete a test to make it pass
- Never change eval questions or expected answers to raise the score
- Never build anything from "Future scope"
- Never install or authorise MCP servers, skills or external tools
- Never start, quit or restart desktop applications such as Docker Desktop

## Ask first

- Adding a dependency that the spec does not name
- Running evals or anything else that makes many LLM or Pinecone calls
- Changing a table, the API response or a locked context file
- Deleting files or database data, except in the test database
- Any choice the spec does not cover: suggest one option and say why

## Allowed without asking

- Reading project files other than `.env`
- Editing files that the approved plan names
- Running Ruff and pytest
- Starting and stopping this project's own Docker Compose containers, without
  deleting their data

## When something goes wrong

- If a spec conflicts with a context file, stop and report it
- If the same problem is not fixed after two attempts, stop and explain what
  was tried
- Small mismatch with the spec: fix it in place
- Wrong structure or approach: undo it and rebuild from the spec

## Prompt, model and retrieval changes

- Once the eval set exists (spec 05), record the score before and after
- If the score drops, do not keep the change without human approval

## Git, done by the human

- One branch and one pull request per spec
- Merge only when CI passes and the review is done

## Progress tracking

- `context/progress-tracker.md`: at most 5 lines per spec, covering status,
  what was built, deviations and eval score
- `context/decisions/`: one short file per important decision, covering the
  problem, the choice and the reason

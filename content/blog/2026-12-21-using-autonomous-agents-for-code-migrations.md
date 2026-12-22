Title: Using autonomous agents for code migrations
Date: 2026-12-21
Category: Architecture & Infrastructure
Description: How I use cloud agents to perform large code migrations
Tags: Developer Experience, Technical Debt, Engineering Culture

Up until recently I ran my agents mostly on my laptop. It's straightforward, but
doesn't really scale well because of CPU and disk space reasons. Running them in
the cloud scales those resources much better, but doing so for iOS development
is the opposite of straightforward because it requires a Mac.

Over the last few months there have been a few companies that started to offer
Macs in the cloud with relatively little setup. This prompted me to try my hand
at scaling that workflow through a major code migration.

**Goal**: modularization of the monolithic Speak iOS app (800k lines of code)  
**Result**: 90% completion in 4 weeks, ~120 modules created in almost 900 PRs

Scaling AI through cloud agents is especially helpful for migrations:
repeatable, verifiable tasks (no change in user-facing behavior) with a clear
outcome is perfect for agents.

## The setup

Before explaining my process, a little bit about the requirements and setup:

* **Cloud (Mac) machine with always-on agents**: I used [Devin Bots], but Claude
  Duet, ChatGPT bots would likely work as well
* **Tokens**: I spent just over $5000 in tokens which is a steal for this work
* **CI**: CI had to be fast and reliable. Halfway through I set up a merge queue
  because the constant module graph changes broke `main` too much.

## The process

### Step 1: Plan mode

This is not the time to skip plan mode or have the agent come up with one,
realize how dense its output is, and respond with "sg, build it and make no
mistakes". I strongly prefer interactive HTML artifacts for this, with easy to
understand diagrams and other rich content.

The details of the plan depend a little bit on the specific migration, but I
wanted to at least clarify:

**The scope of the migration**  
The full app, including widgets and tests. No files should be left in the main
app target. Anything that required major refactoring/untangling was out
of scope for now, but still captured with a `hard` label. I also had the agent
put together a rough list of existing modules and likely future modules.

**What one unit of work looks like**  
This varies: it could be a file, a feature that's relatively self-contained, or
a type + its dependent types. Sometimes all that's needed is for a file to move
from one place to another. Sometimes a type and its functions needed to be made
public. Sometimes the move required more intelligence in refactoring,
moving tests and fixtures, etc. over as well.

**The number of total (estimated) units of work**  
A best effort guess, especially in this case because that number will likely
change as new changes get merged and new modules created. It was still
helpful to understand how many files and anticipated modules there would be.

**Its ability to parallelize the work**  
After the agent defined all the work, I wanted it to identify its own
dependencies: module A has to come after module B, which requires C to be done,
but D, E, and F can all be done in parallel.

**What we could do to automate the verification**  
How do we manage regression risk? Since the unit of work is generally at the
type/file level, unit tests would likely be enough. For the riskier moves I'd do
a more thorough QA pass. I didn't fully know upfront how many cases that would
entail, but it could potentially be a bottleneck.

### Step 2: Bookkeeping

The plan was in place but it needed to be accessible to both the cloud agent and
my local machine so I stored it in a new Linear project. I also had the agent
create a batch of initial tickets labeled `easy`, `medium`, or `hard` based on
expected difficulty level.

With a migration like this, future work would be defined as the migration
progressed, and everything would be coordinated through Linear: agents update
ticket status, decide if a ticket is blocked on another ticket, update
difficulty label as work gets migrated, etc.

The plan and all of these tickets were pretty AI sloppy with mostly agentic language (lots of
em dashes) and not really intended for human reading. Future tooling can
probably make that a little more hidden.

### Step 3: Train the bots

Go time. I kicked off 2-3 PRs to see the result and if I was happy with it.
I started with `easy` labels, so they were pretty much good right away.

To also see how it would handle `medium` tickets, I triggered some of those as
well. I reviewed them as normal, then merged them.

As I recognized patterns of the migration, I told the agent what to change in
the future: "don't automatically make everything `public`", "create stacked PRs
in GitHub", or "prioritize core modules to unblock feature modules more".

I also asked the agent itself for its own feedback: "what patterns did you
recognize in the previous PRs that we can handle better and should capture in
the plan?"

The goal here is to become comfortable with the changes the agent can make
autonomously. After a few PRs with no comments on my part, I started ramping up
the pace.

### Step 4: Autonomous agents

Now that I had confidence the agent would do the right thing, I told it to
"continuously work on picking up any tickets that aren't already in progress
or blocked by other tickets. Post in Slack each time a new PR is ready".
This is where the loop/automation starts.

Now the agent is working autonomously. It submits PRs one after another as a
piece of the migration is done and verified with tests. I told the agent to make
sure all PRs would get automatic code review approval[^1], so they're ready to
merge as soon as I give the OK.

Initially I would still review them all and merge them as they came in. Later
this changed to me finding moments throughout my day to bulk-merge them.

After a couple dozen PRs I gave the agent some criteria where I didn't need to
be involved at all: file moves without logic changes, only changes to access
control, and no changes in the module graph can all merge without my
supervision. CI, tests, and linters would eliminate any production risks.

I spot-checked PRs post-merge initially, then switched to skimming PR titles
first to decide if I wanted to code review. `Move DeepLinkManager to
DeepLinks module` is obvious enough to understand what's going on without
reading the PR.

I also improved the Slack integration: every PR the bot created received a post
in a dedicated Slack channel explaining what it did and if and why it
automerged. 50% of those Slack messages just got a simple "LGTM" from me and the
bot merged the PR.

When the migration was in full swing, I would often wake up to 40-50 PRs with a
nice progress update: "I merged 34 PRs overnight under your automerge criteria
and have 8 that need your review. 18 other tickets got unblocked and 9 are
ready to be picked up. After that we need to make some architectural decisions."

The Slack integration let me unblock the agent while I was in meetings,
commuting, or just out and about. The progress the bot could make by me
unblocking it regularly was incredible.

It also enabled me to do a subset of `hard` tickets locally so I could plan them
in a bit more detail, be a little more involved in the design decisions, and
generally go through them a bit faster with a more powerful machine.

The full migration took about 4 weeks, and took maybe 20% of my time in
prompting, reviewing, and planning/designing. The rest of the time I spent on
other projects.

## Parallel migrations

While the bots were working I also started an Interface Builder migration
following roughly the same process.

I first captured all the XIB files and storyboard scenes in individual tickets
and had the bot add snapshot tests where they were missing. These snapshot tests
could be automerged since there was no production risk.

Now I had strong verification in place for this migration. I did 1-2 initial
ones to get comfortable, then had it work autonomously. The bot could automerge
if the existing snapshot test passed, and would flag if the snapshot had to be
updated due to minor rendering differences.

The bot removed all 85 XIB files and 77 storyboard scenes in just three weeks
time. Four years ago I wrote how to [perform migrations at scale], but AI
completely changes the approach, feasibility, and timeline.


[^1]: We have a code review system set up similar to what I described in
[Review your own AI-generated code], which enabled me to move quickly without
being bottlenecked by human code review.


[Devin Bots]: https://devin.ai/bots
[perform migrations at scale]: {filename}2022-11-15-large-codebase-migrations.md
[Review your own AI-generated code]: {filename}2026-03-20-review-your-own-ai-generated-code.md

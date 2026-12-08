Title: The shape of the code
Date: 2026-12-07
Category: Architecture & Infrastructure
Description: Defining the "shape" of code and why that's useful during code review

Code review is changing, and for many teams it already has. I wrote about it
back in [March], and that prediction came true for the mobile teams at Speak, who
now mostly rely on self-review and AI review to merge code. Although it's great
to no longer depend on others to merge code, it also made _me_ the bottleneck in
reviewing my own code. A new problem that needs solving.

Across the industry, people responded in different ways to the increase in
code review burden (regardless of code review policy), ranging from not
reviewing code at all anymore to making code review a primary responsibility.
The approach that resonated most with me was one that I recently saw described
as reviewing the "shape of the code." I hadn't heard of the term before, but
it was something I had already found myself gravitating to while reviewing
others' code and my own AI-generated code, and while improving my
understanding of a certain piece of code.

## Shape vs syntax

There doesn't seem to be a formal definition of _code shape_, but I interpret it
as anything that defines how that code interacts with the larger system:
architecture, upstream and downstream dependencies, interfaces and APIs,
modularity, testability, and so on. Getting these right has the largest impact
on the long-term maintainability of that code.

Below these higher-level abstractions lies the "syntax layer", the layer that
actually implements the ideas above. With AI, this implementation is easy to
write and verify. If somehow it isn't easy, there's a good chance the problem
doesn't lie in the implementation itself, but in the code shape layer above it.

The syntax layer tends to be more "objective": not much variation or creativity goes
into writing or generating the implementation. The opposite is true for the code
shape layer. All the elements that make up code shape come with tradeoffs: what
classes have which responsibilities, how much API surface is exposed to clients,
the quality and usefulness of abstractions, choosing which dependencies to use.

Using proper judgment here is more important than ever because going down the
wrong path means potentially a lot of code will be written with a compromised
code shape. Humans wrote plenty of code like that too, and it's how you end up
with functions like

```swift
// a real-life example

func create(
    viewID: String, title: String, mode: Mode, hintTemplate: String?,
    hintMaxCount: Int?, disabled: Bool, noticeToUseWifi: [NoticeToUseWifi]
)
```

A human might be inclined to refactor it or at least not make it worse, but AI
will happily pattern-match it and add a dozen more ambiguous types, unrelated
parameters, or semi-relevant state. To be fair, AI can also reason about the
function and refactor it much faster than humans can, but it's nicer to avoid
spending mental energy and tokens on doing so.

Since the code shape is what requires judgment and taste, **it is the most
important part of code that should be reviewed by a human**. Many of the other
parts of code review can be done through AI or automated tools, but the code
shape is (for now) something that humans are uniquely equipped to do.

### Different shapes at different levels

The shape of code is one of the first things I look at when I start trying to
understand a new (part of a) codebase. Depending on how deeply I want to
understand the code, I look for different things at different levels:

At the **repo** level, I'm usually most interested in code organization and
module structure. Where do files go, how consistent are modules in naming, size,
and responsibilities, what modules do I expect to exist and can I find them
easily? I also look for tools that validate the code shape at this level:
linters, build system, package managers, etc.

At the **module** level, the module's size and interface, its APIs, helper
classes, and testability start to matter. The public interface is especially
critical because it determines how other code calls this module and potentially
impacts how that other code is shaped as well. A module that defines its [state]
poorly will have negative effects on _all_ its downstream modules too.

At the **class** (or "type") level, the code shape directly defines the
implementation. Class size and state dictate testability and refactorability,
method signatures expose leaky abstractions (see the example above), and lint
suppressions hint at where this code deviates from the rest of the codebase.
This is the most fragile level because it's most likely to change and degrade
over time.

As I review code, I jump between these different levels to understand the bigger
picture and evaluate the overall code shape of a change. More concretely, if a
new change adds a tooltip/hint to a feature, I'd look at:

* **Repo level**: Is there a reusable `Hints` module to provide this UI, and
  would it make sense for the repo to have it?
* **Module level**: Does it make sense for this module to depend on `Hints`?
  Does adding that dependency force other modules to depend on this module too?
* **Class level**: Is building the hint easy, or does the class now need access
  to a whole bunch of other unrelated types?

### Recognizing good and bad shapes

Approaching code review this way lets me be less sensitive about large PRs, as
long as the shape is good. For a new large module I first look at the package
manifest, what classes are being introduced, how that package is integrated in
the codebase, and what packages depend on this one (if any).

Then I look at anything that's declared public and whether that fits my
expectations and intuition. If not I propose simpler solutions, better naming,
or sometimes going back to the drawing board. This part of the review usually
takes the longest as that's where I often build my understanding of the new
thing. (Ideally this happens well before a code review comes through, but that
happens increasingly less...)

Anything with a complicated name gets a little more scrutiny at the class level.
Linter disables do too as they are explicit declarations of where this code
deviates from the standards defined by the rest of the codebase. These
deviations are almost never worth it, especially in an agentic world.

The rest either isn't worth my time to review or gets reviewed by AI, which does
a better and faster job of reviewing hard requirements (performance and
correctness) than I can. This means that I can often breeze through
regular-size PRs because the code shape doesn't change much, so I'm almost
automatically comfortable with the change.

### Code review pyramid

Code reviewing this way does require automation and engineering
foundations in place to ensure code validity: CI, linters, agentic review +
guidance, and solid architecture do much of the heavy lifting to ensure
correctness.

This brings a pyramid-shaped approach to code reviews, similar to the testing
pyramid, aimed at maintaining high code quality with less human review time.

<img src="/images/code-review-pyramid.svg" alt="A pyramid showing foundations at the bottom, followed by CI and automation, AI review, and code shape at the top" style="display: block; width: 560px; max-width: 80%; margin: 1.5em auto;">

Engineering foundations and CI automation and other tools establish and uphold
the ideal code patterns. AI review validates the implementation, while humans
focus on code shape. Time will tell how long this holds up, but at least for now
the code review burden is significantly lighter without giving in too much on
hard-to-undo quality issues.

[March]: {filename}2026-03-20-review-your-own-ai-generated-code.md
[state]: {filename}2025-06-02-art-of-the-state.md

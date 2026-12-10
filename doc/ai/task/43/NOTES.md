# Notes and TODOs

## (done) Leftover helper methods

AI somehow calls them "legacy" although they were never published and mostly new helper methods added when implementing
dependency injection.

They (or at least some of them) can be found by searching `src` for `def create_`.

Many of them are in `src/aicage/registry/operation_services.py` which brings me to next question ...

## (done) What is the purpose of `operation_services.py`?

what is the purpose of this file? And is that the central logic for dependency injection? If not, where is that? And how
does `operation_services.py` fit into the DI concept? and if we keep `operation_services.py`, should there be a class in
that module to hold things together?

## (wont do) repeated changes for dependency injection might have resulted in overdoing it

Quote form codex: `And, on the same “avoid DI by default” principle, we should reconsider whether host_version_runner
deserves injection too.`

## (done) dependency injection which gains nothing

```markdown
Yes. The remaining constructor arguments mostly receive fixed concrete operation classes in production, so there is more
potential plumbing to review.

The strongest candidates are:

- [`BaseBuildOperation`](/home/stefan/development/github/aicage/aicage/src/aicage/registry/base_build/ensure.py:23)
  receives a `CustomBaseBuildOperation`. Production always supplies the same concrete class. It could instead receive
  the execution reporter and construct that operation itself. That removes a provider, though it trades one constructor
  argument for another.
- [`ImagePullOperation`](/home/stefan/development/github/aicage/aicage/src/aicage/registry/_image_pull.py:11) and
  [`_UtilityImageOperation`](/home/stefan/development/github/aicage/aicage/src/aicage/registry/ensure_util_image.py:28)
  always receive the same pull and signature-verification classes. They could construct those from the execution
  reporter, removing the corresponding factory plumbing in `operation_services.py`. Currently the factories share one
  `PullOperation` between the two collaborators; that object holds the reporter, so a refactor must continue to use the
  same execution reporter.

[`AgentBuildOperation`](/home/stefan/development/github/aicage/aicage/src/aicage/registry/agent_build/ensure.py:42) has
the largest constructor—five arguments—and its concrete collaborators are also fixed in production. It is the biggest
possible reduction, but simplifying it needs care: the nested pull, version-check fallback and build operations must
all retain the execution’s reporter. Moving construction into the class could shrink container wiring while making the
class responsible for assembling a substantial graph.

The reporter itself is different: it actually varies between Textual and noninteractive executions and has an
execution-specific lifetime. Removing that injection would undermine the original reason for Task 43.

One correction to the proposed locations:
[`_containers.py`](/home/stefan/development/github/aicage/aicage/src/aicage/runtime/menu/_containers.py:24) remains the
central provider wiring. `_none_interaction.py` uses the execution container at the noninteractive boundary;
`operation_services.py` assembles some registry subgraphs.

I’d examine the image-pull and utility-image factories first. I would judge each change by whether it reduces the
*whole* construction graph—not just moves the same plumbing from the container into constructors. No files were changed.
```

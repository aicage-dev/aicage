# Task 43: DI architecture and migration plan

## Purpose

This document records the working architecture and implementation sequence for introducing dependency injection.
It is intentionally narrower than a wholesale conversion of all modules into services.

## Target service graph

```text
CLI startup
  |
  +-- ApplicationContainer (process lifetime)
        |
        +-- application-wide adapter factories and configuration
        |
        +-- ExecutionContainer (one operation lifetime)
              |
              +-- OperationReporter
              +-- registry/image/build operation services
              +-- Docker-facing operation services
```

The CLI, a Textual execution screen, and a noninteractive execution are composition boundaries. A Textual reporter is
created for one execution screen and attached before work starts. The noninteractive boundary creates the corresponding
console reporter. Neither reporter escapes its execution container.

## Component rules

| Kind                  | Examples                                                      | Treatment                     |
|-----------------------|---------------------------------------------------------------|-------------------------------|
| Operation input       | `RunConfig`, image ref, path, CLI choice                      | Method argument               |
| Pure logic            | parsing, selection, value transforms                          | Function or dataclass         |
| Runtime service       | image setup, registry operations, credential-image setup      | Execution-scoped DI component |
| External adapter      | Docker SDK, registry/network client, process/filesystem store | Injected component or factory |
| Process configuration | logging setup, immutable settings, provider factories         | Application container         |

Do not inject values merely because they are available from the container. `RunConfig` must remain configuration data,
not a holder for UI or execution state.

## Container and wiring conventions

- `ApplicationContainer` owns process-lifetime provider definitions. It must not own an `OperationReporter` instance.
- `ExecutionContainer` is created for exactly one operation and receives its reporter as an explicit dependency.
- Use `Factory` providers unless identity or resource ownership requires a different lifetime.
- Use `@inject` / `Provide[...]` for services where that declaration is clearer than passing dependencies manually.
  `@inject` must be closest to the function when another decorator is present.
- Provider names and wiring targets are part of the architecture. Enable unresolved-provider warnings.
- Avoid a service-locator pattern: application code must not retrieve arbitrary services from a global container.
- Unit tests may construct a service directly or override a provider in a test container. Integration tests exercise the
  actual container at the relevant composition boundary.

The committed PoC uses `wire()` / `unwire()` around each callback to validate the library. It is not the permanent
execution-scope implementation. The foundation block must replace it with a container lifetime that does not depend on
patching production modules per operation.

## Migration blocks

### Block 0: permanent DI foundation

Create the permanent application and execution containers, test construction helpers, and execution-boundary setup.
Replace or remove the temporary `OperationRunner` PoC.

Acceptance criteria:

- A Textual execution and a noninteractive execution each construct their own execution container.
- Separate execution containers cannot leak reporters into one another.
- Tests can replace an adapter with a provider override.
- No production module needs a global container lookup or `ContextVar`.

### Block 1: pull, signature verification, and utility images

Migrate the leaf image-operation path first:

- Docker pull reporting;
- signature verification;
- utility-image preparation.

Remove `reporter` parameters from these operation services and inject the execution reporter instead. Preserve file
logs and the existing direct terminal pull-progress behavior.

Acceptance criteria:

- Unit tests create services with controlled reporters.
- Textual and noninteractive reporting both receive pull start, progress, finish, and failure events.
- No behavior changes to terminal pull rendering.

### Block 2: agent-version fallback and credential-image setup

Migrate agent-version checking and credential utility-image preparation onto the services from block 1.

Acceptance criteria:

- A successful host version check does not prepare or pull the version-check image.
- A failed host version check can prepare/pull the image and report the operation correctly.
- Credential-image preparation uses the execution service graph without an `execute_operation(lambda reporter: ...)`
  transition callback.

### Block 3: main image setup and builds

Migrate the image orchestration path:

- image setup and pull decisions;
- base, agent, and extension builds;
- registry/build orchestration.

Introduce an execution-scoped image-setup service. The Textual and noninteractive boundaries invoke it directly.
Remove `RuntimeInteraction.reporter` once production callers no longer need it.

Acceptance criteria:

- No reporter plumbing remains in the registry/Docker image-operation path.
- Textual worker-thread dispatch and screen attachment continue to work.
- Errors and file logs remain available in every execution mode.

### Block 4: Docker SDK and system adapters

After reporting migration stabilizes, introduce injected Docker SDK/client factories where global helpers create testing
or dependency-propagation problems. Migrate by capability, starting with image queries/pulls and then container
execution.

Do not convert every Docker helper automatically.

#### Block 4b

The current agent-build base-refresh path passes its execution-scoped `PullOperation` through image setup and agent
build orchestration because the late base-image refresh decision can require a pull. When that path gains an
execution-scoped agent-build operation, make `PullOperation` an internal collaborator of that operation rather than
continuing to thread it through orchestration functions.

### Block 5: other repeated runtime plumbing

Apply the established pattern only where it removes genuine coupling: configuration persistence, registry/network
transports, subprocess/host interaction, and credential-agent orchestration are candidates. Pure functions remain
unchanged.

Follow up in small, independently reviewable slices:

- Migrate credential-agent orchestration first. Provide one execution-scoped operation with an injected Docker client
  factory, while retaining protocol parsing and value transformations as functions. Encapsulate that client in
  internal SSH/GnuPG sidecar collaborators; do not continue forwarding it through helper-function parameters.
- Migrate the agent-version host runner and version-check persistence as collaborators of `AgentVersionChecker`. This
  must preserve the lazy version-check image fallback.
- Consider a registry transport adapter only when it removes a demonstrated testing or coupling problem. Its multiple
  consumers make it a separate slice from credential-agent orchestration.

Do not convert `SettingsStore` or every subprocess call by default; migrate them only when they demonstrate repeated
runtime plumbing.

## Delivery and verification

Keep blocks 0 through 3 as separate reviewable changes. Block 3 may be split into leaf build services and final image
orchestration if review scope requires it. Blocks 4 and 5 are follow-up work, not part of the reporter migration.

For every block:

1. Add or update mirrored unit tests for each migrated service.
2. Cover the affected Textual and noninteractive boundary behavior.
3. Run `scripts/lint.sh` and the full unit trest suite.
4. Refresh the `rgctl` index and inspect the changed call paths before starting the next block.

# Task 43: Introduce dependency injection and remove execution-reporting plumbing

## Background

Aicage currently uses manual method-parameter injection for runtime services. The most visible example is
`reporter: OperationReporter`: it is passed through a very long sequence of registry, image-setup, Docker-build, and
Docker-pull functions before an operation finally emits a progress, log, start, finish, or failure event.

The reporter itself is useful and should remain. It is the boundary between long-running operations and their runtime
presentation:

- Textual uses `ExecutionReporter` to dispatch worker-thread events to its execution screen.
- `--menu none` currently uses `ConsoleOperationReporter` for static operation-start messages.
- Pull progress also has a separate direct terminal renderer. Keep that behavior for now; deciding whether terminal
  progress remains useful is outside this task.

The problem is the plumbing, not the existence of reporting.

## Important analysis result

Some reporter propagation is necessarily deep. Agent-version resolution first tries the host. Only if that fails does
it use the version-check image, which may need to be pulled. This avoids pulling an extra image for the usual case.

Do not make that image preparation eager merely to make planning appear pure. The late decision is intentional and
means that a reporter must be available deep in the fallback path. Dependency injection should make that dependency
available without repeatedly forwarding it as a method argument.

## Desired design

Dependency injection should be used as a general project architecture pattern. Python does not require a framework or
container to do this: explicit composition roots and constructor-injected services are sufficient unless later needs
justify a library.

Runtime-scoped dependencies should be constructed at an application boundary and injected into the services that use
them. For example, the Textual execution path creates an execution-scoped reporter that is attached to one execution
screen; noninteractive execution creates the corresponding console implementation. They must not be application-wide
singletons.

The eventual direction is conceptually:

```text
CLI / runtime interaction (composition root)
    |
    +-- execution-scoped service graph
           |
           +-- registry and Docker operation services
                    |
                    +-- reporter and other required runtime dependencies
```

Methods should receive their domain input, rather than repeatedly receiving infrastructure parameters such as a
reporter. A service that needs reporting receives its reporter through construction.

Do not use a global variable or `ContextVar` as a shortcut for this. That would hide a runtime dependency and make
worker-thread lifecycle and tests less clear. Do not add UI/runtime state to `RunConfig`, which is configuration data.

## Implementation order

1. Establish the general DI conventions before refactoring reporter plumbing.
   - Identify composition roots and execution scopes.
   - Define conventions for constructor injection, object ownership, and test construction.
   - Select an initial small set of runtime services; do not mechanically turn every module into a class.
   - Decide whether explicit factories are sufficient or whether a DI library solves a demonstrated problem.

2. Refactor operation reporting using those conventions.
   - Start with the registry/Docker image-operation path, where `OperationReporter` forwarding is deepest.
   - Construct the relevant operation services at the Textual and noninteractive execution boundaries.
   - Preserve the current lazy host-version-check then version-check-image fallback.
   - Preserve Textual worker-thread dispatch and its screen-attachment lifecycle.
   - Keep error reporting and file logs working in every execution mode.

3. Apply the established DI approach to other repeated runtime-service plumbing where it provides a clear benefit.

## Non-goals

- Do not remove `OperationReporter` just because console output is limited.
- Do not change the terminal pull-progress policy as part of this refactoring.
- Do not eagerly pull the agent-version image.
- Do not introduce hidden global runtime state.
- Do not perform a wholesale object-oriented rewrite of otherwise simple, stateless code.

## Tests

Keep unit tests able to construct services with controlled reporter implementations. Cover both execution modes:

- Textual reporting still reaches the attached execution screen from worker threads.
- Noninteractive execution receives its appropriate reporter implementation.
- Host version checks do not prepare the version-check image when they succeed.
- Failed host version checks can still prepare/pull the version-check image and report that operation correctly.

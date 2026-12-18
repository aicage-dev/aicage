# Implementation plan

## 1. CLI parsing

- Add `--project <path>` to Aicage's own CLI parser and parsed argument model.
- Keep it scoped to run invocations and consistent with existing non-interactive run options.
- Ensure the option is consumed by Aicage rather than forwarded as a Docker run argument.
- Follow current path semantics and existing validation conventions; avoid inventing relative-path behavior.

## 2. Project configuration selection

- Resolve the selected project path for configuration loading, inheritance, and run configuration construction.
- When the option is absent, preserve current behavior: the launch CWD is the project path.
- Keep the launch CWD available separately throughout run setup; do not replace it with the selected project path.

## 3. Mount and workspace resolution

- Keep the selected project path's existing project mount request.
- Add the original launch CWD as a mount request so it is available even when outside the project tree.
- Pass both requests through the existing mount mapper, which deduplicates equal paths and redundant nested paths.
- Set `AICAGE_WORKSPACE` to `container_project_path(launch_cwd)`. This path is mounted by the CWD request or covered by
  an existing containing mount, and the current entrypoint will create/setup it and `cd` there.
- Do not modify `aicage-image-base/scripts/entrypoint.sh` unless implementation uncovers a concrete incompatibility.

## 4. Tests

- CLI parsing: `--project` is captured as an Aicage option and does not leak into Docker arguments.
- Configuration: selected project path controls project config while omission retains CWD-based selection.
- Mount resolution: both project and CWD are requested; equal, CWD-inside-project, and project-inside-CWD cases resolve
  correctly through the existing mapper.
- Runtime environment: `AICAGE_WORKSPACE` follows launch CWD, including when it differs from the selected project.
- Preserve existing behavior for runs without `--project`.

Follow [Python test structure guidelines](../../../python-test-structure-guidelines.md) and the repository's `AGENTS.md`.

## 5. Documentation

- Update `aicage.wiki/CLI-Options.md` with `--project <path>` and explain its distinction from the launch CWD.
- Add a concise IDE/ACP usage example if consistent with the existing CLI documentation.

## 6. Validation

- Run focused tests for changed parser, configuration, and mount-resolution behavior during implementation.
- Run the full Aicage unit test suite and relevant lint checks before completion.

# Task 44: Select the project path independently from the launch CWD

Some IDE plugins that launch agents through ACP start Aicage with a process CWD that is not the opened project. For
example, JetBrains Air may launch from an internal ACP process directory. Aicage currently uses its CWD as the project
path, so it can load the wrong configuration and omit the actual project mount.

See [aicage issue 233](https://github.com/aicage/aicage/issues/233).

## Desired behavior

Add an Aicage `--project <path>` option for non-interactive runs. It selects the host project path used to load project
configuration and to create the project mount. The process CWD remains independently available in the container:

- Mount the launch CWD as well as the selected project path.
- Set `AICAGE_WORKSPACE` to the container path corresponding to the launch CWD, so the existing image entrypoint
  starts the agent there.
- Preserve the existing mount resolver behavior for equal, nested, and overlapping paths.

The paths are typically absolute in IDE launch configurations. Follow existing Aicage path handling; do not add a
separate relative-path policy without need.

## Design decisions

- Use `--project` to name the path that selects project configuration and project mount.
- Keep the launch CWD as the container's initial CWD, even when it differs from the project path.
- The project path and launch CWD must both be mounted. Existing mount mapping deduplicates equal and redundant nested
  mount requests while mapping host paths to corresponding container paths.
- `AICAGE_WORKSPACE` already controls the entrypoint's workspace setup and `cd`. Aicage sets it to a path it mounts.
  For this feature, set it to the mapped launch CWD. No entrypoint change is expected to be necessary.
- Aicage CLI options are parsed separately from Docker run pass-through arguments. Reserve `--project` as an Aicage
  option; it does not conflict with a documented `docker run` or `podman run` option.

## Scope

- Parse and carry `--project <path>` for run invocations.
- Use the selected project path when locating and loading project configuration.
- Add the launch CWD as a mount request alongside the project mount, relying on existing mount mapping and deduplication.
- Set `AICAGE_WORKSPACE` from the mapped launch CWD rather than the selected project path.
- Update CLI documentation and add focused coverage for project selection, mount requests, workspace selection, and
  path overlap cases.

## Non-goals

- Do not parse ACP traffic or infer a project path from protocol messages.
- Do not change the image entrypoint unless implementation reveals a specific requirement.
- Do not redesign mount mapping or add special handling for equal paths beyond existing deduplication.

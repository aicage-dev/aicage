# Task 46: Separate configuration from agent runs

## Situation

With a TTY, `aicage <agent>` currently opens the configuration menu, saves the project config when the user accepts it,
and then runs the agent. This combines two operations: changing saved settings and starting an agent session. Keeping
those operations separate but synchronized has added complexity.

This also matters for [task 45](../45/README.md): a user may want to run an agent from a subdirectory using a config
found in a parent directory, without creating a new config for the subdirectory just by starting the session.

## Proposed approach

Introduce a dedicated command, for example `aicage-config`, for interactive configuration and other operations that
alter saved configs. Separate these operations from `aicage` agent runs.

- `aicage <agent>` loads the applicable config and runs the agent without opening the configuration menu or modifying
  saved configs. Command-line overrides for a run remain distinct from saved settings.
- `aicage-config <agent>` opens the configuration menu without running the agent. It edits or creates the config for the
  selected project path: CWD by default, or the path supplied by `--project`.
- To edit a config associated with a parent directory, select that directory as the project path.

Under task 45, project configs do not inherit from other project configs. The nearest config with settings for the
current agent is combined with the optional global config and defaults.

## Open questions

1. What should the editor initially display when the selected project path has no config for the current agent?
2. How should existing `aicage --config` operations and their command-line syntax map to the dedicated command?
3. How should this workflow change be communicated to existing users, including in the wiki?
4. Which existing menu and configuration code and prepared commits remain useful after this separation and task 45?

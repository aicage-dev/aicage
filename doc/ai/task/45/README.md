# Task 45: Replace tree configs with project config lookup

## Situation

Aicage currently supports multiple levels of config inheritance:
`global` > `tree` > `tree` > `project`. The development fork has several commits that make tree configs more visible in
the menu, but the inheritance model remains complex.

Complete [task 46](../46/README.md) first. It separates configuration from agent runs: `aicage-config` edits the config
for the selected project path, while `aicage` runs the agent without saving configuration.

## Approach

Remove tree configs. When running an agent, search for a meaningful project config for that agent, starting at the
selected project path (CWD by default, or the path supplied by `--project`) and continuing through its parents. Stop at
the first meaningful config for the current agent. Files with settings only for other agents and empty or legacy-only
agent entries do not stop the search.

Combine the one project config found, if any, with the optional global config using the existing inheritance rules.
Use defaults for settings not found in either config. Project configs do not inherit from other project configs.

`aicage-config` continues to edit or create a config for the selected project path. When that path has no config for
the current agent, the editor displays the optional global config and defaults; it does not use a parent project config.

## Existing tree configs

Do not automatically migrate existing tree configs or retain the old tree inheritance logic for migration. If
`~/.aicage/config/trees/` contains `*.yml` files, warn that tree configs are no longer used, remain at that location,
and should be reviewed using the migration guidance. Emit the warning even for noninteractive runs. Moving or removing
the old files stops the warning. Decide when to remove this warning later.

Update the documentation in `aicage` and `../aicage.wiki` for the new behavior and provide manual migration guidance.

## Open question

Which commits (or parts of their changes) remain useful after task 46 and this change?

1. `refactor: normalize empty agent configs when loading`
2. `refactor: track only active config existence in drafts`
3. `feat: show effective image references in config info` (being merged separately)
4. `feat: show inherited tree configs in config info`
5. `feat: show ancestor tree configs in the scope selector`
6. `feat: add project to configuration scope selector`
7. `feat: show saved configuration scopes in the overview`

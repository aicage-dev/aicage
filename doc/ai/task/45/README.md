# Task 45: Remove tree configs, let aicage search for a config in each dir up from CWD

## Situation

Aicage currently has `tree` configs, those are then inherited to subfolders with multi-inheritance like:  
`global` > `tree` > `tree` > `project`

To me this is overly complex. The current `main` branch of my development fork has several commits (which are not in the
real Aicage repo `upstream/main`) all to better handle the inheritance by showing tree configs to users in the menu.

## Sugested new approach

But I think the better approach is to simplify this by removing `tree` configs altogether and making normal `project`
configs count for all subfolders of the associated folder down until another `project` config is found.

Or from the project folder upwards (which Aicage internally does):

- optional project config: In project folder search for a `project` config. If none is found
repeat for parent folders until no more parent folders are found. Stop at first found project config.
- optional global config: load it
- combine both the optional project and global config according to existing inheritance rules. Use defaults for items
  not found in either config (also existing behavior in the code).

Or in simple words: Remove tree configs, let project configs behave like tree configs except for the multi inheritance
tree-to-tree.

## Open Questions

1. Which commits (or parts of their changes) of this range are still needed/valid for the new approach?:
   1. refactor: normalize empty agent configs when loading
   2. refactor: track only active config existence in drafts
   3. feat: show effective image references in config info
   4. feat: show inherited tree configs in config info
   5. feat: show ancestor tree configs in the scope selector
   6. feat: add project to configuration scope selector
   7. feat: show saved configuration scopes in the overview
2. How to handle existing tree configs on users box? We could ignore them, or copy them to project configs when no
   project config for the associated folder exists (ignoring that after change tree-tree inheritance is gone) or warn
   user in interactive sessions about them. This is also about long-term maintenance - how long should we drag such
   migration code along?
3. Wiki: the wiki in `../aicage.wiki` must be updated to reflect the new approach.

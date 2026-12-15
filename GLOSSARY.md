# Glossary

Language used across the GitLab Assistant Skills.

## Merge requests

**Merge dependency**:
A relationship that stops one merge request merging until another has merged. GitLab's interface calls it a "merge request dependency".
_Avoid_: "merge request link", "merge blocker" as a noun for the relationship.

**Blocking MR**:
The merge request that must merge first.
_Avoid_: "parent MR", "prerequisite MR".

**Blocked MR**:
The merge request that has to wait. It carries the merge dependency and, on GitLab's API, is the one the tier requirement applies to.
_Avoid_: "child MR", "dependent MR" when the direction could be unclear.

**Block**:
GitLab's API name for one merge dependency. Each block has a `block_id`, which is not an MR number.
_Avoid_: using "block" alone in prose; say "merge dependency" and mention "block" only when describing the API.

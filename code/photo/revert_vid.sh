#!/bin/bash
# usage: revert_vid.sh COMMIT  — restore video/ files changed in COMMIT to their parent versions (keep new t/ thumbs that did not exist)
set -e
cd /tmp/claude-0/-home-claude-ortho-guide/c73ad900-a3b3-52ec-bf9b-47e41b97e7af/scratchpad/site
c=$1
for p in $(git show --name-only --format= $c | grep "^video/"); do
  if git cat-file -e $c^:$p 2>/dev/null; then git update-index --add --cacheinfo 100644,$(git rev-parse $c^:$p),$p; git update-index --skip-worktree $p; fi
done
git status --short | head

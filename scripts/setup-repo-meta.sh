#!/usr/bin/env bash
# Set the repository "About" box (description + topics + homepage) with one command,
# and optionally your GitHub profile bio. Nothing here is destructive except --bio,
# which replaces your whole profile bio and asks first.
#
# Requirements: the GitHub CLI (https://cli.github.com) signed in with `gh auth login`.
#
# Usage:
#   ./scripts/setup-repo-meta.sh              # show the plan, then ask before applying
#   ./scripts/setup-repo-meta.sh --yes        # apply without the prompt
#   ./scripts/setup-repo-meta.sh --dry-run    # print the commands only, change nothing
#   ./scripts/setup-repo-meta.sh --bio        # also offer to set your profile bio
set -euo pipefail

# ---- edit these to taste -----------------------------------------------------
REPO="suryakulshreshtha/Forkable-LLM-Using-Python"

DESCRIPTION="Learn to build private, local LLM applications with Python and Ollama — six hands-on modules plus a requirements-assistant capstone. No API keys, non-Chinese models."

# Homepage shown in the About box. Leave empty to skip.
HOMEPAGE=""

# Topics are GitHub's hashtags: lowercase, digits and hyphens, up to 20.
TOPICS="ollama,python,llm,local-llm,rag,langchain,ai-agents,qa-testing,sdet,mistral,gemma,embeddings,pydantic,developer-education"

# Used only with --bio. Replaces your entire GitHub profile bio.
PROFILE_BIO="QA/SDET & Product Owner. I build forkable, local-first AI tooling in Python."
# -----------------------------------------------------------------------------

YES=0; DRY=0; DO_BIO=0
for arg in "$@"; do
  case "$arg" in
    --yes|-y)   YES=1 ;;
    --dry-run)  DRY=1 ;;
    --bio)      DO_BIO=1 ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done

if [ "$DRY" -eq 0 ]; then
  command -v gh >/dev/null 2>&1 || { echo "❌ GitHub CLI 'gh' not found. Install it from https://cli.github.com"; exit 1; }
  gh auth status >/dev/null 2>&1 || { echo "❌ Not signed in. Run: gh auth login"; exit 1; }
fi

echo "Repository : $REPO"
echo "Description: $DESCRIPTION"
echo "Homepage   : ${HOMEPAGE:-(unchanged)}"
echo "Topics     : $TOPICS"
[ "$DO_BIO" -eq 1 ] && echo "Profile bio: $PROFILE_BIO   (replaces your current bio)"
echo

run() { echo "+ $*"; [ "$DRY" -eq 1 ] || "$@"; }

if [ "$DRY" -eq 0 ] && [ "$YES" -eq 0 ]; then
  read -r -p "Apply these changes to $REPO? [y/N] " reply
  case "$reply" in y|Y|yes|YES) ;; *) echo "Cancelled."; exit 0 ;; esac
fi

# Build the gh command, including --homepage only when one is set.
set -- gh repo edit "$REPO" --description "$DESCRIPTION" --add-topic "$TOPICS"
[ -n "$HOMEPAGE" ] && set -- "$@" --homepage "$HOMEPAGE"
run "$@"

if [ "$DO_BIO" -eq 1 ]; then
  echo
  if [ "$DRY" -eq 0 ] && [ "$YES" -eq 0 ]; then
    read -r -p "Replace your GitHub profile bio for the whole account? [y/N] " reply
    case "$reply" in y|Y|yes|YES) ;; *) echo "Skipped profile bio."; DO_BIO=0 ;; esac
  fi
  [ "$DO_BIO" -eq 1 ] && run gh api --method PATCH /user -f bio="$PROFILE_BIO"
fi

echo
echo "✅ Done. View it: https://github.com/$REPO"
echo "ℹ️  The social preview image is not set by the API. Upload docs/assets/social-card.png"
echo "    at: Settings → General → Social preview → Edit."

#!/usr/bin/env python3
"""Approve a pull request of a branch in this repository. Python 3 standard library only.

Run by the `approve` workflow, which only people with write access can start. It approves one exact
commit, and only when that commit passed every required check. A pull request from a fork is never
approved here: a maintainer reads it and approves it by hand.
"""
import os
import re
import sys

from check_contribution import Api, Refused, is_fork, safe

# The checks a commit must have passed. These are job names in the workflows of this repository.
REQUIRED_CHECKS = ("security-check", "check")
CHECK_APP = "github-actions"


def inputs(env):
    """(pull request number, commit id) from the workflow inputs."""
    number, head = env.get("PR_NUMBER", ""), env.get("HEAD_SHA", "")
    if env.get("GITHUB_REF") != "refs/heads/main":
        raise Refused("run this workflow from the main branch")
    if not re.fullmatch(r"[1-9][0-9]{0,8}", number):
        raise Refused("pr must be a pull request number")
    if not re.fullmatch(r"[0-9a-f]{40}", head):
        raise Refused("head must be a full 40 character commit id")
    return int(number), head


def refusal(pull, runs, head):
    """Why this pull request must not be approved, or None."""
    if pull["state"] != "open":
        return "the pull request is not open"
    if pull["base"]["ref"] != "main":
        return "the pull request does not target main"
    if is_fork(pull):
        return "the branch is in a fork; read it and approve it by hand"
    if pull["head"]["sha"] != head:
        return "the branch is not at the commit you named"
    for name in REQUIRED_CHECKS:
        found = [run for run in runs if run["name"] == name]
        if not found:
            return "the check %s did not run on this commit" % name
        newest = max(found, key=lambda run: (run.get("started_at") or "", run["id"]))
        if newest["status"] != "completed" or newest["conclusion"] != "success":
            return "the check %s has not passed" % name
        if (newest.get("app") or {}).get("slug") != CHECK_APP:
            return "the check %s was not made by GitHub Actions" % name
    return None


def approve(api, repo, number, head):
    pull = api.get("/repos/%s/pulls/%d" % (repo, number))
    runs = api.pages("/repos/%s/commits/%s/check-runs" % (repo, head), key="check_runs")
    reason = refusal(pull, runs, head)
    if reason:
        raise Refused(reason)
    api.post("/repos/%s/pulls/%d/reviews" % (repo, number), {
        "commit_id": head, "event": "APPROVE",
        "body": "Approved through the approve workflow after the required checks passed."})


def main(env=os.environ):
    try:
        number, head = inputs(env)
        api = Api(env["GITHUB_TOKEN"], env.get("GITHUB_API_URL") or "https://api.github.com")
        approve(api, env["GITHUB_REPOSITORY"], number, head)
    except Refused as reason:
        print("Not approved: " + safe(reason))
        return 1
    except Exception as error:  # fail closed on anything unexpected
        print("Not approved: " + safe("%s: %s" % (type(error).__name__, error)))
        return 1
    print("Approved pull request %d at %s." % (number, head))
    return 0


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.exit(main())

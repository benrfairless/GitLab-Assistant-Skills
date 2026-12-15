"""
Live integration tests for merge dependencies in the gitlab-mr skill.

Merge dependencies need a Premium or Ultimate project, enforced on the
blocked MR. These tests are opt-in so they never run, or fail, on Free tier:

    GITLAB_TEST_PREMIUM=1
    GITLAB_TEST_PROJECT=<group>/<licensed-project>   (optional)

They create and delete real MRs and branches, so point them at a throwaway
project. Credentials: GITLAB_TOKEN if set, otherwise your existing `glab auth login`.
Nothing secret lives in code.
"""

import json
import os
import time
import warnings

import pytest

from tests.live.skills.base import CLISkillTest

try:
    from conftest import GitLabAPI, GitLabAPIError, GitLabConfig
except ImportError:
    from tests.live.conftest import GitLabAPI, GitLabAPIError, GitLabConfig

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(
        os.environ.get("GITLAB_TEST_PREMIUM") != "1",
        reason="Merge dependencies need Premium/Ultimate; set GITLAB_TEST_PREMIUM=1",
    ),
]


@pytest.fixture(scope="session")
def gitlab_config() -> GitLabConfig:
    """Target gitlab.com (or GITLAB_HOST) using GITLAB_TOKEN if set, else the glab login."""
    host = os.environ.get("GITLAB_HOST", "gitlab.com")
    token = os.environ.get("GITLAB_TOKEN", "")
    return GitLabConfig(
        url=f"https://{host}", host=host, token=token, root_token=token,
        maintainer_token=token, developer_token=token, reporter_token=token,
    )


@pytest.fixture(scope="module")
def gitlab_project() -> str:
    return os.environ.get("GITLAB_TEST_PROJECT", "live-test-group/test-project")


@pytest.fixture
def make_mr(gitlab_api: GitLabAPI, gitlab_project_id: int, unique_id: str):
    """Create a branch with one commit and an MR from it; clean up afterwards."""
    created: list[tuple[str, int]] = []

    def _make(label: str) -> dict:
        branch = f"test/dep-{label}-{unique_id}"
        gitlab_api.post(
            f"/projects/{gitlab_project_id}/repository/branches",
            {"branch": branch, "ref": "main"},
        )
        gitlab_api.post(
            f"/projects/{gitlab_project_id}/repository/files/dep-{label}-{unique_id}.txt",
            {
                "branch": branch,
                "content": f"dependency test {label} {unique_id}",
                "commit_message": f"Add dependency test file {label}",
            },
        )
        mr = gitlab_api.post(
            f"/projects/{gitlab_project_id}/merge_requests",
            {
                "source_branch": branch,
                "target_branch": "main",
                "title": f"Dependency test {label} {unique_id}",
            },
        )
        created.append((branch, mr["iid"]))
        return mr

    yield _make

    for branch, iid in created:
        mr_path = f"/projects/{gitlab_project_id}/merge_requests/{iid}"
        steps = (
            ("close MR", lambda: gitlab_api.put(mr_path, {"state_event": "close"})),
            ("delete MR", lambda: gitlab_api.delete(mr_path)),
            (
                "delete branch",
                lambda: gitlab_api.delete(
                    f"/projects/{gitlab_project_id}/repository/branches/{branch.replace('/', '%2F')}"
                ),
            ),
        )
        for label, step in steps:
            try:
                step()
            except GitLabAPIError as e:
                warnings.warn(f"cleanup could not {label} for !{iid} ({branch}): {e}")


class TestMergeDependencies(CLISkillTest):
    """Commands exactly as documented in skills/gitlab-mr/SKILL.md."""

    @staticmethod
    def _path(project: str, iid: int) -> str:
        return f"projects/{project.replace('/', '%2F')}/merge_requests/{iid}/blocks"

    @pytest.mark.destructive
    def test_add_list_remove_dependency(self, make_mr, run_glab, gitlab_project: str):
        blocking = make_mr("blocking")
        blocked = make_mr("blocked")
        path = self._path(gitlab_project, blocked["iid"])

        added = run_glab(
            "api", path, "-X", "POST",
            "-F", f"blocking_merge_request_iid={blocking['iid']}",
        )
        self.assert_success(added)

        listed = run_glab("api", path)
        self.assert_success(listed)
        blocks = json.loads(listed.stdout)
        assert [b["blocking_merge_request"]["iid"] for b in blocks] == [blocking["iid"]]

        block_id = blocks[0]["id"]
        removed = run_glab("api", f"{path}/{block_id}", "-X", "DELETE")
        self.assert_success(removed)

        after = run_glab("api", path)
        self.assert_success(after)
        assert json.loads(after.stdout) == []

    @pytest.mark.destructive
    def test_duplicate_dependency_conflicts(self, make_mr, run_glab, gitlab_project: str):
        blocking = make_mr("blocking")
        blocked = make_mr("blocked")
        path = self._path(gitlab_project, blocked["iid"])
        args = ("api", path, "-X", "POST", "-F", f"blocking_merge_request_iid={blocking['iid']}")

        self.assert_success(run_glab(*args))
        second = run_glab(*args)
        assert second.returncode != 0
        assert "409" in (second.stdout + second.stderr)

    @pytest.mark.destructive
    def test_blocked_mr_not_mergeable(self, make_mr, run_glab, gitlab_project: str):
        blocking = make_mr("blocking")
        blocked = make_mr("blocked")
        path = self._path(gitlab_project, blocked["iid"])
        self.assert_success(run_glab(
            "api", path, "-X", "POST",
            "-F", f"blocking_merge_request_iid={blocking['iid']}",
        ))

        # GitLab computes merge status asynchronously; wait for it to settle
        transient = {"checking", "preparing", "unchecked"}
        status = None
        for _ in range(15):
            mr = run_glab(
                "api",
                f"projects/{gitlab_project.replace('/', '%2F')}/merge_requests/{blocked['iid']}",
            )
            self.assert_success(mr)
            status = json.loads(mr.stdout)["detailed_merge_status"]
            if status not in transient:
                break
            time.sleep(2)
        assert status == "merge_request_blocked"

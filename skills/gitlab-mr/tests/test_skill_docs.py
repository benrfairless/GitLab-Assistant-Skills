"""
Unit checks for skills/gitlab-mr/SKILL.md.

These guard the documented commands against drift from glab 1.139.0 and
confirm the merge dependency section is present and accurate.
"""

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
SKILL = ROOT / "skills" / "gitlab-mr" / "SKILL.md"


@pytest.fixture(scope="module")
def text() -> str:
    return SKILL.read_text()


@pytest.fixture(scope="module")
def frontmatter(text: str) -> str:
    match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    assert match, "SKILL.md must start with YAML frontmatter"
    return match.group(1)


@pytest.mark.unit
class TestMergeDependencies:
    def test_has_merge_dependencies_heading(self, text):
        assert re.search(r"^### Merge dependencies", text, re.MULTILINE)

    @pytest.mark.parametrize(
        "needle",
        [
            "merge_requests/<iid>/blocks",
            "-X POST",
            "blocking_merge_request_iid",
            "blocking_project_id",
            "-X DELETE",
            "blocks/<block_id>",
        ],
    )
    def test_documents_blocks_endpoints(self, text, needle):
        assert needle in text

    def test_explains_block_term_and_block_id(self, text):
        assert "block_id" in text
        assert "blocking MR" in text and "blocked MR" in text

    def test_states_tier_requirement(self, text):
        assert "Premium" in text and "Ultimate" in text

    def test_troubleshooting_covers_free_tier(self, text):
        troubleshooting = text.split("## Troubleshooting", 1)[1]
        assert "dependenc" in troubleshooting.lower()

    @pytest.mark.parametrize(
        "row",
        [
            r"List merge dependencies.*\|\s*-\s*\|",
            r"Add merge dependency.*\|\s*⚠️\s*\|",
            r"Remove merge dependency.*\|\s*⚠️⚠️\s*\|",
        ],
    )
    def test_quick_reference_risk_levels(self, text, row):
        assert re.search(row, text)


@pytest.mark.unit
class TestReviewFixes:
    def test_discussion_list_is_paginated(self, text):
        # GitLab returns 20 results per page by default
        assert re.search(r"discussions\" --paginate", text)

    @pytest.mark.parametrize(
        "heading",
        ["### Create merge request for an issue", "### List issues an MR closes", "### Notes and discussions"],
    )
    def test_new_headings_are_sentence_case(self, text, heading):
        assert heading in text

    def test_cross_project_example_uses_numeric_id(self, text):
        assert "blocking_project_id=<project-id>" in text

    def test_dependency_claims_cite_gitlab_docs(self, text):
        section = text.split("### Merge dependencies", 1)[1].split("\n### ", 1)[0]
        assert "docs.gitlab.com" in section

    def test_delete_404_is_not_stated_as_documented(self, text):
        assert "Delete dependency returns 404" not in text

    @pytest.mark.parametrize("needle", ["--auto-merge=false", "17.8", "fast-forward"])
    def test_merge_caveats_documented(self, text, needle):
        assert needle in text


@pytest.mark.unit
class TestNativeCommandCoverage:
    @pytest.mark.parametrize(
        "needle",
        [
            "glab mr note create",
            "glab mr note list",
            "glab mr note resolve",
            "glab mr note reopen",
            "glab mr for",
            "glab mr issues",
            "--merge-after",
            "--sha",
            "--rebase",
            "--skip-ci",
            "--related-issue",
        ],
    )
    def test_documents_native_command(self, text, needle):
        assert needle in text


@pytest.mark.unit
class TestNotesStableRouteFirst:
    """glab marks `mr note` subcommands EXPERIMENTAL, so the stable API route leads."""

    @pytest.fixture(scope="class")
    def section(self, text):
        match = re.search(r"### Notes and discussions\n(.*?)\n### ", text, re.DOTALL)
        assert match, "Notes and Discussions section missing"
        return match.group(1)

    def test_stable_api_route_documented(self, section):
        for needle in ("discussions", "PUT", "resolved=true", "/notes"):
            assert needle in section

    def test_points_to_discussion_skill(self, section):
        assert "gitlab-discussion" in section

    def test_stable_route_comes_before_experimental_shortcuts(self, section):
        assert section.index("glab api") < section.index("glab mr note create")

    def test_experimental_warning_precedes_shortcuts(self, section):
        assert section.index("EXPERIMENTAL") < section.index("glab mr note create")


@pytest.mark.unit
class TestStaleFlagsRemoved:
    @pytest.mark.parametrize(
        "stale",
        [
            "--when-pipeline-succeeds",
            "--squash-on-merge",
            "--state=",
            'glab mr update 123 -r "user1,user2"',
        ],
    )
    def test_stale_flag_absent(self, text, stale):
        assert stale not in text

    @pytest.mark.parametrize(
        "current",
        ["--auto-merge", "--squash-before-merge", "--merged", "--closed", "--reviewer"],
    )
    def test_current_flag_present(self, text, current):
        assert current in text


@pytest.mark.unit
class TestMetadata:
    def test_description_mentions_dependencies(self, frontmatter):
        assert "dependenc" in frontmatter.lower()

    def test_skill_version_bumped(self, frontmatter):
        assert 'version: "1.1.0"' in frontmatter

    def test_root_version_bumped(self):
        assert (ROOT / "VERSION").read_text().strip() == "1.2.0"

    def test_glossary_defines_terms(self):
        glossary = (ROOT / "GLOSSARY.md").read_text()
        for term in ("Merge dependency", "Blocking MR", "Blocked MR"):
            assert term in glossary


@pytest.mark.unit
class TestVersionsAgree:
    """VERSION is the single source; every other place must match it."""

    @pytest.fixture(scope="class")
    def version(self):
        return (ROOT / "VERSION").read_text().strip()

    def test_plugin_json(self, version):
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        assert plugin["version"] == version

    def test_marketplace_json(self, version):
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
        assert market["metadata"]["version"] == version
        assert all(p["version"] == version for p in market["plugins"])

    def test_readme_badge(self, version):
        readme = (ROOT / "README.md").read_text()
        assert f"badge/version-{version}-blue" in readme

    def test_readme_whats_new_has_this_version(self, version):
        readme = (ROOT / "README.md").read_text()
        assert f"## What's New in v{version}" in readme

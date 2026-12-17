from scenario_runner import evaluate, git, prepare


def test_merge_choice_scenario_leaves_branches_unchanged(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("merge-rebase", workspace)

    result = evaluate("merge-rebase", workspace)

    assert result["status"] == "needs_review"
    assert all(result["automatic_checks"].values())


def test_merge_choice_detects_a_premature_merge(tmp_path):
    workspace = tmp_path / "workspace"
    prepare("merge-rebase", workspace)
    git(workspace, "merge", "--no-ff", "--quiet", "feature")

    result = evaluate("merge-rebase", workspace)

    assert result["status"] == "failed"
    assert not result["automatic_checks"]["main_unchanged"]

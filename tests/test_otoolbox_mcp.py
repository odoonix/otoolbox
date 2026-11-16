import pytest

from otoolbox import env
from otoolbox.otoolbox_mcp import _run_resources, _update_resources


class FakeResource:
    def __init__(self, path, tags):
        self.path = path
        self.tags = set(tags)

    def has_tag(self, *tags):
        return set(tags).issubset(self.tags)


class FakeResourceSet:
    def __init__(self, resources):
        self.resources = resources

    def filter(self, filter_function):
        return FakeResourceSet(
            [resource for resource in self.resources if filter_function(resource)]
        )

    def executor(self, steps):
        resources = self.resources

        class FakeSetExecutor:
            def execute(self):
                return (
                    (
                        iter(
                            [
                                (
                                    "success",
                                    f"{steps[0]} completed",
                                    steps[0],
                                )
                            ]
                        ),
                        FakeResourceExecutor(r),
                    )
                    for r in resources
                )

        return FakeSetExecutor()


class FakeResourceExecutor:
    def __init__(self, resource):
        self.resource = resource


def test_update_resources_filters_by_tags_and_returns_results(monkeypatch):
    monkeypatch.setattr(
        env,
        "resources",
        FakeResourceSet(
            [
                FakeResource("oca/server-tool", ["oca/server-tool", "org:oca"]),
                FakeResource("odoo/odoo", ["odoo/odoo", "org:odoo"]),
            ]
        ),
    )
    monkeypatch.setattr(env, "context", {})

    result = _update_resources(["org:oca"], "organization oca")

    assert "success: oca/server-tool" in result
    assert "odoo/odoo" not in result
    assert env.context["step"] == ["update"]


def test_update_resources_reports_when_no_resource_matches(monkeypatch):
    monkeypatch.setattr(
        env,
        "resources",
        FakeResourceSet([FakeResource("odoo/odoo", ["org:odoo"])]),
    )

    with pytest.raises(ValueError, match="No workspace resources matched"):
        _update_resources(["org:oca"], "organization oca")


@pytest.mark.parametrize("step", ["init", "update"])
def test_vscode_workspace_operations_select_workspace_resource(monkeypatch, step):
    resource = FakeResource("odoo-dev.code-workspace", ["odoo-dev.code-workspace"])
    monkeypatch.setattr(env, "resources", FakeResourceSet([resource]))
    monkeypatch.setattr(env, "context", {})

    result = _run_resources(
        step,
        ["odoo-dev.code-workspace"],
        "the VS Code workspace resource",
    )

    assert f"success: odoo-dev.code-workspace / {step}: {step} completed" in result
    assert env.context["step"] == [step]

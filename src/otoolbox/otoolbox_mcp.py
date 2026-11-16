"""MCP server entry point for Otoolbox."""

SERVER_INSTRUCTIONS = """
Otoolbox creates and maintains Odoo development and production-source workspaces.
It manages workspace resources such as Git repositories, addons, configuration,
and VS Code workspace settings through lifecycle operations.

The current working directory is the active workspace. Use the narrowest tool
that matches the user's request:
- Use add_github_repository to add and initialize a GitHub repository.
- Use update_repository to update one organization/repository.
- Use update_organization to update repositories from one GitHub organization.
- Use update_all_resources only when the user asks to update the whole workspace.
- Use init_vscode_workspace to create or recreate VS Code workspace settings.
- Use update_vscode_workspace to refresh those settings.
- Use otoolbox_status only to check server availability.

These operations change files and may run Git commands. Do not select a broader
scope than requested. Report processor results and errors; never claim an
operation succeeded when its processors failed.
""".strip()


def _format_execution_result(results):
    from otoolbox.constants import PROCESS_FAIL

    lines = []
    for processor_results, executor in results:
        for result, message, processor in processor_results:
            lines.append(f"{result}: {executor.resource.path} / {processor}: {message}")
            if result == PROCESS_FAIL:
                raise RuntimeError(
                    f"Failed to process {executor.resource.path}: {message}"
                )
    return lines


def _run_resources(step, tags, description):
    from otoolbox import env

    resources = env.resources.filter(lambda resource: resource.has_tag(*tags))
    if not resources.resources:
        raise ValueError(f"No workspace resources matched {description}.")

    env.context.update(
        {
            "tags": tags,
            "step": [step],
            "ssh_auth": True,
            "git_repositories_policy": "standalone",
            "git_repositories_root": "../main",
        }
    )
    results = resources.executor([step]).execute()
    details = _format_execution_result(
        [(list(processors), executor) for processors, executor in results]
    )
    if not details:
        return f"No {step} processors ran for {description}."
    return "\n".join(details)


def _update_resources(tags, description):
    return _run_resources("update", tags, description)


def create_server():
    """Create the Otoolbox MCP server and register its tools."""
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as error:
        raise RuntimeError(
            'The MCP server dependency is missing. Install it with '
            '`pip install "otoolbox[mcp]"`.'
        ) from error

    server = FastMCP("otoolbox", instructions=SERVER_INSTRUCTIONS)

    @server.tool()
    def otoolbox_status() -> str:
        """Check that the Otoolbox MCP server is available.

        This tool takes no parameters and does not change the workspace.
        """
        return "Otoolbox MCP server is running."

    @server.tool()
    def add_github_repository(organization: str, repository: str) -> str:
        """Add and initialize a GitHub repository in the current Otoolbox workspace.

        This registers the repository as a workspace resource, initializes and
        verifies it, and updates the VS Code workspace configuration.

        Args:
            organization: GitHub organization name, such as "oca". Do not include
                a URL or the repository name.
            repository: Repository name in that organization, such as "server-tool".
                Do not include the organization or a GitHub URL.
        """
        from otoolbox.addons.repositories import add_repository_to_workspace

        repo_results, workspace_results = add_repository_to_workspace(
            organization,
            repository,
        )
        details = _format_execution_result(repo_results)
        details.extend(_format_execution_result(workspace_results))
        if not details:
            return (
                f"No processor results were returned for "
                f"{organization}/{repository}; verify the workspace state."
            )
        return "\n".join(details)

    @server.tool()
    def update_repository(organization: str, repository: str) -> str:
        """Update one repository resource in the active Otoolbox workspace.

        Args:
            organization: GitHub organization name, such as "oca". Pass only the
                organization name, not a URL or an "org:" tag.
            repository: Repository name in that organization, such as "server-tool".
                Pass only the repository name, not a URL or "organization/repository".
        """
        from otoolbox.addons.repositories import extract_github_info

        organization, repository, message = extract_github_info(
            f"{organization}/{repository}"
        )
        if message:
            raise ValueError(message)
        organization = organization.lower()
        repository = repository.lower()
        return _update_resources(
            [f"{organization}/{repository}"],
            f"repository {organization}/{repository}",
        )

    @server.tool()
    def update_organization(organization: str) -> str:
        """Update all repository resources belonging to one GitHub organization.

        Args:
            organization: GitHub organization name, such as "oca" or "odoo".
                Pass only the organization name; do not include "org:", a
                repository name, or a GitHub URL.
        """
        from otoolbox.addons.repositories import extract_github_info

        organization, _, message = extract_github_info(f"{organization}/repository")
        if message:
            raise ValueError(message)
        organization = organization.lower()
        return _update_resources(
            [f"org:{organization}"],
            f"organization {organization}",
        )

    @server.tool()
    def update_all_resources() -> str:
        """Update every resource defined in the active Otoolbox workspace.

        This tool takes no parameters. It has a broad effect; use it only when
        the user requests an update of the entire workspace.
        """
        return _update_resources([], "all workspace resources")

    @server.tool()
    def init_vscode_workspace() -> str:
        """Create or recreate VS Code settings for the active Otoolbox workspace.

        This runs the init lifecycle step on the "odoo-dev.code-workspace"
        resource only. It takes no parameters.
        """
        return _run_resources(
            "init",
            ["odoo-dev.code-workspace"],
            "the VS Code workspace resource",
        )

    @server.tool()
    def update_vscode_workspace() -> str:
        """Refresh VS Code settings for the active Otoolbox workspace.

        This runs the update lifecycle step on the "odoo-dev.code-workspace"
        resource only. It takes no parameters.
        """
        return _run_resources(
            "update",
            ["odoo-dev.code-workspace"],
            "the VS Code workspace resource",
        )

    return server


def _main():
    """Run the MCP server over standard input and output."""
    import os

    from otoolbox import _load_application, env

    env.context["path"] = os.getcwd()
    _load_application()
    create_server().run(transport="stdio")


if __name__ == "__main__":
    _main()
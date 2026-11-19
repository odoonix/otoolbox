"""The **Maintainer** Python package offers CLI tools for automating package updates,
repository tracking, database management, and backups.

The **Maintainer** Python package is a powerful CLI utility designed to simplify the
workflows of software maintainers. It provides commands for automating essential
maintenance tasks, such as updating packages, tracking changes in repositories,
managing and inspecting databases, and creating backups. This tool helps ensure systems
remain up-to-date, secure, and efficient, while reducing manual overhead. Whether
managing single projects or complex multi-repository envs, the Maintainer
package offers a reliable and streamlined solution for maintenance operations.
"""

import os

from typing import List
import re
import csv

import dotenv
import typer

from typing_extensions import Annotated
from rich.console import Console
from rich.table import Table

from otoolbox import env
from otoolbox import utils
from otoolbox.constants import (
    RESOURCE_PRIORITY_ROOT,
    RESOURCE_TAGS_GIT,
    PROCESS_SUCCESS,
)

from otoolbox.addons.repositories.constants import (
    REPOSITORIES_PATH,
    RESOURCE_REPOSITORIES_PATH,
)
from otoolbox.addons.repositories import config, util, git
from otoolbox.addons.repositories.export import (
    export_console_table,
    export_console_list,
)
###################################################################
# Utils
###################################################################


def extract_github_info(github_url):
    # Regular expression pattern for GitHub repository URL
    # Matches both SSH (git@github.com:org/repo.git) and HTTPS (https://github.com/org/repo.git) formats
    patterns = [
        r"(?:git@|https://)github\.com[:/](?P<organization>[A-Za-z0-9-]+)/(?P<repository>[A-Za-z0-9_-]+)(?:\.git)?$",
        r"^(?P<organization>[A-Za-z0-9-]+)/(?P<repository>[A-Za-z0-9_-]+)$",
    ]

    if not github_url:
        return None, None, "GitHub URL cannot be empty"
    # Try to match the pattern
    for pattern in patterns:
        match = re.match(pattern, github_url)

        if match:
            organization = match.group("organization")
            repository = match.group("repository")

            # Validate repository name according to Git repository naming rules
            # Repository names can contain letters, numbers, hyphens, underscores, and periods
            # Must not start or end with a period, must not contain consecutive periods
            repo_valid_pattern = (
                r"^[A-Za-z0-9](?:[A-Za-z0-9_-]*[A-Za-z0-9])?$|^[A-Za-z0-9]$"
            )

            if not re.match(repo_valid_pattern, repository):
                return None, None, "Invalid repository name"

            return organization, repository, None

    return None, None, "Invalid GitHub URL format"


###################################################################
# cli
###################################################################
app = typer.Typer()
app.__cli_name__ = "repo"


@app.command(name="list")
def command_list(
    output_format: Annotated[
        str, typer.Option(help="Export list of repositories in many format.")
    ] = "table",
    odoo_addon_folder: Annotated[
        bool,
        typer.Option(help="Filter empty odoo repositoires."),
    ] = True,
):
    """Print list of repositories"""
    repo_list = env.resources.filter(
        lambda resource: resource.has_tag(RESOURCE_TAGS_GIT)
    )

    if odoo_addon_folder:
        repo_list = repo_list.filter(
            lambda resource: git.is_not_empty_odoo_addons_repository(resource)[0]
            == PROCESS_SUCCESS
        )

    if output_format == "table":
        export_console_table(repo_list)
        return

    if output_format == "list":
        export_console_list(repo_list)
        return

    raise Exception(f"Fromate {output_format} not suportet")


def add_repository_to_workspace(
    organization,
    repository,
    branch=None,
    title=None,
    description=None,
    tags=None,
):
    """Register a GitHub repository and run its workspace processors."""
    organization, repository, message = extract_github_info(
        f"{organization}/{repository}"
    )
    if message:
        raise ValueError(message)

    repository = repository.lower()
    organization = organization.lower()
    config.add_repository(
        {
            "repository": repository,
            "organization": organization,
            "branch": branch or env.context.get("odoo_version"),
            "title": title,
            "description": description,
            "tags": tags or [],
        }
    )

    repo_result = (
        env.resources.filter(
            lambda resource: resource.path == f"{organization}/{repository}"
        )
        .executor(["init", "verify"])
        .execute()
    )
    workspace_result = (
        env.resources.filter(
            lambda resource: resource.path == "odoo-dev.code-workspace"
        )
        .executor(["update"])
        .execute()
    )
    return (
        _materialize_execution_result(repo_result),
        _materialize_execution_result(workspace_result),
    )


def _materialize_execution_result(result):
    return [(list(processors), executor) for processors, executor in result]


@app.command(name="add")
def command_add(
    url: Annotated[str, typer.Argument(help="The repository URL.")] = None,
    organization: Annotated[
        str,
        typer.Option(help="organization."),
    ] = None,
    repository: Annotated[
        str,
        typer.Option(help="repository."),
    ] = None,
    branch: Annotated[
        str,
        typer.Option(help="branch."),
    ] = None,
    title: Annotated[
        str,
        typer.Option(help="title."),
    ] = None,
    description: Annotated[
        str,
        typer.Option(help="description."),
    ] = None,
    tags: Annotated[
        List[str],
        typer.Option(help="tags."),
    ] = None,
):
    """Add a new repository to the workspace"""
    if url:
        organization, repository, message = extract_github_info(url)
        if message:
            env.console.print(message)
            return

    if not repository or not organization:
        env.console.print("Repository and Organization name is required!!")
        return
    try:
        repo_result, workspace_result = add_repository_to_workspace(
            organization,
            repository,
            branch=branch,
            title=title,
            description=description,
            tags=tags,
        )
    except ValueError as error:
        env.console.print(str(error))
        return
    utils.print_result(repo_result)
    utils.print_result(workspace_result)


@app.command(name="remove")
def command_remove(
    repository: Annotated[str, typer.Argument(help="The repository URL.")] = None,
    organization: Annotated[
        str,
        typer.Option(help="organization."),
    ] = None,
    project: Annotated[
        str,
        typer.Option(help="project."),
    ] = None,
):
    """Remove a repository from workspace"""
    if repository:
        organization, project, message = extract_github_info(repository)
        if message:
            env.console.print(message)
            return

    if not project or not organization:
        env.console.print("Project and Organization name is required!!")
        return
    repository = repository.lower()
    organization = organization.lower()

    config.remove_repository(organization, project)
    utils.print_result(
        env.resources.filter(
            lambda resource: resource.path == f"{organization}/{project}"
        )
        .executor(["destroy"])
        .execute()
    )
    env.resources = env.resources - env.resources.filter(
        lambda resource: resource.path == f"{organization}/{project}"
    )
    utils.print_result(
        env.resources.filter(
            lambda resource: resource.path == "odoo-dev.code-workspace"
        )
        .executor(["update"])
        .execute()
    )


@app.command(name="merge")
def command_merge(
    repo_db: Annotated[
        str,
        typer.Option(
            prompt="The distination repository", help="The repository database."
        ),
    ] = None,
    repo: Annotated[
        str,
        typer.Option(prompt="The source repository", help="Project repository."),
    ] = None,
):
    """Remove a repository from workspace"""
    env.context.update({"should_skip_auto_operations": True})
    config.merge_repository(repo_db, repo)


@app.command(name="init")
def command_init(
    repository: Annotated[
        str, typer.Argument(help="The repository URL or path.")
    ] = None,
):
    """Inint a repository with precommit"""

    # TODO: maso, 2025: check if copier, pre-commit are installed
    # Clone this template and answer its questions
    # copier copy --UNSAFE https://github.com/OCA/oca-addons-repo-template.git some-repo
    organization, project, message = extract_github_info(repository)
    if message:
        env.console.print(message)
        return
    organization = organization.lower()
    project = project.lower()
    resource = env.resources[f"{organization}/{project}"]
    if not resource:
        env.console.print("Related resource not found.")
        return

    result = utils.call_process_safe(
        [
            "copier",
            "copy",
            "--UNSAFE",
            "https://github.com/OCA/oca-addons-repo-template.git",
            resource.path,
        ],
        cwd=env.get_workspace(),
        timeout=60,
    )

    if result.returncode != 0:
        env.console.print(result.stderr)
        return

    # Commit that
    # cd some-repo
    # git add .
    # pre-commit install
    utils.call_process_safe(
        [
            "pre-commit",
            "install",
        ],
        cwd=env.get_workspace_path(repository),
    )
    # pre-commit run -a
    # git commit -am 'Hello world 🖖'


@app.command(name="sync-shielded")
def command_sync_shielded():
    """Sync repositories that have a mirror to their target mirror location.

    Finds all git resources with a mirror defined (has_mirror=True), verifies
    the source repository exists locally, and copies its content (excluding .git
    and otoolbox.toml) to the mirror target path using rsync.
    """
    # Collect all paths that are mirror targets so we can detect cycles:
    # a repo that is itself a mirror target must not be re-synced elsewhere.
    mirror_target_paths = set()
    for resource in env.resources.filter(
        lambda r: r.has_tag(RESOURCE_TAGS_GIT) and getattr(r, "has_mirror", False)
    ):
        mirror_org = getattr(resource, "linked_shielded_organization", None)
        mirror_repo = getattr(resource, "linked_shielded_repository", None)
        if mirror_org and mirror_repo:
            mirror_target_paths.add(f"{mirror_org}/{mirror_repo}")

    # Only process repos that have a mirror AND are not themselves a mirror target
    repo_list = env.resources.filter(
        lambda r: (
            r.has_tag(RESOURCE_TAGS_GIT)
            and getattr(r, "has_mirror", False)
            and r.path not in mirror_target_paths
        )
    )

    for repo in repo_list:
        mirror_org = getattr(repo, "linked_shielded_organization", None)
        mirror_repo = getattr(repo, "linked_shielded_repository", None) or getattr(
            repo, "linked_shielded_repo", None
        )

        if not mirror_org or not mirror_repo:
            env.console.print(
                f"[yellow]Skipping {repo.path}: mirror target not configured.[/yellow]"
            )
            continue

        source_path = env.get_workspace_path(mirror_org, mirror_repo)
        target_path = env.get_workspace_path(repo.path)

        if not os.path.isdir(source_path):
            env.console.print(
                f"[red]Skipping {repo.path}: mirror source "
                f"'{mirror_org}/{mirror_repo}' does not exist in the workspace.[/red]"
            )
            continue

        if not os.path.isdir(target_path):
            env.console.print(
                f"[red]Skipping {repo.path}: local target directory does not exist.[/red]"
            )
            continue

        env.console.print(
            f"[cyan]Syncing [bold]{mirror_org}/{mirror_repo}[/bold] → "
            f"[bold]{repo.path}[/bold] ...[/cyan]"
        )

        result = utils.call_process_safe(
            [
                "rsync",
                "-r",
                "-v",
                "--delete",
                "--exclude",
                ".git",
                "--exclude",
                "otoolbox.toml",
                "--exclude",
                ".ruff_cache",
                source_path + "/",
                target_path + "/",
            ],
            cwd=env.get_workspace(),
            timeout=60,
        )

        if result.returncode == 0:
            env.console.print(
                f"[green]✓ Synced {mirror_org}/{mirror_repo} → {repo.path}[/green]"
            )
        else:
            env.console.print(
                f"[red]✗ rsync failed for {repo.path}:[/red]\n{result.stderr}"
            )


#
# maso, 2025: to init new version
#
# When a new version of Odoo is released, we need to create a new
# empty branch. This command is meant to create and initialize that
# branch.
#
# Command:
#
# otoolbox repo new-branch --branch 19.0 --tags <tag como list>
#
# How to create new empty branch:
#
#   git switch --orphan <new branch>
#   git commit --allow-empty -m "Initial commit on orphan branch"
#   git push -u origin <new branch>
#
#  see: https://stackoverflow.com/a/34100189/635891
#


@app.command(name="new-branch")
def command_new_branch(
    branch: Annotated[
        str,
        typer.Option(
            prompt="The target branch",
            help="Should set the target branch name.",
            envvar="NEW_BRANCH",
        ),
    ] = None,
    tags: Annotated[
        List[str],
        typer.Option(help="tags."),
    ] = None,
):
    """Create a new empty branch for all repositories"""
    current_branch = env.context.get("odoo_version")
    tags = tags if tags else []
    repo_list = env.resources.filter(lambda resource: resource.has_tag("repository"))

    repo_list = repo_list.filter(lambda resource: resource.has_tag(*tags))
    for repo in repo_list:
        env.console.print(f"Checkout repository {repo.path}")
        result = utils.call_process_safe(
            [
                "git",
                "fetch",
            ],
            cwd=repo.path,
            timeout=60,
        )
        if result.returncode != 0:
            env.console.print(result.stderr)
            continue

        env.console.print(f"Create branc {branch}")
        result = utils.call_process_safe(
            [
                "git",
                "switch",
                "--orphan",
                branch,
            ],
            cwd=repo.path,
            timeout=60,
        )
        if result.returncode != 0:
            env.console.print(result.stderr)
            continue

        env.console.print(f"Push branc {branch}")
        result = utils.call_process_safe(
            [
                "git",
                "commit",
                "--allow-empty",
                "-m",
                "Initial commit on orphan branch",
            ],
            cwd=repo.path,
            timeout=60,
        )
        if result.returncode != 0:
            env.console.print(result.stderr)
            continue

        result = utils.call_process_safe(
            [
                "git",
                "push",
                "-u",
                "origin",
                branch,
            ],
            cwd=repo.path,
            timeout=60,
        )
        if result.returncode != 0:
            env.console.print(result.stderr)
            continue

    for repo in repo_list:
        result = utils.call_process_safe(
            [
                "git",
                "checkout",
                current_branch,
            ],
            cwd=repo.path,
            timeout=60,
        )
        if result.returncode != 0:
            env.console.print(result.stderr)
            continue


@app.command(name="load-csv")
def command_load_csv_file(
    csv_file: Annotated[
        str,
        typer.Option(
            prompt="The CSV file", help="The repository list is load from CSV file."
        ),
    ] = None,
):
    """Load CSV file and stor into the JSON list

    Then call update repos
    """
    reposiotires_path = env.get_workspace_path(REPOSITORIES_PATH)
    util.repository_list_csv_to_json(
        csv_file_path=csv_file, json_file_path=reposiotires_path
    )


@app.command("export")
def command_export_repositories_list(
    csv_file: Annotated[
        str,
        typer.Option("--csv", help="CSV file name."),
    ] = None,
):
    """Export list of repositories to import in odoo"""
    # 1. get list of all repositories
    # 2. create a list  id, name, git_url
    #   id    : db_repo_{organization}_{repository}
    #   name  : {organization}/{repository}
    #   git_ur: ??
    # 3. store in outpu in format of csv

    repo_list = env.resources.filter(lambda resource: resource.has_tag("repository"))
    rows = [
        (
            # id
            "db_repo_{organization}_{repository}".format(
                repository=repo.repository,
                organization=repo.organization,
            ),
            # name
            "{organization}/{repository}".format(
                repository=repo.repository,
                organization=repo.organization,
            ),
            # git_url
            "git@github.com/{organization}/{repository}.git".format(
                repository=repo.repository,
                organization=repo.organization,
            ),
        )
        for repo in repo_list
    ]

    # Console reperesentation
    table = Table(title="Repositories")
    table.add_column("id", justify="left", style="cyan", no_wrap=True)
    table.add_column("name", justify="left", style="green", no_wrap=True)
    table.add_column("git_url", justify="left", style="green", no_wrap=True)
    for row in rows:
        table.add_row(*row)
    console = Console()
    console.print(table)

    # store in output
    if csv_file:
        with open(csv_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "name", "git_url"])
            writer.writerows(rows)


###################################################################
# init
###################################################################


def init(addon):
    """Init the resources for the workspace"""
    env.add_resource(
        priority=RESOURCE_PRIORITY_ROOT,
        path=REPOSITORIES_PATH,
        title="List of managed repositories",
        description="Adding, removing, and updating repositories in the workspace is done through this file",
        init=[
            utils.constructor_copy_resource(
                RESOURCE_REPOSITORIES_PATH, package_name=__name__
            )
        ],
        udpate=[],
        destroy=[utils.delete_file],
        verify=[utils.is_file, utils.is_readable],
        tags=[],
    )

    config.load_repos_resources()


###################################################################
# Application entry point
# Launch application if called directly
###################################################################
def _main():
    dotenv.load_dotenv(".env")
    app()


if __name__ == "__main__":
    _main()

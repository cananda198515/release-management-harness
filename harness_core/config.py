"""Strict MVP project configuration contract."""
from pathlib import Path
import yaml

class ConfigurationError(ValueError):
    pass


def _mapping(value, label):
    if not isinstance(value, dict):
        raise ConfigurationError(f"{label} must be a mapping")
    return value


def _nonempty_string(mapping, key, label):
    value = mapping.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ConfigurationError(f"{label}.{key} must be a nonempty string")
    return value.strip()


def validate_config(document):
    root = _mapping(document, "config")
    if type(root.get("schema_version")) is not int or root["schema_version"] != 1:
        raise ConfigurationError("schema_version must be integer 1")
    project = _mapping(root.get("project"), "project")
    _nonempty_string(project, "name", "project")
    if project.get("language") != "java" or project.get("build_tool") != "maven":
        raise ConfigurationError("MVP requires project.language=java and project.build_tool=maven")
    release = _mapping(root.get("release"), "release")
    _nonempty_string(release, "target_branch", "release")
    if release.get("versioning") != "semver":
        raise ConfigurationError("release.versioning must be semver")
    review = _mapping(root.get("review"), "review")
    reviewers = review.get("reviewers")
    if not isinstance(reviewers, list) or not reviewers or any(not isinstance(x, str) or not x.strip() for x in reviewers):
        raise ConfigurationError("review.reviewers must contain at least one nonempty reviewer")
    deployment = _mapping(root.get("deployment"), "deployment")
    if deployment.get("provider") != "gcp-cloud-run":
        raise ConfigurationError("MVP deployment.provider must be gcp-cloud-run")
    for key in ("dev_service", "prod_service"):
        _nonempty_string(deployment, key, "deployment")
    approvals = _mapping(root.get("approvals"), "approvals")
    for key in ("technical", "business", "change"):
        if approvals.get(key) != "required":
            raise ConfigurationError(f"approvals.{key} must be required")
    return root


def load_config(path):
    try:
        doc = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise ConfigurationError(f"Cannot read valid config: {exc}") from exc
    return validate_config(doc)

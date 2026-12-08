"""Provider contracts only. No network, deployment or approval operations are implemented."""
from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass(frozen=True)
class ReleaseIdentity:
    repository: str
    commit_sha: str
    release_id: str

class SourceProvider(ABC):
    @abstractmethod
    def find_pull_request(self, repository: str, branch: str) -> str | None: ...
    @abstractmethod
    def create_pull_request(self, repository: str, branch: str, target: str) -> str: ...

class BuildProvider(ABC):
    @abstractmethod
    def verify(self, project_directory: str) -> bool: ...

class DeploymentProvider(ABC):
    @abstractmethod
    def deploy(self, identity: ReleaseIdentity, artifact_digest: str, environment: str) -> str: ...
    @abstractmethod
    def verify(self, identity: ReleaseIdentity, environment: str, artifact_digest: str) -> bool: ...

class ChangeProvider(ABC):
    @abstractmethod
    def find_or_create(self, identity: ReleaseIdentity, payload: dict) -> str: ...
    @abstractmethod
    def approved(self, ticket_id: str, identity: ReleaseIdentity, artifact_digest: str) -> bool: ...

class NotificationProvider(ABC):
    @abstractmethod
    def send(self, release_id: str, recipients: list[str], message: str) -> None: ...

class ProviderNotConfigured(RuntimeError):
    """Fail closed when an adapter has not been implemented/configured."""

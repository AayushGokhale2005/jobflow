
from abc import ABC, abstractmethod
from typing import BinaryIO, Optional

class StorageBackend(ABC):
    @abstractmethod
    async def save(self, key: str, data: bytes, content_type: Optional[str] = None) -> str:
        ...

    @abstractmethod
    async def load(self, key: str) -> bytes:
        ...

    @abstractmethod
    async def delete(self, key: str) -> None:
        ...

    @abstractmethod
    async def exists(self, key: str) -> bool:
        ...

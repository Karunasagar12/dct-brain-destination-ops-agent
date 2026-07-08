from __future__ import annotations

from abc import ABC, abstractmethod


class SignalAdapter(ABC):
    name: str

    @abstractmethod
    def available(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def fetch(self, query: str, limit: int = 25) -> list[dict]:
        raise NotImplementedError

    @abstractmethod
    def normalize(self, raw: dict) -> dict:
        raise NotImplementedError

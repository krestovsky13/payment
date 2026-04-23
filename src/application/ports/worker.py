from abc import ABC, abstractmethod


class Worker(ABC):
    @abstractmethod
    async def stop(self):
        raise NotImplementedError

    @abstractmethod
    async def run(self):
        raise NotImplementedError

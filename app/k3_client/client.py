import logging

from abc import ABC, abstractmethod

from app.k3_client.cookie_manager import cookie_manager

logger = logging.getLogger(__name__)


class BaseK3Api(ABC):
    def __init__(self):
        self.cookie_mgr = cookie_manager
        self.url: str

        if self.__class__ is BaseK3Api:
            raise TypeError("Cannot instantiate abstract class Test directly")

    @abstractmethod
    def fetch_and_save(self) -> None:
        pass

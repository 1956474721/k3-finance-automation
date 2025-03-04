from abc import ABC, abstractmethod


class BaseK3(ABC):
    @abstractmethod
    def execute(self):
        pass

    @abstractmethod
    def _k3_request(self):
        pass

    @abstractmethod
    def _data_transformer(self, json_data):
        pass

    @abstractmethod
    def _starrocks_writer(self, csv_format_data: list):
        pass

    @abstractmethod
    def _main(self):
        pass

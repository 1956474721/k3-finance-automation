from datetime import datetime


class DateUtil:
    @staticmethod
    def get_now_datetime() -> str:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return now

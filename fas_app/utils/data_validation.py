from datetime import datetime
from fastapi import HTTPException
from pydantic import ValidationError


def validate_date(date: str, format_str: str = "%Y-%m-%d %H:%M:%S") -> datetime:
    """
    判断单个日期的合法性
    :param date:日期，一般为str类型
    :param format_str:
    :return:
    """
    try:
        val_date = datetime.strptime(date, format_str)
        min_date = datetime(2012, 1, 1)
        current_date = datetime.now()
        if val_date < min_date:
            raise ValueError(f"日期不能早于 {min_date.strftime('%Y-%m-%d')}")
        elif val_date > current_date:
            raise ValueError(f"日期不能晚于当前日期 {current_date.strftime('%Y-%m-%d')}")
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail={
                "error": "日期合法性校验失败",
                "message": str(e),
                "required_format": format_str,
                "date_constraints": {
                    "min_date": "2000-01-01",
                    "max_date": f"{datetime.now().strftime('%Y-%m-%d')}",
                }
            }
        )
    return val_date


def validate_date_range(start: datetime, end: datetime) -> tuple[datetime, datetime]:
    """
    校验输入的日期范围是否合法
    :param start:
    :param end:
    :return:
    """
    try:
        if start > end:
            raise ValueError("开始日期不能晚于结束日期")
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail={
                "error": "日期合法性校验失败",
                "message": str(e)
            }
        )
    return start, end


def validate_period(period: str) -> str:
    """
    period字段合法性校验
    :param period:
    :return:
    """
    try:
        if (1 > int(period)) or (int(period) > 13):
            raise ValueError(f"期间输入不合理，应在1~13之间")
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail={
                "error": "期间合法性校验失败",
                "message": str(e)
            }
        )
    return period


def validate_period_range(start_period: str | int, end_period: str | int) -> tuple[str, str]:
    """
    开始期间和结束期间 合法性校验
    :param start_period:
    :param end_period:
    :return:
    """
    try:
        if start_period > end_period:
            raise ValueError("期间输入不合理，开始期间不能大于结束期间")
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail={
                "error": "期间合法性校验失败",
                "message": str(e)
            }
        )
    return start_period, end_period


def validate_year(year: int) -> int:
    """
    年份字段合法性校验
    :param year:
    :return:
    """
    try:
        current_year = datetime.now().year
        min_year = 2012
        if (year > current_year) or (year < min_year):
            raise ValueError(f"年份输入不合理")
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail={
                "error": "年份合法性校验失败",
                "message": str(e)
            }
        )
    return year


def validate_filter(filter_list: list) -> list:
    """
    凭证查询输入查询条件合法性检验
    :param filter_list:
    :return:
    """
    try:
        required_fields = {'FieldName', 'Compare', 'Value', 'Left', 'Right', 'Logic'}
        for index, item in enumerate(filter_list):
            # 检查元素是否为字典
            if not isinstance(item, dict):
                raise ValueError(f"{index}筛选条件非字典")
            missing_fields = required_fields - item.keys()
            if missing_fields:
                raise ValueError(f"{index}缺失字段，{', '.join(missing_fields)}")
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail={
                "error": "筛选条件合法性校验失败",
                "message": str(e)
            }
        )
    return filter_list

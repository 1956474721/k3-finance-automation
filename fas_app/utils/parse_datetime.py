from typing import Optional
from datetime import datetime

DEFAULT_DATE = datetime(1970, 1, 1)

def parse_k3_date(date_str: Optional[str]) -> datetime:
    """解析 K3 时间（兼容空值和多种格式）"""
    if not date_str:  # 处理空字符串或 None
        return DEFAULT_DATE

    try:
        # 尝试解析带毫秒的格式
        return datetime.strptime(date_str, "%Y-%m-%dT%H:%M:%S.%f")
    except ValueError:
        try:
            # 尝试解析不带毫秒的格式
            return datetime.strptime(date_str, "%Y-%m-%dT%H:%M:%S")
        except:
            # 解析失败时返回默认值
            return DEFAULT_DATE



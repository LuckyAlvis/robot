"""
日期解析工具：将相对日期转换为标准日期格式
"""
import re
from datetime import datetime, timedelta
from typing import Optional


# 相对日期映射
RELATIVE_DATE_MAP = {
    "今天": 0,
    "今日": 0,
    "昨天": -1,
    "昨日": -1,
    "前天": -2,
    "前日": -2,
    "大前天": -3,
    "明天": 1,
    "明日": 1,
    "后天": 2,
}


def parse_relative_date(text: str, base_date: datetime = None) -> Optional[str]:
    """
    解析文本中的相对日期
    
    @param text 包含日期描述的文本
    @param base_date 基准日期，默认为今天
    @return 标准日期字符串 (YYYY-MM-DD)，如果未找到则返回 None
    """
    if base_date is None:
        base_date = datetime.now()
    
    # 检查相对日期
    for keyword, offset in RELATIVE_DATE_MAP.items():
        if keyword in text:
            target_date = base_date + timedelta(days=offset)
            return target_date.strftime("%Y-%m-%d")
    
    # 检查 "X天前" 格式
    match = re.search(r'(\d+)\s*天前', text)
    if match:
        days = int(match.group(1))
        target_date = base_date - timedelta(days=days)
        return target_date.strftime("%Y-%m-%d")
    
    # 检查 "X月X日" 格式
    match = re.search(r'(\d{1,2})\s*月\s*(\d{1,2})\s*[日号]', text)
    if match:
        month = int(match.group(1))
        day = int(match.group(2))
        year = base_date.year
        # 如果月份大于当前月份，可能是去年
        if month > base_date.month:
            year -= 1
        try:
            target_date = datetime(year, month, day)
            return target_date.strftime("%Y-%m-%d")
        except ValueError:
            pass
    
    # 检查 "YYYY-MM-DD" 或 "YYYY/MM/DD" 格式
    match = re.search(r'(\d{4})[-/](\d{1,2})[-/](\d{1,2})', text)
    if match:
        year = int(match.group(1))
        month = int(match.group(2))
        day = int(match.group(3))
        try:
            target_date = datetime(year, month, day)
            return target_date.strftime("%Y-%m-%d")
        except ValueError:
            pass
    
    return None


def get_today() -> str:
    """
    获取今天的日期
    
    @return 今天的日期字符串 (YYYY-MM-DD)
    """
    return datetime.now().strftime("%Y-%m-%d")

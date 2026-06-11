# -*- coding: utf-8 -*-
"""
通用工具函数。
"""
import os
import json
import time
from datetime import datetime, timedelta
from functools import wraps


def retry(max_attempts=3, delay=1, backoff=2):
    """重试装饰器"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            _delay = delay
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_attempts - 1:
                        raise
                    print(f"Retry {attempt + 1}/{max_attempts} after error: {e}")
                    time.sleep(_delay)
                    _delay *= backoff
            return None
        return wrapper
    return decorator


def load_json(filepath):
    """安全加载 JSON 文件"""
    if not os.path.exists(filepath):
        return {}
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(filepath, data):
    """安全保存 JSON 文件"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def format_timedelta(td):
    """格式化 timedelta 为可读字符串"""
    total_seconds = int(td.total_seconds())
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    if hours:
        return f"{hours}h{minutes}m{seconds}s"
    if minutes:
        return f"{minutes}m{seconds}s"
    return f"{seconds}s"


def get_partition_range(start_date, end_date, fmt="dt=%Y-%m-%d"):
    """生成分区日期范围列表"""
    result = []
    current = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    while current <= end:
        result.append(current.strftime(fmt))
        current += timedelta(days=1)
    return result


def compare_dicts(d1, d2, ignore_keys=None):
    """比较两个字典，返回差异列表"""
    ignore_keys = ignore_keys or []
    diffs = []
    all_keys = set(d1.keys()) | set(d2.keys())
    for key in sorted(all_keys):
        if key in ignore_keys:
            continue
        v1 = d1.get(key)
        v2 = d2.get(key)
        if v1 != v2:
            diffs.append({"key": key, "left": v1, "right": v2})
    return diffs

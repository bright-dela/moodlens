from datetime import datetime, timedelta
from django.utils import timezone


def get_date_range(days):
    end_date = timezone.now()
    start_date = end_date - timedelta(days=days - 1)
    return start_date, end_date


def format_datetime(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def parse_datetime(dt_str):
    return datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")

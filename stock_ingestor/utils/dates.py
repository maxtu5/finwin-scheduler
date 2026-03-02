import datetime
from config import HOLIDAYS

def should_run_today():
    today = datetime.date.today()
    if today.weekday() in [5, 6]:  # Saturday or Sunday
        return False
    if today.isoformat() in HOLIDAYS:
        return False
    return True

def business_days_between(date1, date2):
    delta = date2 - date1
    business_days = 0
    for i in range(delta.days + 1):
        day = date1 + datetime.timedelta(days=i)
        if day.weekday() < 5 and day.isoformat() not in HOLIDAYS:
            business_days += 1
    return business_days

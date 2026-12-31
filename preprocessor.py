import re
import pandas as pd

def preprocessor(data):

    # Supports Android and iPhone exports, 24-hour and 12-hour times
    data = data.replace('\u200e', '').replace('\u200f', '')

    pattern = re.compile(
        r'^\[?(\d{1,2})[/.-](\d{1,2})[/.-](\d{2,4}),? '
        r'(\d{1,2}):(\d{2})(?::\d{2})?(?:\s?([APap])\.?\s?[Mm]\.?)?'
        r'(?:\]| -) (.*?): (.*)',
        re.MULTILINE
    )
    matches = pattern.findall(data)

    # Day/month/year by default; month/day/year if the second number goes above 12
    month_first = any(int(m[1]) > 12 for m in matches)

    df_list = []

    for first, second, year, hour, minute, ampm, user, message in matches:
        day, month = (second, first) if month_first else (first, second)
        hour = int(hour)
        if ampm:
            hour = hour % 12 + (12 if ampm.lower() == 'p' else 0)
        if len(year) == 2:
            year = '20' + year

        try:
            message_date = pd.Timestamp(int(year), int(month), int(day), hour, int(minute))
        except ValueError:
            continue

        df_list.append({
            'message_date': message_date,
            'user': user.strip(),
            'message': message.strip()
        })

    df = pd.DataFrame(df_list)

    if df.empty:
        return df

    # Date columns
    df['only_date'] = df['message_date'].dt.date
    df['year'] = df['message_date'].dt.year
    df['month'] = df['message_date'].dt.month_name()
    df['month_num'] = df['message_date'].dt.month
    df['day'] = df['message_date'].dt.day
    df['day_name'] = df['message_date'].dt.day_name()
    df['hour'] = df['message_date'].dt.hour
    df['minute'] = df['message_date'].dt.minute

    period = []
    for hour in df['hour']:
        if hour == 23:
            period.append(str(hour) + "-" + str('00'))
        elif hour == 0:
            period.append(str('00') + "-" + str(hour + 1))
        else:
            period.append(str(hour) + "-" + str(hour + 1))

    df['period'] = period

    return df

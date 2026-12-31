import re
import pandas as pd

def preprocessor(data):

    # Supports 24-hour and 12-hour (am/pm) times, and 2 or 4 digit years
    pattern = re.compile(
        r'^(\d{1,2}/\d{1,2}/\d{2,4}), (\d{1,2}:\d{2})(?:\s?([APap])\.?[Mm]\.?)? - (.*?): (.*)',
        re.MULTILINE
    )
    matches = pattern.findall(data)

    df_list = []

    for date, time, ampm, user, message in matches:
        year_format = '%Y' if len(date.split('/')[-1]) == 4 else '%y'
        value = f'{date}, {time}'
        date_format = f'%d/%m/{year_format}, %H:%M'

        if ampm:
            value = f'{value} {ampm.upper()}M'
            date_format = f'%d/%m/{year_format}, %I:%M %p'

        message_date = pd.to_datetime(value, format=date_format, errors='coerce')
        if pd.isna(message_date):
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

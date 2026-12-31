from urlextract import URLExtract
from wordcloud import WordCloud
import pandas as pd
from collections import Counter
import re
import emoji

extract = URLExtract()

# ================= REMOVE WHATSAPP PLACEHOLDERS =================
MEDIA = re.compile(
    r'<[^<>\n]*omitted>|^(?:image|video|audio|sticker|gif|document|contact card) omitted$',
    re.IGNORECASE
)
TAGS = re.compile(r'\[forwarded\]|<this message was edited>', re.IGNORECASE)
DELETED = re.compile(r'^(?:this message was deleted|you deleted this message)\.?$', re.IGNORECASE)


def clean_message(message):
    text = TAGS.sub(' ', MEDIA.sub(' ', str(message).strip())).strip()
    return '' if DELETED.match(text) else text

# ================= FETCH STATS =================
def fetch_stats(selected_user, df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    num_message = df.shape[0]

    words = []
    for message in df['message']:
        words.extend(clean_message(message).split())

    num_media_messages = int(df['message'].apply(lambda m: bool(MEDIA.search(str(m)))).sum())

    links = []
    for message in df['message']:
        links.extend(extract.find_urls(str(message)))

    return num_message, len(words), num_media_messages, len(links)


# ================= MOST BUSY USERS =================
def most_busy_users(df):

    x = df['user'].value_counts().head()

    df_percent = round(
        (df['user'].value_counts() / df.shape[0]) * 100, 2
    ).reset_index().rename(columns={'index': 'name', 'user': 'percent'})

    return x, df_percent


# ================= WORDCLOUD =================
def create_wordcloud(selected_user, df):

    f = open('stop_hinglish.txt', 'r')
    stop_words = set(f.read().split())

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[df['message'] != '<Media omitted>']

    words = []

    for message in temp['message']:
        for word in clean_message(message).lower().split():
            if word not in stop_words:
                words.append(word)

    if len(words) == 0:
        return None  # important

    text = " ".join(words)

    wc = WordCloud(
        width=500,
        height=500,
        min_font_size=10,
        background_color='white'
    )

    df_wc = wc.generate(text)

    return df_wc


    def remove_stop_words(message):
        y = []
        for word in str(message).lower().split():
            if word not in stop_words:
                y.append(word)
        return " ".join(y)

    temp['message'] = temp['message'].apply(remove_stop_words)

    wc = WordCloud(
        width=500,
        height=500,
        min_font_size=10,
        background_color='white'
    )

    df_wc = wc.generate(temp['message'].str.cat(sep=" "))

    return df_wc


# ================= MOST COMMON WORDS =================
def most_common_words(selected_user, df):

    f = open('stop_hinglish.txt', 'r')
    stop_words = set(f.read().split())

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[df['message'] != '<Media omitted>']

    words = []

    for message in temp['message']:
        for word in clean_message(message).lower().split():
            if word not in stop_words:
                words.append(word)

    if len(words) == 0:
        return pd.DataFrame(columns=['word', 'count'])

    most_common = Counter(words).most_common(20)
    most_common_df = pd.DataFrame(most_common, columns=['word', 'count'])

    return most_common_df


# ================= EMOJI =================
def emoji_helper(selected_user, df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    emojis = []

    for message in df['message']:
        emojis.extend([c for c in str(message) if c in emoji.EMOJI_DATA])

    if len(emojis) == 0:
        return pd.DataFrame(columns=['emoji', 'count'])

    emoji_counts = Counter(emojis).most_common()
    emoji_df = pd.DataFrame(emoji_counts, columns=['emoji', 'count'])

    return emoji_df



def monthly_timeline(selected_user, df):

    timeline = df.groupby(['year', 'month_num', 'month']).count()['message'].reset_index()
    timeline['time'] = timeline['month'] + "-" + timeline['year'].astype(str)
    timeline.rename(columns={'message': 'num_messages'}, inplace=True)

    return timeline


def daily_timeline(selected_user, df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    daily_timeline = df.groupby('only_date').count()['message'].reset_index()
    daily_timeline.rename(columns={'message': 'num_messages'}, inplace=True)

    return daily_timeline


def week_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    return df['day_name'].value_counts()


def month_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    return df['month'].value_counts()


def activity_heatmap(selected_user, df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    user_heatmap = df.pivot_table(
        index='day_name',
        columns='period',
        values='message',
        aggfunc='count'
    ).fillna(0)

    return user_heatmap

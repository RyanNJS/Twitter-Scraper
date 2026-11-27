import tweepy
import datetime
from datetime import timedelta
import time
import pandas as pd
from requests_oauthlib import OAuth1Session
import snscrape.modules.twitter as sntwitter

consumer_key = "hidden"
consumer_secret = "hidden"
access_token =  "hidden"
access_token_secret = "hidden"
bearer_token = "hidden"



# If the authentication was successful, this should print the
# screen name / username of the account
# print(api.verify_credentials().screen_name)

client_app = tweepy.Client(bearer_token=bearer_token)

client_user = tweepy.Client(consumer_key=consumer_key, consumer_secret=consumer_secret, access_token=access_token, access_token_secret=access_token_secret)

# user_id = 1388497276453142533
tweet_fields = ["text","author_id","created_at","lang","public_metrics"]
user_fields = ["username"]


# By default, only the ID and text fields of each Tweet will be returned
# Additional fields can be retrieved using the tweet_fields parameter
def get_tweets():
    posts_dict = {"Post Text": [], "Retweet Count": [], "Reply Count": [], "Like Count": [], "Quote Count": [], "Link": [], "Date": []}

    post_count = 1
    # date_time_str = '04/07/22 00:00:00'
    # date_time_obj = datetime.strptime(date_time_str, '%d/%m/%y %H:%M:%S')

    response = client_app.search_recent_tweets(query='singapore education system since:2022-01-01 until:2022-07-09', max_results=30, tweet_fields=tweet_fields, user_fields=user_fields)
    tweets = response.data
    for tweet in tweets:
        if tweet["lang"] == 'en':
            if 'RT @' in tweet['text']:
                pass
            else:
                print('Tweet ' + str(post_count) + ':', tweet["text"])
                author_id = tweet["author_id"]
                user_posted = client_app.get_user(id=author_id)
                user_info = user_posted.data
                print('Posted by: @' + str(user_info['username']))

                # print('Time created:', tweet["created_at"])
                str_time = datetime.datetime.strftime(tweet['created_at'], '%b %d %Y')
                # print('Time created:', str_time)

                # print(tweet['public_metrics'])

                print('----------------')
                posts_dict['Post Text'].append(tweet['text'])
                posts_dict['Retweet Count'].append(tweet['public_metrics']['retweet_count'])
                posts_dict['Reply Count'].append(tweet['public_metrics']['reply_count'])
                posts_dict['Like Count'].append(tweet['public_metrics']['like_count'])
                posts_dict['Quote Count'].append(tweet['public_metrics']['quote_count'])
                posts_dict['Link'].append('https://twitter.com/twitter/statuses/' + str(tweet['id']))
                posts_dict['Date'].append(str_time)

                post_count += 1
                time.sleep(1)

    post_df = pd.DataFrame(posts_dict)

    with pd.ExcelWriter('temp_data.xlsx', mode='a', engine='openpyxl', if_sheet_exists='replace') as writer:
        post_df.to_excel(writer, sheet_name='TempData')

# get_tweets()

# quote_tweets_list = client_app.get_quote_tweets(1542936954831917056, max_results=10, tweet_fields=tweet_fields, user_fields=user_fields)
# quote_tweet = quote_tweets_list.data
# print(quote_tweet[0])

def elevated_tweepy():
    twitter = OAuth1Session(consumer_key,
                            client_secret=consumer_secret,
                            resource_owner_key=access_token,
                            resource_owner_secret=access_token_secret)
    auth = tweepy.OAuth1UserHandler(consumer_key, consumer_secret)
    auth.set_access_token(access_token, access_token_secret)
    stream = tweepy.Stream(consumer_key, consumer_secret, access_token, access_token_secret)
    twitter_api = tweepy.API(auth=auth)
    # setting datetime
    today = datetime.datetime.now()
    today = today.replace(hour=23, minute=59, second=59, microsecond=999999) # set from the beggining of the day
    time_to_the_past = 14 # 1 because we want 1 day before today
    yesterday = today - datetime.timedelta(time_to_the_past)

    # Collecting tweets
    count = 10 # Set the number of tweets to retrieve
    next_day = yesterday + datetime.timedelta(time_to_the_past) # equivalent to today
    # tweets = tweepy.Cursor(tweepy.API.search_tweets,
    #                                q="singapore education system",
    #                                lang="en",
    #                                tweet_mode='extended',
    #                                until = next_day.date() # format YYYY-MM-DD in datetime. Not string. Twitter only extract tweets before that date
    #                                ).items(count)
    tweets = tweepy.API.search_tweets(q='singapore education system', lang='en', result_type='mixed', until='2022-07-04', self=twitter_api)
    # Extracting desired information from each tweet
    tweets_list = []
    for tweet in tweets:
        # # Filtering by date
        # if yesterday.date() == tweet.created_at.date(): # here we take only tweets from the same date as yesterday in format YYYY-MM-DD
        # Accessing to full_text is different between RT and normal tweet
        if 'retweeted_status' in tweet._json:  # if it is a RT take full_text
            full_text = tweet._json['retweeted_status']['full_text']
        else:  # if it is a normal tweet take the full_text
            full_text = tweet.full_text

            tweets_list.append([tweet.user.screen_name, tweet.id, full_text, tweet.user.verified, str(tweet.created_at.date()), tweet.user.location, tweet.user.url, tweet.entities])

    print(tweets_list)

# elevated_tweepy()

# Creating list to append tweet data to
tweets_list2 = []
count = 0
# Using TwitterSearchScraper to scrape data and append tweets to list
for i, tweet in enumerate(sntwitter.TwitterSearchScraper('singapore education system since:2019-01-01 until:2021-11-09').get_items()):
    if i > 150:
        break

    str_time = datetime.datetime.strftime(tweet.date, '%b %d %Y')
    tweet_link = 'https://twitter.com/twitter/statuses/' + str(tweet.id)
    tweets_list2.append([tweet.content, tweet.retweetCount, tweet.replyCount, tweet.likeCount, tweet.quoteCount, tweet_link, str_time])

# Creating a dataframe from the tweets list above
tweets_df2 = pd.DataFrame(tweets_list2, columns=['Post Text', 'Retweet Count', 'Reply Count', 'Like Count', 'Quote Count', 'Link', 'Date'])

with pd.ExcelWriter('temp_data.xlsx', mode='a', engine='openpyxl', if_sheet_exists='replace') as writer:
    tweets_df2.to_excel(writer, sheet_name='TempData')


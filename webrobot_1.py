import requests
import csv
from lxml import html

MOVIE_LIST_FILE = 'csv_data/movie_list.csv'
TMDB_BASE_URL = 'https://www.themoviedb.org'
TMDB_TOP_URL = 'https://www.themoviedb.org/movie/top-rated'

def get_movie_info(movie_url):
    """
    get movie info
    :param movie_url:
    :return:
    """
    # send request
    response = requests.get(movie_url,timeout=60)
    # parse data
    document = html.fromstring(response.text)

    movie_names = document.xpath('//*[@id="original_header"]/div[2]/section/div[1]/h2/a/text()') #movie name
    movie_years = document.xpath('//*[@id="original_header"]/div[2]/section/div[1]/h2/span/text()')  # movie years
    movie_dates = document.xpath('//*[@id="original_header"]/div[2]/section/div[1]/h2/span[2]/text()') # movie dates
    movie_tags = document.xpath('//*[@id="original_header"]/div[2]/section/div[1]/div/span[3]/a/text()')
    movie_cost_times = document.xpath('//*[@id="original_header"]/div[2]/section/div[1]/div/span[4]/text()')
    movie_scores = document.xpath('//*[@id="consensus_pill"]/div/div[1]/@data-percent')
    movie_languages = document.xpath('//*[@id="media_v4"]/div/div/div[2]/div/section/div[1]/div/section[1]/p[2]/text()')
    movie_directors = document.xpath('//*[@id="original_header"]/div[2]/section/div[3]/ol/li[1]/p[1]/a/text()')
    movie_authors = document.xpath('//*[@id="original_header"]/div[2]/section/div[3]/ol/li[2]/p[1]/a/text()')
    movie_slogans = document.xpath('//*[@id="original_header"]/div[2]/section/div[3]/h3[1]/text()')
    movie_description = document.xpath('//*[@id="original_header"]/div[2]/section/div[3]/div/p/text()')

    movie_info = {
        'title': movie_names[0].strip() if movie_names else '',
        'year': movie_years[0].strip() if movie_years else '',
        'date': movie_dates[0].strip() if movie_dates else '',
        'tags': ','.join(movie_tags) if movie_tags else '',
        'cost_time': movie_cost_times[0].strip() if movie_cost_times else '',
        'score': movie_scores[0].strip() if movie_scores else '',
        'language': movie_languages[0].strip() if movie_languages else '',
        'director': ','.join(movie_directors) if movie_directors else '',
        'author': ','.join(movie_authors) if movie_authors else '',
        'slogan': movie_slogans[0].strip() if movie_slogans else '',
        'description': movie_description[0].strip() if movie_description else ''
    }

    return movie_info


def save_all_movies(all_movies):
    """
    save all movies
    :param movies:
    :return:
    """
    with open(MOVIE_LIST_FILE, 'w', encoding='utf-8') as f:
        writer = csv.DictWriter(f,fieldnames=['title', 'year', 'date', 'tags', 'cost_time', 'score', 'language', 'director', 'author', 'slogan', 'description'])
        writer.writeheader()
        writer.writerows(all_movies)


def main():
    # 1.send request, get data
    response = requests.get(TMDB_TOP_URL,timeout=60)

    # 2.parse data
    document = html.fromstring(response.text)
    movie_list = document.xpath('//*[@id="page_1"]/div[@class="card style_1"]')

    # 3.traverse list
    all_movies = []
    for movie in movie_list:
        movie_urls = movie.xpath('./div/div/a/@href')
        if movie_urls:
            movie_info_url = TMDB_BASE_URL + movie_urls[0]
            # get movie info
            movie_info = get_movie_info(movie_info_url)
            all_movies.append(movie_info)


    # 4.save data
    save_all_movies(all_movies)

if __name__ == '__main__':
    main()
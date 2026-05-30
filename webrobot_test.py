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
    try:
        # send request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        response = requests.get(movie_url, headers=headers, timeout=60)
        response.raise_for_status()

        # parse data
        document = html.fromstring(response.text)

        # 保存HTML用于调试
        with open('debug_movie.html', 'w', encoding='utf-8') as f:
            f.write(response.text)
        print(f"          [调试] 已保存页面到 debug_movie.html")

        # 使用更通用的XPath选择器
        movie_names = document.xpath(
            '//h2[contains(@class, "title")]//a/text() | //div[contains(@class, "title")]//h2//text() | //h1[contains(@class, "title")]/text()')
        movie_years = document.xpath(
            '//span[contains(@class, "release")]/text() | //span[contains(text(), "(")]/text()')
        movie_dates = document.xpath('//time/@datetime | //span[contains(@class, "date")]/text()')
        movie_tags = document.xpath(
            '//div[contains(@class, "genre")]//a/text() | //span[contains(@class, "genre")]//a/text() | //a[contains(@href, "/genre/")]/text()')
        movie_cost_times = document.xpath(
            '//span[contains(@class, "runtime")]/text() | //time[contains(@class, "runtime")]/text() | //span[contains(text(), "min")]/text()')
        movie_scores = document.xpath(
            '//*[@data-percent]/@data-percent | //div[contains(@class, "score")]//text() | //span[contains(@class, "percentage")]/text()')
        movie_languages = document.xpath(
            '//section[contains(@class, "language")]//text() | //p[contains(@class, "language")]//text()')
        movie_directors = document.xpath(
            '//section[contains(@class, "crew")]//li[contains(.,"Director")]//a/text() | //ol[contains(@class, "people")]//li[1]//a/text()')
        movie_authors = document.xpath(
            '//section[contains(@class, "crew")]//li[contains(.,"Writer")]//a/text() | //section[contains(@class, "crew")]//li[contains(.,"Author")]//a/text() | //ol[contains(@class, "people")]//li[2]//a/text()')
        movie_slogans = document.xpath(
            '//h3[contains(@class, "tagline")]/text() | //p[contains(@class, "tagline")]/text()')
        movie_description = document.xpath(
            '//section[contains(@class, "overview")]//p/text() | //div[contains(@class, "overview")]//p/text()')

        movie_info = {
            'title': movie_names[0].strip() if movie_names else '',
            'year': movie_years[0].strip() if movie_years else '',
            'date': movie_dates[0].strip() if movie_dates else '',
            'tags': ','.join([tag.strip() for tag in movie_tags]) if movie_tags else '',
            'cost_time': movie_cost_times[0].strip() if movie_cost_times else '',
            'score': movie_scores[0].strip() if movie_scores else '',
            'language': movie_languages[0].strip() if movie_languages else '',
            'director': ','.join([d.strip() for d in movie_directors]) if movie_directors else '',
            'author': ','.join([a.strip() for a in movie_authors]) if movie_authors else '',
            'slogan': movie_slogans[0].strip() if movie_slogans else '',
            'description': movie_description[0].strip() if movie_description else ''
        }

        return movie_info
    except Exception as e:
        print(f"获取电影信息时出错: {e}")
        import traceback
        traceback.print_exc()
        return None


def save_all_movies(all_movies):
    """
    save all movies
    :param movies:
    :return:
    """
    if not all_movies:
        print("警告: 没有数据可保存！")
        return

    with open(MOVIE_LIST_FILE, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['title', 'year', 'date', 'tags', 'cost_time', 'score', 'language',
                                               'director', 'author', 'slogan', 'description'])
        writer.writeheader()
        writer.writerows(all_movies)

    print(f"✓ 成功保存 {len(all_movies)} 部电影到 {MOVIE_LIST_FILE}")


def main():
    print("=" * 60)
    print("开始爬取 TMDB 电影数据...")
    print("=" * 60)

    # 1.send request, get data
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

    print(f"\n[1] 正在访问: {TMDB_TOP_URL}")
    response = requests.get(TMDB_TOP_URL, headers=headers, timeout=60)
    print(f"    响应状态码: {response.status_code}")

    # 2.parse data
    print("\n[2] 正在解析页面...")
    document = html.fromstring(response.text)

    # 查找所有包含/movie/且后面跟着数字的链接（真正的电影详情页）
    movie_links = document.xpath('//a[contains(@href, "/movie/") and re:test(@href, "/movie/\\d+-")]')

    # 如果上面的正则不行，用这个简单的方法
    if not movie_links:
        all_links = document.xpath('//a[contains(@href, "/movie/")]/@href')
        # 过滤出真正的电影链接（包含数字ID）
        movie_links = []
        seen = set()
        for link in all_links:
            # 检查是否是真正的电影详情页（格式: /movie/123-movie-name）
            if '/movie/' in link and any(c.isdigit() for c in link.split('/movie/')[-1]):
                if link not in seen:
                    seen.add(link)
                    movie_links.append(document.xpath(f'//a[@href="{link}"]')[0])

    print(f"    找到 {len(movie_links)} 个电影链接")

    if not movie_links:
        print("\n✗ 未找到任何电影链接")
        return

    # 3.traverse list
    print("\n[3] 开始提取电影信息...")
    all_movies = []
    for idx, link in enumerate(movie_links[:5], 1):
        try:
            href = link.get('href')
            if href and '/movie/' in href:
                # 构建完整URL
                if href.startswith('/'):
                    movie_info_url = TMDB_BASE_URL + href
                else:
                    movie_info_url = href

                print(f"    [{idx}/5] 正在获取: {movie_info_url}")

                movie_info = get_movie_info(movie_info_url)
                if movie_info and movie_info['title']:
                    all_movies.append(movie_info)
                    print(f"          ✓ {movie_info['title']}")
                else:
                    print(f"          ✗ 未能获取有效信息")
                    # 打印一些调试信息
                    print(f"          [调试] title为空，请检查 debug_movie.html")
        except Exception as e:
            print(f"    [{idx}/5] 处理出错: {e}")
            import traceback
            traceback.print_exc()
            continue

    # 4.save data
    print("\n[4] 保存数据...")
    save_all_movies(all_movies)

    print("\n" + "=" * 60)
    if all_movies:
        print(f"完成! 共保存 {len(all_movies)} 部电影")
    else:
        print("完成! 但未能获取任何电影数据")
        print("建议: 查看 debug_movie.html 文件分析页面结构")
    print("=" * 60)


if __name__ == '__main__':
    main()

import re
import datetime
from collections import Counter
from functools import cache
from bs4 import BeautifulSoup
import requests




def _read_csv(path, n=1000):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            next(f)
            return [line.strip() for i, line in enumerate(f) if i < n]
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {path}")
    except Exception as e:
        raise ValueError(f"Error reading {path}: {e}")


def _variance(values):
    mean = sum(values) / len(values)
    return round(sum((v - mean) ** 2 for v in values) / len(values), 2)


def _metric_value(values, metric):
    if metric == 'average':
        return round(sum(values) / len(values), 2)
    s = sorted(values)
    mid = len(s) // 2
    return round((s[mid-1] + s[mid]) / 2, 2) if len(s) % 2 == 0 else round(s[mid], 2)


def _top_dict(d, n, reverse=True):
    return dict(sorted(d.items(), key=lambda x: x[1], reverse=reverse)[:n])


def _load_movie_titles(movies_path, n=1000):
    """Returns dict {movieId(str): title(str)} from movies.csv."""
    titles = {}
    try:
        for line in _read_csv(movies_path, n):
            if '"' in line:
                m = re.match(r'(\d+),"(.+)",(.+)', line)
                if m:
                    mid, title = m.group(1), m.group(2)
                    titles[mid] = re.sub(r'\s*\(\d{4}\)\s*$', '', title).strip()
            else:
                parts = line.split(',')
                if len(parts) >= 3:
                    mid = parts[0]
                    title = re.sub(r'\s*\(\d{4}\)\s*$', '', parts[1]).strip()
                    titles[mid] = title
    except Exception:
        pass
    return titles



class Movies:
    def __init__(self, path_to_the_file):
        self.path_to_the_file = path_to_the_file
        self._data = _read_csv(self.path_to_the_file)

    def dist_by_release(self):
        """Returns dict {year(int): count(int)}, sorted by count descending."""
        years = [int(m.group(1)) for l in self._data
                 if (m := re.search(r'\((\d{4})\)', l))]
        return _top_dict(Counter(years), len(set(years)))

    def dist_by_genres(self):
        """Returns dict {genre(str): count(int)}, sorted by count descending."""
        genres = [g.strip() for l in self._data
                  for g in l.split(',')[-1].split('|') if g.strip()]
        return _top_dict(Counter(genres), len(set(genres)))

    def most_genres(self, n):
        """Returns dict {title(str): genre_count(int)} top-n, sorted descending."""
        result = {}
        for line in self._data:
            if '"' in line:
                m = re.match(r'\d+,"(.+)",(.+)', line)
                if not m:
                    continue
                title, genres = m.group(1), m.group(2)
            else:
                parts = line.split(',')
                if len(parts) < 3:
                    continue
                title, genres = parts[1], parts[-1]
            title = re.sub(r'\s*\(\d{4}\)\s*$', '', title).strip()
            result[title] = len(genres.split('|'))
        return _top_dict(result, n)




class _MoviesInner:
    def __init__(self, ratings_instance):
        self._r = ratings_instance

    def _rows(self):
        return self._r._data

    def _movie_title(self, mid):
        return self._r._titles.get(mid, mid)

    def dist_by_year(self):
        """Returns dict {year(int): count(int)}, sorted by year ascending."""
        years = [datetime.datetime.fromtimestamp(r['ts']).year for r in self._rows()]
        return dict(sorted(Counter(years).items()))

    def dist_by_rating(self):
        """Returns dict {rating(str): count(int)}, sorted by rating ascending."""
        return dict(sorted(Counter(str(r['rating']) for r in self._rows()).items()))

    def top_by_num_of_ratings(self, n):
        """Returns dict {title(str): count(int)} top-n, sorted descending."""
        counts = Counter(r['mid'] for r in self._rows())
        return {self._movie_title(mid): cnt
                for mid, cnt in counts.most_common(n)}

    def top_by_ratings(self, n, metric='average'):
        """Returns dict {title(str): value(float)} top-n, sorted descending."""
        d = {}
        for r in self._rows():
            d.setdefault(r['mid'], []).append(r['rating'])
        titled = {self._movie_title(k): _metric_value(v, metric)
                  for k, v in d.items()}
        return _top_dict(titled, n)

    def top_controversial(self, n):
        """Returns dict {title(str): variance(float)} top-n, sorted descending."""
        d = {}
        for r in self._rows():
            d.setdefault(r['mid'], []).append(r['rating'])
        titled = {self._movie_title(k): _variance(v) for k, v in d.items()}
        return _top_dict(titled, n)


class _UsersInner(_MoviesInner):
    """Inherits from _MoviesInner — users analysis of ratings."""

    def userId_by_rating(self):
        """Returns dict {userId(str): count(int)}, sorted by userId ascending."""
        return dict(sorted(Counter(r['uid'] for r in self._rows()).items(),
                           key=lambda x: int(x[0])))

    def userId_by_ratings(self, metric='average'):
        """Returns dict {userId(str): value(float)}, sorted by value descending."""
        d = {}
        for r in self._rows():
            d.setdefault(r['uid'], []).append(r['rating'])
        return _top_dict({k: _metric_value(v, metric) for k, v in d.items()},
                         len(d))

    def userId_by_controversial(self, n):
        """Returns dict {userId(str): variance(float)} top-n, sorted descending."""
        d = {}
        for r in self._rows():
            d.setdefault(r['uid'], []).append(r['rating'])
        return _top_dict({k: _variance(v) for k, v in d.items()}, n)



class Ratings:
    def __init__(self, path_to_the_file, movies_path=None):
        self.path_to_the_file = path_to_the_file
        self._data = self._load()
        self._titles = _load_movie_titles(movies_path) if movies_path else {}

    def _load(self):
        rows = []
        for line in _read_csv(self.path_to_the_file):
            try:
                uid, mid, rating, ts = line.split(',')
                rows.append({'uid': uid, 'mid': mid,
                             'rating': float(rating), 'ts': int(ts)})
            except Exception:
                continue
        return rows

    def Movies(self):
        return _MoviesInner(self)

    def Users(self):
        return _UsersInner(self)


    def __init__(self, path_to_the_file):
        self.path_to_the_file = path_to_the_file
        self._data = self._load()

    def _load(self):
        tags = []
        for line in _read_csv(self.path_to_the_file):
            try:
                parts = line.split(',')
                if len(parts) >= 3:
                    tags.append(parts[2].strip())
            except Exception:
                continue
        return tags

    def most_words(self, n):
        """Returns dict {tag(str): word_count(int)} top-n, sorted descending."""
        return _top_dict({t: len(t.split()) for t in set(self._data)}, n)

    def longest(self, n):
        """Returns dict {tag(str): char_count(int)} top-n, sorted descending."""
        return _top_dict({t: len(t) for t in set(self._data)}, n)

    def most_words_and_longest(self, n):
        """Returns sorted list of tags appearing in both most_words(n) and longest(n)."""
        return sorted(set(self.most_words(n)) & set(self.longest(n)))

    def most_popular(self, n):
        """Returns dict {tag(str): count(int)} top-n, sorted descending."""
        return dict(Counter(self._data).most_common(n))

    def tags_with(self, word):
        """Returns sorted list of unique tags containing the given word."""
        return sorted(t for t in set(self._data) if word in t)



class Links:
    def __init__(self, path_to_the_file, movies_path=None):
        self.path_to_the_file = path_to_the_file
        self._ids = self._load_ids()
        self._titles = _load_movie_titles(movies_path) if movies_path else {}
        self.data = []
        self._headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
                          'AppleWebKit/537.36 (KHTML, like Gecko) '
                          'Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }

    def _load_ids(self):
        """Loads and stores {movieId: imdbId} mapping from links.csv."""
        mapping = {}
        try:
            for line in _read_csv(self.path_to_the_file, 1000):
                parts = line.split(',')
                if len(parts) >= 2 and parts[1].strip():
                    mapping[parts[0].strip()] = parts[1].strip()
        except Exception:
            pass
        return mapping

    def get_movie_id(self):
        """Returns list of imdbIds (first 100 records)."""
        return list(self._ids.values())[:100]

    def _parse(self, imdb_id, html):
        """Parses IMDB page, returns [imdbId, title, director, budget, gross, runtime]."""
        try:
            soup = BeautifulSoup(html, 'lxml')

            def money(testid):
                li = soup.find('li', {'data-testid': testid})
                if not li:
                    return 0
                span = li.find('span', {'class': lambda x: x and
                               'ipc-metadata-list-item__list-content-item' in x})
                if not span:
                    return 0
                nums = re.findall(r'\d{1,3}(?:,\d{3})*', span.text)
                return int(''.join(nums).replace(',', '')) if nums else 0

            t = soup.find('span', {'data-testid': 'hero__primary-text'})
            title = t.text.strip() if t else 'Unknown'

            director = 'Unknown'
            d = soup.find('li', {'data-testid': 'title-pc-principal-credit'})
            if d:
                a = d.find('a', {'class': lambda x: x and
                            'ipc-metadata-list-item__list-content-item' in x})
                if a:
                    director = a.text.strip()

            budget = money('title-boxoffice-budget')
            gross  = money('title-boxoffice-cumulativeworldwidegross')

            runtime = 0
            r = soup.find('li', {'data-testid': 'title-techspec_runtime'})
            if r:
                sub = r.find('span', {'class': lambda x: x and 'subText' in x})
                if sub:
                    nums = re.findall(r'\d+', sub.text)
                    runtime = int(nums[0]) if nums else 0
                else:
                    ms = r.find('span', {'class': lambda x: x and
                                'ipc-metadata-list-item__list-content-item' in x})
                    if ms:
                        h = re.findall(r'(\d+)h', ms.text)
                        m = re.findall(r'(\d+)m', ms.text)
                        runtime = (int(h[0])*60 if h else 0) + (int(m[0]) if m else 0)

            return [imdb_id, title, director, budget, gross, runtime]
        except Exception:
            return [imdb_id, 'Unknown', 'Unknown', 0, 0, 0]

    @cache
    def get_imdb(self, list_of_movies):
        """
        Fetches IMDB data for given imdbIds (tuple).
        Returns list of lists: [imdbId(str), title(str), director(str),
                                 budget(int), gross(int), runtime(int)]
        Sorted by imdbId descending.
        """
        results = []
        for imdb_id in list_of_movies:
            try:
                r = requests.get(f'https://www.imdb.com/title/tt{imdb_id}/',
                                 headers=self._headers, timeout=10)
                if r.status_code == 200:
                    results.append(self._parse(imdb_id, r.text))
            except Exception:
                continue
        results.sort(key=lambda x: x[0], reverse=True)
        self.data = results
        return results

    def top_directors(self, n):
        """Returns dict {director(str): count(int)} top-n, sorted descending."""
        return dict(Counter(r[2] for r in self.data
                            if r[2] != 'Unknown').most_common(n))

    def most_expensive(self, n):
        """Returns dict {title(str): budget(int)} top-n, sorted descending."""
        return _top_dict({r[1]: r[3] for r in self.data}, n)

    def most_profitable(self, n):
        """Returns dict {title(str): profit(int)} top-n, sorted descending."""
        return _top_dict({r[1]: r[4] - r[3] for r in self.data}, n)

    def longest(self, n):
        """Returns dict {title(str): runtime(int)} top-n, sorted descending."""
        return _top_dict({r[1]: r[5] for r in self.data}, n)

    def top_cost_per_minute(self, n):
        """Returns dict {title(str): cost_per_min(float)} top-n, sorted descending."""
        return _top_dict({r[1]: round(r[3] / r[5], 2)
                          for r in self.data if r[5] > 0}, n)


if __name__ == '__main__':
    print("=== Movies ===")
    mov = Movies('ml-latest-small/movies.csv')
    print(mov.dist_by_release())
    print(mov.dist_by_genres())
    print(mov.most_genres(10))

    print("\n=== Ratings ===")
    rat = Ratings('ml-latest-small/ratings.csv',
                  movies_path='ml-latest-small/movies.csv')
    m, u = rat.Movies(), rat.Users()
    print(m.dist_by_year())
    print(m.dist_by_rating())
    print(m.top_by_num_of_ratings(5))
    print(m.top_by_ratings(5, metric='average'))
    print(m.top_controversial(5))
    print(u.userId_by_rating())
    print(u.userId_by_ratings('average'))
    print(u.userId_by_controversial(5))

    print("\n=== Tags ===")
    tags = Tags('ml-latest-small/tags.csv')
    print(tags.most_words(5))
    print(tags.longest(5))
    print(tags.most_words_and_longest(10))
    print(tags.most_popular(5))
    print(tags.tags_with('comedy'))

    print("\n=== Links ===")
    links = Links('ml-latest-small/links.csv',
                  movies_path='ml-latest-small/movies.csv')
    ids = links.get_movie_id()
    links.get_imdb(tuple(ids[:10]))
    print(links.top_directors(5))
    print(links.most_expensive(5))
    print(links.most_profitable(5))
    print(links.longest(5))
    print(links.top_cost_per_minute(5))
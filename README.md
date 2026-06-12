# MovieLens Analytics

Аналитический проект по исследованию данных киноплатформы MovieLens. Реализован в рамках буткемпа Школы 21 (Сбер) — групповой проект по направлению Data Science.

---

## О проекте

Проект включает разработку собственного Python-модуля с объектно-ориентированной архитектурой и аналитический отчёт в Jupyter Notebook. Данные — датасет [MovieLens Latest Small](https://grouplens.org/datasets/movielens/latest/) (первые 1000 записей каждого файла).

**Задачи проекта:**
- Построить модульную систему классов для работы с данными MovieLens
- Провести разведочный анализ данных (EDA) по фильмам, рейтингам, тегам и ссылкам
- Собрать дополнительные данные с IMDB через web scraping (BeautifulSoup + requests)
- Написать тесты с помощью PyTest
- Представить результаты в виде связного аналитического отчёта

---

## Структура репозитория

```
├── src/
│   ├── movielens_analysis.py     # Основной модуль с классами
│   ├── movielens_report.ipynb    # Аналитический отчёт
│   ├── class_test.py             # PyTest-тесты для всех классов
│   └── ml-latest-small/          # Датасет MovieLens
│       ├── movies.csv
│       ├── ratings.csv
│       ├── tags.csv
│       └── links.csv
├── code-samples/                 # Примеры кода от организаторов
└── README.md
```

---

## Архитектура модуля

Файл `movielens_analysis.py` содержит четыре основных класса и набор вспомогательных функций:

### `Movies`
Работа с каталогом фильмов (`movies.csv`).

| Метод | Описание |
|---|---|
| `dist_by_release()` | Распределение фильмов по году выхода |
| `dist_by_genres()` | Распределение по жанрам |
| `most_genres(n)` | Топ-N фильмов с наибольшим числом жанров |

### `Ratings`
Работа с оценками пользователей (`ratings.csv`). Содержит два вложенных класса — `Movies` и `Users`.

**`Ratings.Movies`:**

| Метод | Описание |
|---|---|
| `dist_by_year()` | Количество оценок по годам |
| `dist_by_rating()` | Распределение по значению рейтинга |
| `top_by_num_of_ratings(n)` | Топ-N фильмов по числу оценок |
| `top_by_ratings(n, metric)` | Топ-N по среднему или медианному рейтингу |
| `top_controversial(n)` | Топ-N фильмов с наибольшей дисперсией оценок |

**`Ratings.Users`:**

| Метод | Описание |
|---|---|
| `userId_by_rating()` | Пользователи, отсортированные по среднему рейтингу |
| `userId_by_ratings(metric)` | Пользователи по числу оценок |
| `userId_by_controversial(n)` | Пользователи с наиболее «спорными» оценками |

### `Tags`
Работа с пользовательскими тегами (`tags.csv`).

| Метод | Описание |
|---|---|
| `most_words(n)` | Теги с наибольшим числом слов |
| `longest(n)` | Самые длинные теги по числу символов |
| `most_words_and_longest(n)` | Пересечение двух предыдущих выборок |
| `most_popular(n)` | Самые часто используемые теги |
| `tags_with(word)` | Теги, содержащие заданное слово |

### `Links`
Обогащение данных через IMDB web scraping (`links.csv`).

| Метод | Описание |
|---|---|
| `get_movie_id()` | Список IMDB ID из датасета |
| `get_imdb(ids)` | Получение данных с IMDB: название, режиссёр, бюджет, сборы, хронометраж |
| `top_directors(n)` | Топ-N режиссёров по числу фильмов |
| `most_expensive(n)` | Самые дорогие фильмы по бюджету |
| `most_profitable(n)` | Самые прибыльные фильмы |
| `longest(n)` | Самые длинные фильмы |
| `top_cost_per_minute(n)` | Самые дорогостоящие фильмы в расчёте на минуту |

---

## Тестирование

Тесты написаны с использованием **PyTest** и расположены в `src/class_test.py`.

Покрытие:
- Корректность возвращаемых типов данных
- Типы элементов внутри коллекций
- Правильность сортировки результатов

Запуск тестов:

```bash
cd src
pytest class_test.py -v
```

---

## Запуск проекта

**Зависимости:**

```bash
pip install requests beautifulsoup4 lxml jupyter pytest
```

**Запуск отчёта:**

```bash
cd src
jupyter notebook movielens_report.ipynb
```

**Запуск модуля напрямую:**

```bash
cd src
python movielens_analysis.py
```

---

## Стек технологий

- **Python 3** — основной язык
- **Jupyter Notebook** — аналитический отчёт
- **BeautifulSoup4 + requests** — web scraping с IMDB
- **PyTest** — тестирование
- **collections, functools, re, datetime** — стандартная библиотека Python

---

## Датасет

Используется датасет **MovieLens Latest Small** от GroupLens Research.  
Содержит: ~9 700 фильмов, ~100 000 оценок, ~3 600 тегов от 610 пользователей.

> Ссылка для скачивания: https://grouplens.org/datasets/movielens/latest/

---
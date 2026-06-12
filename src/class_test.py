from movielens_analysis import Movies, Ratings, Tags, Links
import pytest

MOVIES_PATH  = 'ml-latest-small/movies.csv'
RATINGS_PATH = 'ml-latest-small/ratings.csv'
TAGS_PATH    = 'ml-latest-small/tags.csv'
LINKS_PATH   = 'ml-latest-small/links.csv'




class TestMovies:
    def setup_method(self):
        self.mov = Movies(MOVIES_PATH)

    def test_data_stored_in_field(self):
        """Data is loaded and stored in self._data at construction time."""
        assert hasattr(self.mov, '_data')
        assert isinstance(self.mov._data, list)
        assert len(self.mov._data) > 0

    def test_return_data_types(self):
        for result in [self.mov.dist_by_release(),
                       self.mov.dist_by_genres(),
                       self.mov.most_genres(10)]:
            assert isinstance(result, dict)

    def test_keys_data_types(self):
        release = self.mov.dist_by_release()
        for year in release.keys():
            assert isinstance(year, int)
            assert len(str(year)) == 4
        for result in [self.mov.dist_by_genres(), self.mov.most_genres(10)]:
            for key in result.keys():
                assert isinstance(key, str)

    def test_values_are_integers(self):
        for result in [self.mov.dist_by_release(),
                       self.mov.dist_by_genres(),
                       self.mov.most_genres(10)]:
            for value in result.values():
                assert isinstance(value, int)

    def test_sorted(self):
        for result in [self.mov.dist_by_release(),
                       self.mov.dist_by_genres(),
                       self.mov.most_genres(10)]:
            values = list(result.values())
            assert values == sorted(values, reverse=True)

    def test_wrong_file_raises_exception(self):
        with pytest.raises(Exception):
            Movies('nonexistent.csv').dist_by_release()



class TestRatings:
    def setup_method(self):
        rat = Ratings(RATINGS_PATH, movies_path=MOVIES_PATH)
        self.movie = rat.Movies()
        self.users = rat.Users()

    def test_data_stored_in_field(self):
        """Data is loaded and stored in self._data at construction time."""
        rat = Ratings(RATINGS_PATH)
        assert hasattr(rat, '_data')
        assert isinstance(rat._data, list)
        assert len(rat._data) > 0

    def test_users_inherits_movies(self):
        """Users class inherits from Movies inner class."""
        from movielens_analysis import _UsersInner, _MoviesInner
        assert issubclass(_UsersInner, _MoviesInner)

    def test_final(self):
        
        r1 = self.movie.dist_by_year()
        assert type(r1) == dict
        assert all(isinstance(k, int) for k in r1.keys())
        assert all(isinstance(v, int) for v in r1.values())
        assert list(r1.keys()) == sorted(r1.keys())

        
        r2 = self.movie.dist_by_rating()
        assert type(r2) == dict
        assert all(isinstance(k, str) for k in r2.keys())
        assert all(isinstance(v, int) for v in r2.values())
        assert list(r2.keys()) == sorted(r2.keys())

    
        r3 = self.movie.top_by_num_of_ratings(10)
        assert type(r3) == dict
        assert all(isinstance(k, str) for k in r3.keys())
        assert all(isinstance(v, int) for v in r3.values())
        assert list(r3.values()) == sorted(r3.values(), reverse=True)

        
        r4 = self.movie.top_by_ratings(10, metric='average')
        assert type(r4) == dict
        assert all(isinstance(k, str) for k in r4.keys())
        assert all(isinstance(v, float) for v in r4.values())
        assert list(r4.values()) == sorted(r4.values(), reverse=True)

     
        r4m = self.movie.top_by_ratings(10, metric='median')
        assert type(r4m) == dict
        assert all(isinstance(v, float) for v in r4m.values())

    
        r5 = self.movie.top_controversial(10)
        assert type(r5) == dict
        assert all(isinstance(k, str) for k in r5.keys())
        assert all(isinstance(v, float) for v in r5.values())
        assert list(r5.values()) == sorted(r5.values(), reverse=True)

       
        r6 = self.users.userId_by_rating()
        assert type(r6) == dict
        assert all(isinstance(k, str) for k in r6.keys())
        assert all(isinstance(v, int) for v in r6.values())
        assert [int(k) for k in r6.keys()] == sorted(int(k) for k in r6.keys())


        r7 = self.users.userId_by_controversial(10)
        assert type(r7) == dict
        assert all(isinstance(k, str) for k in r7.keys())
        assert all(isinstance(v, float) for v in r7.values())
        assert list(r7.values()) == sorted(r7.values(), reverse=True)

        
        r8 = self.users.userId_by_ratings('average')
        assert type(r8) == dict
        assert all(isinstance(k, str) for k in r8.keys())
        assert all(isinstance(v, float) for v in r8.values())
        assert list(r8.values()) == sorted(r8.values(), reverse=True)

    def test_wrong_file_raises_exception(self):
        with pytest.raises(Exception):
            Ratings('nonexistent.csv').Movies().dist_by_year()




class TestTags:
    def setup_method(self):
        self.tags = Tags(TAGS_PATH)

    def test_data_stored_in_field(self):
        """Data is loaded and stored in self._data at construction time."""
        assert hasattr(self.tags, '_data')
        assert isinstance(self.tags._data, list)
        assert len(self.tags._data) > 0

    def test_return_data_types(self):
        assert isinstance(self.tags.most_words(10), dict)
        assert isinstance(self.tags.longest(10), dict)
        assert isinstance(self.tags.most_words_and_longest(10), list)
        assert isinstance(self.tags.most_popular(10), dict)
        assert isinstance(self.tags.tags_with('comedy'), list)

    def test_keys_are_str(self):
        for result in [self.tags.most_words(10),
                       self.tags.longest(10),
                       self.tags.most_popular(10)]:
            for key in result.keys():
                assert isinstance(key, str)

    def test_values_are_number(self):
        for result in [self.tags.most_words(10),
                       self.tags.longest(10),
                       self.tags.most_popular(10)]:
            for value in result.values():
                assert isinstance(value, int)

    def test_elem_are_str(self):
        for result in [self.tags.most_words_and_longest(10),
                       self.tags.tags_with('comedy')]:
            for value in result:
                assert isinstance(value, str)

    def test_sorted(self):
        for result in [self.tags.most_words(10),
                       self.tags.longest(10),
                       self.tags.most_popular(10)]:
            values = list(result.values())
            assert values == sorted(values, reverse=True)
        result2 = self.tags.tags_with('comedy')
        assert result2 == sorted(result2)

    def test_wrong_file_raises_exception(self):
        with pytest.raises(Exception):
            Tags('nonexistent.csv').most_popular(10)




class TestLinks:
    def setup_method(self):
        self.obj = Links(LINKS_PATH, movies_path=MOVIES_PATH)
        ids = self.obj.get_movie_id()
        self.obj.get_imdb(tuple(ids))

    def test_data_stored_in_field(self):
        """IDs are loaded and stored in self._ids at construction time."""
        assert hasattr(self.obj, '_ids')
        assert isinstance(self.obj._ids, dict)
        assert len(self.obj._ids) > 0

    def test_type_dict(self):
        for result in [self.obj.top_directors(5),
                       self.obj.most_expensive(5),
                       self.obj.most_profitable(5),
                       self.obj.longest(5),
                       self.obj.top_cost_per_minute(5)]:
            assert type(result) == dict

    def test_type_list_of_lists(self):
        ids = self.obj.get_movie_id()
        results = self.obj.get_imdb(tuple(ids))
        assert type(results) == list
        for result in results[:10]:
            assert type(result) == list

    def test_list_elements_type(self):
        ids = self.obj.get_movie_id()
        results = self.obj.get_imdb(tuple(ids))
        for result in results[:10]:
            for elem in result[:3]:   
                assert type(elem) == str
            for elem in result[-3:]:  
                assert type(elem) == int

    def test_sorted_links(self):
        for my_dict in [self.obj.top_directors(5),
                        self.obj.most_expensive(5),
                        self.obj.most_profitable(5),
                        self.obj.longest(5),
                        self.obj.top_cost_per_minute(5)]:
            assert my_dict == dict(sorted(my_dict.items(),
                                          reverse=True, key=lambda x: x[1]))

    def test_wrong_file_raises_exception(self):
        with pytest.raises(Exception):
            Links('nonexistent.csv').get_movie_id()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
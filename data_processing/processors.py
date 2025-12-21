import pandas as pd
from multiprocessing import Pool, cpu_count
import modin.pandas as mpd


class SynchronousProcessor:

    def process(
        self,
        temperature_data: pd.DataFrame
    ) -> pd.DataFrame:
        df = temperature_data.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values(['city', 'timestamp']).reset_index(drop=True)
        df['moving_avg_30d'] = df.groupby('city')['temperature'].transform(
            lambda x: x.rolling(window=30, min_periods=1).mean()
        )
        season_stats = df.groupby(['city', 'season'])['temperature'].agg(['mean', 'std'])
        df = df.merge(
            season_stats.reset_index().rename(columns={'mean': 'season_mean', 'std': 'season_std'}),
            on=['city', 'season'],
            how='left'
        )
        lower_bound = df['season_mean'] - 2 * df['season_std']
        upper_bound = df['season_mean'] + 2 * df['season_std']
        df['is_anomaly'] = (
            (df['temperature'] < lower_bound) | 
            (df['temperature'] > upper_bound)
        ) & (df['season_std'] > 0)
        return df
    

class ParallelProcessor:

    def __init__(
        self,
        n_jobs: int = None
    ) -> None:
        self.n_jobs = n_jobs or cpu_count()
        print(f"ParallelProcessor initialized with {self.n_jobs} jobs.")

    @staticmethod
    def _process_city_group(city_data: pd.DataFrame) -> pd.DataFrame:
        city_data = city_data.copy()
        city_data['moving_avg_30d'] = city_data['temperature'].rolling(
            window=30, min_periods=1
        ).mean()
        season_mean = city_data.groupby('season')['temperature'].mean()
        season_std = city_data.groupby('season')['temperature'].std()
        city_data['season_mean'] = city_data['season'].map(season_mean)
        city_data['season_std'] = city_data['season'].map(season_std)
        lower_bound = city_data['season_mean'] - 2 * city_data['season_std']
        upper_bound = city_data['season_mean'] + 2 * city_data['season_std']
        city_data['is_anomaly'] = (
            (city_data['temperature'] < lower_bound) | 
            (city_data['temperature'] > upper_bound)
        ) & (city_data['season_std'] > 0)
        
        return city_data

    def process(self, temperature_data: pd.DataFrame) -> pd.DataFrame:
        df = temperature_data.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values(['city', 'timestamp']).reset_index(drop=True)
        city_groups = [group for _, group in df.groupby('city', sort=False)]
        with Pool(processes=self.n_jobs) as pool:
            processed_groups = pool.map(self._process_city_group, city_groups)
        result = pd.concat(processed_groups, ignore_index=True)
        result = result.sort_values(['city', 'timestamp']).reset_index(drop=True)
        return result


class ModinProcessor:

    def process(self, temperature_data: pd.DataFrame) -> pd.DataFrame:

        df = mpd.DataFrame(temperature_data)
        df['timestamp'] = mpd.to_datetime(df['timestamp'])
        df = df.sort_values(['city', 'timestamp']).reset_index(drop=True)
        df['moving_avg_30d'] = df.groupby('city')['temperature'].transform(
            lambda x: x.rolling(window=30, min_periods=1).mean()
        )
        season_stats = df.groupby(['city', 'season'])['temperature'].agg(['mean', 'std'])
        df = df.merge(
            season_stats.reset_index().rename(columns={'mean': 'season_mean', 'std': 'season_std'}),
            on=['city', 'season'],
            how='left'
        )
        lower_bound = df['season_mean'] - 2 * df['season_std']
        upper_bound = df['season_mean'] + 2 * df['season_std']
        df['is_anomaly'] = (
            (df['temperature'] < lower_bound) | 
            (df['temperature'] > upper_bound)
        ) & (df['season_std'] > 0)
        return df

from research.data_processing import compare_processors_speed
from research.requests_comparison import compare_requests_speed
from config import OWM_API_KEY


DATASET_PATH = 'datasets/temperature_data.csv'
BIG_DATASET_PATH = 'datasets/temperature_data_big.csv'


if __name__ == "__main__":
    print("Experiment 1: Comparing Request Methods Speed")
    print("-" * 50)
    print("Default Dataset:")
    compare_processors_speed(DATASET_PATH)
    print("-" * 50)
    print("Big Dataset:")
    compare_processors_speed(BIG_DATASET_PATH)
    print("-" * 50)
    print("Experiment 2: Comparing API Request Methods Speed")
    print("-" * 50)
    print("10 requests:")
    compare_requests_speed(OWM_API_KEY)
    print("-" * 50)
    print("100 requests:")
    compare_requests_speed(OWM_API_KEY, requests_count=100)
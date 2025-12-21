import pandas as pd
import time

from data_processing.processors import (
    SynchronousProcessor, 
    ParallelProcessor,
    ModinProcessor
)


def compare_processors_speed(
    data_path: str = 'datasets/temperature_data.csv'
) -> None:
    df = pd.read_csv(data_path)
    print("\n" + "=" * 70)
    print("Processor Speed Comparison")
    print("=" * 70)
    print(f"Dataset: {data_path}")
    print(f"Rows: {len(df)} | Cities: {df['city'].nunique()}")
    print()
    
    results = {}
    
    print("Running SynchronousProcessor...", end=" ")
    sync_processor = SynchronousProcessor()
    start = time.time()
    sync_processor.process(df)
    sync_time = (time.time() - start) * 1000
    results['Synchronous'] = sync_time
    print(f"✓")

    print("Running ParallelProcessor...", end=" ")
    parallel_processor = ParallelProcessor()
    start = time.time()
    parallel_processor.process(df)
    parallel_time = (time.time() - start) * 1000
    results['Parallel'] = parallel_time
    print(f"✓")

    print("Running ModinProcessor...", end=" ")
    try:
        modin_processor = ModinProcessor()
        start = time.time()
        modin_processor.process(df)
        modin_time = (time.time() - start) * 1000
        results['Modin'] = modin_time
        print(f"✓")
    except Exception as e:
        print(f"✗ ({str(e)})")
    
    print()
    print("Results")
    print("-" * 70)
    print(f"{'Processor':<20} {'Time (ms)':<15} {'Relative Speed':<15}")
    print("-" * 70)
    
    min_time = min(results.values())
    for processor, time_ms in sorted(results.items(), key=lambda x: x[1]):
        speedup = time_ms / min_time if min_time > 0 else 1.0
        marker = "🏆" if time_ms == min_time else "  "
        print(f"{processor:<20} {time_ms:<15.2f} {speedup:<15.2f}x {marker}")
    
    print("-" * 70)
    print()
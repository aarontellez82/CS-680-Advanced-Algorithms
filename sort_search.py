import csv
import pandas as pd
import heapq
import time


# Dataset files
dataset_files = [
    'Module 3-1 Activity Data Set-1.csv',
    'Module 3-1 Activity Data Set-2.csv',
    'Module 3-1 Activity Data Set-3.csv',
    'Module 3-1 Activity Data Set-4.csv',
    'Module 3-1 Activity Data Set-5.csv'
]

for file_path in dataset_files:
    print(f"\nPreview of {file_path} ")
    try:
        # Read the file with the pipe delimiter and print the first 5 rows
        df = pd.read_csv(file_path, sep='|')
        print(df.head())

        # Heap Sort Processing
        dataset = []
        with open(file_path, mode='r', encoding='utf-8') as file:
            reader = csv.reader(file, delimiter='|')
            header = next(reader) # Skip header
            for row in reader:
                row[0] = int(row[0]) # Convert key to integer
                dataset.append(row)
                
        print(f"\n Sorting {len(dataset)} rows from {file_path} ")
        start_time = time.time()
        
        # Rearranges the list
        heapq.heapify(dataset)

        # Build the sorted array
        sorted_dataset = [heapq.heappop(dataset) for _ in range(len(dataset))]
        
        end_time = time.time()
        print(f"\n Heap Sort completed in {end_time - start_time:.4f} seconds.\n{'-'*50}")







    except FileNotFoundError:
        print(f"File not found: {file_path}")
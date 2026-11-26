import csv

class DataRecordNode:
    def __init__(self, record_id, payload):
        self.record_id = record_id  # Integer sequence identifier
        self.payload = payload      # Text word data field

class PriorityMinHeapTree:
    def __init__(self):
        self._heap_storage = []

    def _get_parent_idx(self, idx):
        return (idx - 1) // 2

    def _get_left_idx(self, idx):
        return 2 * idx + 1

    def _get_right_idx(self, idx):
        return 2 * idx + 2

    def _swap_nodes(self, i, j):
        # Swap elements to maintain heap property
        self._heap_storage[i], self._heap_storage[j] = self._heap_storage[j], self._heap_storage[i]

    def add_record(self, record_id, payload):
        """Inserts a record and bubbles up based on sequence integer."""
        self._heap_storage.append((record_id, payload))
        curr_idx = len(self._heap_storage) - 1
        
        # Up-heap adjustment loop
        while curr_idx > 0 and self._heap_storage[curr_idx][0] < self._heap_storage[self._get_parent_idx(curr_idx)][0]:
            self._swap_nodes(curr_idx, self._get_parent_idx(curr_idx))
            curr_idx = self._get_parent_idx(curr_idx)

    def execute_dfs_lookup(self, target_query):
        """Executes an iterative Depth-First Search over the heap array representation."""
        if not self._heap_storage:
            return False, 0, []

        traversal_stack = [0]  # Initialize stack with root index
        visited_indices = set()
        searched_tally = 0
        matched_results = []

        while traversal_stack:
            idx = traversal_stack.pop()  # Pop node from stack
            
            if idx >= len(self._heap_storage) or idx in visited_indices:
                continue

            visited_indices.add(idx)
            searched_tally += 1
            seq_num, text_data = self._heap_storage[idx]

            # Case-insensitive validation check
            if text_data.lower() == target_query.lower():
                matched_results.append(text_data)

            # Retrieve child indices
            right_idx = self._get_right_idx(idx)
            left_idx = self._get_left_idx(idx)

            # Push right then left onto stack for pre-order DFS traversal
            if right_idx < len(self._heap_storage):
                traversal_stack.append(right_idx)
            if left_idx < len(self._heap_storage):
                traversal_stack.append(left_idx)

        return len(matched_results) > 0, searched_tally, matched_results


# Target datasets to test across the workspace
target_data_files = [
    "Module 8 Data Set-1.csv",
    "Module 8 Data Set-2.csv",
    "Module 8 Data Set-3.csv",
    "Module 8 Data Set-4.csv",
    "Module 8 Data Set-5.csv",
]

print("Initializing Strat Data Heap and DFS Validation...\n")

for current_file in target_data_files:
    print("-" * 65)
    print(f"Target Source File: {current_file}")
    print("-" * 65)
    
    heap_manager = PriorityMinHeapTree()
    record_counter = 0
    sample_preview = []

    try:
        # Read csv
        with open(current_file, mode="r", encoding="utf-8") as stream_handler:
            csv_cursor = csv.reader(stream_handler, delimiter="|")
            file_header = next(csv_cursor, None)  # Bypass column header

            for row_record in csv_cursor:
                if len(row_record) >= 2:
                    parsed_id = int(row_record[0])
                    parsed_word = row_record[1].strip()
                    
                    # Capture preview elements
                    if len(sample_preview) < 3:
                        sample_preview.append((parsed_id, parsed_word))
                        
                    heap_manager.add_record(parsed_id, parsed_word)
                    record_counter += 1

        print("Dataset Sample:")
        for seq_val, word_val in sample_preview:
            print(f"  Record Sequence: {seq_val} | Data Field: {word_val}")
        print(f"\nTotal Rows Successfully Ingested: {record_counter}")

        # Search using first extracted record word
        if sample_preview:
            search_keyword = sample_preview[0][1]
            is_found, total_scanned, retrieved_items = heap_manager.execute_dfs_lookup(search_keyword)
            
            print(f"\nExecution Test\n Searching for term: '{search_keyword}'")
            if is_found:
                print("[STATUS: MATCH FOUND]")
                for item in retrieved_items:
                    # Only data field displayed and labeled
                    print(f"  Data Record Found: {item}")
            else:
                #Indicate value was not located
                print(f"[STATUS: NOT FOUND] The target '{search_keyword}' was absent from dataset.")
            
            # Total records scanned
            print(f"Total Records Scanned: {total_scanned:,}")

        # Secondary Search Validation: Test missing boundary condition
        absent_keyword = "wheat"
        missing_found, missing_scanned, _ = heap_manager.execute_dfs_lookup(absent_keyword)
        print(f"\nExecution Test\nSearching for term: '{absent_keyword}'")
        if not missing_found:
            print(f"[STATUS: NOT FOUND] The target '{absent_keyword}' was absent from dataset.")
        print(f"Total Records Scanned: {missing_scanned:,}\n")

    except FileNotFoundError:
        print(f"[ERROR]: Specified data file '{current_file}' could not be located.")
    except Exception as err:
        print(f"[ERROR]: An unexpected execution exception occurred: {err}")
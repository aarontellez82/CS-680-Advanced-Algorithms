import csv


class BalanceNode:

  def __init__(self, element_value):
    self.val = element_value  # Store node value
    self.lesser = None  # Left child pointer
    self.greater = None  # Right child pointer
    self.lvl = 1  # Node height level


class HeightBalancedTree:

  def get_lvl(self, node):
    if not node:
      return 0
    return node.lvl  # Return height of node

  def compute_balance_factor(self, node):
    if not node:
      return 0
    return (  # Calculate balance factor
        self.get_lvl(node.lesser) - self.get_lvl(node.greater)
    )

  def rotate_right(self, y_node):
    x_node = y_node.lesser  # Perform right rotation
    sub_tree = x_node.greater

    x_node.greater = y_node
    y_node.lesser = sub_tree

    y_node.lvl = (  # Update heights
        max(self.get_lvl(y_node.lesser), self.get_lvl(y_node.greater)) + 1
    )
    x_node.lvl = (
        max(self.get_lvl(x_node.lesser), self.get_lvl(x_node.greater)) + 1
    )
    return x_node

  def rotate_left(self, x_node):
    y_node = x_node.greater  # Perform left rotation
    sub_tree = y_node.lesser

    y_node.lesser = x_node
    x_node.greater = sub_tree

    x_node.lvl = (  # Update heights
        max(self.get_lvl(x_node.lesser), self.get_lvl(x_node.greater)) + 1
    )
    y_node.lvl = (
        max(self.get_lvl(y_node.lesser), self.get_lvl(y_node.greater)) + 1
    )
    return y_node

  def insert_node(self, current_root, val):
    if not current_root:
      return BalanceNode(val)  # Base case: insert new node

    if val < current_root.val:
      current_root.lesser = self.insert_node(current_root.lesser, val)
    elif val > current_root.val:
      current_root.greater = self.insert_node(current_root.greater, val)
    else:
      return current_root  # Duplicate values ignored

    current_root.lvl = (  # Update height of current node
        1
        + max(
            self.get_lvl(current_root.lesser),
            self.get_lvl(current_root.greater),
        )
    )
    bf = self.compute_balance_factor(current_root)  # Get balance factor

    # Rebalancing Cases
    if bf > 1 and val < current_root.lesser.val:
      return self.rotate_right(current_root)  # Left-Left Case

    if bf < -1 and val > current_root.greater.val:
      return self.rotate_left(current_root)  # Right-Right Case

    if bf > 1 and val > current_root.lesser.val:
      current_root.lesser = self.rotate_left(
          current_root.lesser
      )  # Left-Right Case
      return self.rotate_right(current_root)

    if bf < -1 and val < current_root.greater.val:
      current_root.greater = self.rotate_right(
          current_root.greater
      )  # Right-Left Case
      return self.rotate_left(current_root)

    return current_root

  def search_tree(self, current_root, target):
    steps = 0  # Track nodes accessed
    ptr = current_root
    while ptr:
      steps += 1
      if target == ptr.val:
        return True, steps  # Target found
      elif target < ptr.val:
        ptr = ptr.lesser  # Traverse left
      else:
        ptr = ptr.greater  # Traverse right
    return False, steps


# Target datasets to analyze
dataset_files = [
    "Module 4-1 Data Set-1.csv",
    "Module 4-1 Data Set-2.csv",
    "Module 4-1 Data Set-3.csv",
    "Module 4-1 Data Set-4.csv",
    "Module 4-1 Data Set-5.csv",
]

print("Starting Dataset Processing Test Execution...")

for filename in dataset_files:
  print(f"\nProcessing file  {filename}...")
  extracted_words = []
  preview_rows = []

  with open(filename, mode="r", encoding="utf-8") as file_handle:
    csv_reader = csv.reader(file_handle, delimiter="|")
    header_row = next(csv_reader, None)  # Skip header row

    for entry in csv_reader:
      if len(entry) >= 2:
        if len(preview_rows) < 5:
          preview_rows.append(entry)  # Save first 5 rows
        extracted_words.append(entry[1].strip())  # Collect column data

  print("First 5 rows preview:")
  for row_item in preview_rows:
    print(f"   Sequence: {row_item[0]} | Data: {row_item[1]}")

  tree_builder = HeightBalancedTree()
  root_node = None

  for word in extracted_words:
    root_node = tree_builder.insert_node(root_node, word)  # Build AVL tree

  print(f"Total Records Loaded: {len(extracted_words)}")
  print(f"Tree Height (Max Levels): {tree_builder.get_lvl(root_node)}")

  # Execute verification search
  if extracted_words:
    search_target = extracted_words[0]
    found_status, access_count = tree_builder.search_tree(
        root_node, search_target
    )
    print(
        f"Search for '{search_target}': Status={found_status}, Nodes"
        f" Accessed={access_count}"
    )
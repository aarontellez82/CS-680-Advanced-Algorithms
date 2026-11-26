# CS-680-Advanced-Algorithms
Python implementations, empirical benchmarks, and technical architecture analyses of advanced algorithms and data structures—including self-balancing AVL trees, binary heaps, Depth-First Search , Huffman compression, sorting optimizations, and cryptographic data validation pipelines.
## Overview

This repository contains from-scratch data structure implementations, algorithmic benchmarks, and architectural documentation developed to evaluate runtime efficiency, asymptotic bounds, and scalability across large-scale datasets (up to 100,000+ records).

### Key Technical Focus Areas
* **Asymptotic & Empirical Analysis:** Evaluating Big-O time/space complexity alongside empirical runtime per record, node access counts, and memory overhead.
* **Custom Data Structures:** Implementing self-balancing trees, priority queues, and prefix trees without relying on black-box library abstractions.
* **Scalable Data Pipelines:** Designing validation, partitioning, and search-and-sort workflows for high-throughput structured and sensor datasets.

---

## Repository Contents

### 1. Self-Balancing AVL Tree & Indexing Engine
* **Implementation:** Custom self-balancing Binary Search Tree (AVL) built from scratch in Python.
* **Capabilities:** Guarantees $O(\log n)$ worst-case insertion, deletion, and lookup via automated left/right tree rotations and balance-factor tracking.
* **Benchmarking:** Evaluated indexing and query latency across datasets scaling up to 100,000 records.

### 2. Heap & Depth-First Search (DFS) Validation Pipeline
* **Implementation:** Binary heap priority queue paired with a Depth-First Search (DFS) traversal and validation pipeline.
* **Capabilities:** Processes and validates structural integrity across multi-file structured datasets (`Data Set 1` through `Data Set 5`), tracking node visits and heap ordering invariants.

### 3. Huffman Coding Compression Utility
* **Implementation:** Greedy prefix-code tree construction using a min-heap priority queue.
* **Capabilities:** Encodes and decodes text/data streams based on character frequency distributions, measuring compression ratios and bit-level storage savings.

### 4. Sorting Algorithm Comparative Benchmarks
* **Algorithms Evaluated:** Insertion Sort, Merge Sort, and Quick Sort.
* **Analysis:** Empirical comparisons of execution time, recursion depth, and memory footprint across sorted, reverse-sorted, and randomized inputs.

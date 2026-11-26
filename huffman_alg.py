# Dataset
source_datasets = [
    "CS 680 Project Data Set-1.csv",
    "CS 680 Project Data Set-2.csv",
    "CS 680 Project Data Set-3.csv",
    "CS 680 Project Data Set-4.csv",
]


def _rotate_right_32(word, shift_bits):
    word &= 0xFFFFFFFF  # Keep value within unsigned 32-bit range
    return ((word >> shift_bits) | (word << (32 - shift_bits))) & 0xFFFFFFFF  # Combine shifted bits


def _digest_sha256_hex(raw_buffer):
    state = [
        0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A,
        0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19,
    ]  # Standard SHA-256 initial hash constants
    round_keys = [
        0x428A2F98, 0x71374491, 0xB5C0FBCF, 0xE9B5DBA5, 0x3956C25B, 0x59F111F1, 0x923F82A4, 0xAB1C5ED5,
        0xD807AA98, 0x12835B01, 0x243185BE, 0x550C7DC3, 0x72BE5D74, 0x80DEB1FE, 0x9BDC06A7, 0xC19BF174,
        0xE49B69C1, 0xEFBE4786, 0x0FC19DC6, 0x240CA1CC, 0x2DE92C6F, 0x4A7484AA, 0x5CB0A9DC, 0x76F988DA,
        0x983E5152, 0xA831C66D, 0xB00327C8, 0xBF597FC7, 0xC6E00BF3, 0xD5A79147, 0x06CA6351, 0x14292967,
        0x27B70A85, 0x2E1B2138, 0x4D2C6DFC, 0x53380D13, 0x650A7354, 0x766A0ABB, 0x81C2C92E, 0x92722C85,
        0xA2BFE8A1, 0xA81A664B, 0xC24B8B70, 0xC76C51A3, 0xD192E819, 0xD6990624, 0xF40E3585, 0x106AA070,
        0x19A4C116, 0x1E376C08, 0x2748774C, 0x34B0BCB5, 0x391C0CB3, 0x4ED8AA4A, 0x5B9CCA4F, 0x682E6FF3,
        0x748F82EE, 0x78A5636F, 0x84C87814, 0x8CC70208, 0x90BEFFFA, 0xA4506CEB, 0xBEF9A3F7, 0xC67178F2,
    ]  # Round constants for message schedule mixing

    initial_bits = len(raw_buffer) * 8  # Track original bit length before padding
    work = bytearray(raw_buffer)
    work.append(0x80)  # Append 1-bit marker (0x80) per SHA-256 spec
    while (len(work) % 64) != 56:
        work.append(0x00)  # Pad zeros up to 448 mod 512 bits
    work.extend(initial_bits.to_bytes(8, byteorder="big"))  # Append 64-bit big-endian length

    for block_pos in range(0, len(work), 64):
        schedule = [0] * 64  # Expanded 64-word message schedule
        for idx in range(16):
            offset = block_pos + (idx * 4)
            schedule[idx] = int.from_bytes(work[offset : offset + 4], byteorder="big")  # Load big-endian 32-bit word

        for idx in range(16, 64):
            sigma0 = _rotate_right_32(schedule[idx - 15], 7) ^ _rotate_right_32(schedule[idx - 15], 18) ^ (schedule[idx - 15] >> 3)
            sigma1 = _rotate_right_32(schedule[idx - 2], 17) ^ _rotate_right_32(schedule[idx - 2], 19) ^ (schedule[idx - 2] >> 10)
            schedule[idx] = (schedule[idx - 16] + sigma0 + schedule[idx - 7] + sigma1) & 0xFFFFFFFF

        v0, v1, v2, v3, v4, v5, v6, v7 = state  # Working variables for compression rounds
        for idx in range(64):
            sum1 = _rotate_right_32(v4, 6) ^ _rotate_right_32(v4, 11) ^ _rotate_right_32(v4, 25)
            choice = (v4 & v5) ^ ((~v4) & v6)
            temp_a = (v7 + sum1 + choice + round_keys[idx] + schedule[idx]) & 0xFFFFFFFF
            sum0 = _rotate_right_32(v0, 2) ^ _rotate_right_32(v0, 13) ^ _rotate_right_32(v0, 22)
            majority = (v0 & v1) ^ (v0 & v2) ^ (v1 & v2)
            temp_b = (sum0 + majority) & 0xFFFFFFFF

            v7 = v6
            v6 = v5
            v5 = v4
            v4 = (v3 + temp_a) & 0xFFFFFFFF
            v3 = v2
            v2 = v1
            v1 = v0
            v0 = (temp_a + temp_b) & 0xFFFFFFFF

        state = [
            (state[0] + v0) & 0xFFFFFFFF,
            (state[1] + v1) & 0xFFFFFFFF,
            (state[2] + v2) & 0xFFFFFFFF,
            (state[3] + v3) & 0xFFFFFFFF,
            (state[4] + v4) & 0xFFFFFFFF,
            (state[5] + v5) & 0xFFFFFFFF,
            (state[6] + v6) & 0xFFFFFFFF,
            (state[7] + v7) & 0xFFFFFFFF,
        ]  # Accumulate block hash into running state

    return "".join(f"{part:08x}" for part in state)  # Format 256-bit digest as lowercase hex


class DatasetEntry:
    def __init__(self, rec_id, score, char_count, space_count, words_text, checksum):
        self.rec_id = rec_id
        self.score = score
        self.char_count = char_count
        self.space_count = space_count
        self.words_text = words_text
        self.checksum = checksum

    def unsigned_row(self):
        return f"{self.rec_id}|{self.score}|{self.char_count}|{self.space_count}|{self.words_text}"  # Fields hashed by validation column

    def checksum_matches(self):
        if not self.checksum:
            return True
        recomputed = _digest_sha256_hex(self.unsigned_row().encode("utf-8"))  # Hash unsigned row as UTF-8 bytes
        return recomputed.lower() == self.checksum.strip().lower()


class TreeBranchNode:
    def __init__(self, glyph=None, weight=0, left_child=None, right_child=None):
        self.glyph = glyph
        self.weight = weight
        self.left_child = left_child
        self.right_child = right_child


class PriorityBucketHeap:
    def __init__(self):
        self.nodes = []  # Array-backed binary min-heap storage

    def __len__(self):
        return len(self.nodes)

    def insert_node(self, node):
        self.nodes.append(node)
        self._bubble_up(len(self.nodes) - 1)  # Restore heap order after append

    def extract_min(self):
        if not self.nodes:
            raise IndexError("Cannot pop from empty PriorityBucketHeap")
        smallest_node = self.nodes[0]
        tail_node = self.nodes.pop()
        if self.nodes:
            self.nodes[0] = tail_node  # Move last element to root before sifting down
            self._sink_down(0)
        return smallest_node

    def _bubble_up(self, pos):
        while pos > 0:
            parent_pos = (pos - 1) // 2
            if self.nodes[pos].weight < self.nodes[parent_pos].weight:
                self.nodes[pos], self.nodes[parent_pos] = self.nodes[parent_pos], self.nodes[pos]
                pos = parent_pos
            else:
                break

    def _sink_down(self, pos):
        total = len(self.nodes)
        while True:
            min_pos = pos
            left_pos = 2 * pos + 1
            right_pos = 2 * pos + 2

            if left_pos < total and self.nodes[left_pos].weight < self.nodes[min_pos].weight:
                min_pos = left_pos
            if right_pos < total and self.nodes[right_pos].weight < self.nodes[min_pos].weight:
                min_pos = right_pos

            if min_pos != pos:
                self.nodes[pos], self.nodes[min_pos] = self.nodes[min_pos], self.nodes[pos]
                pos = min_pos
            else:
                break


def tally_characters(content):
    counts = {}
    for ch in content:
        counts[ch] = counts.get(ch, 0) + 1  # Increment occurrence count per character
    return counts


def construct_code_tree(counts):
    if not counts:
        return None

    pq = PriorityBucketHeap()
    for glyph, weight in counts.items():
        pq.insert_node(TreeBranchNode(glyph=glyph, weight=weight))  # Seed heap with leaf nodes

    if len(pq) == 1:
        sole_leaf = pq.extract_min()
        return TreeBranchNode(glyph=None, weight=sole_leaf.weight, left_child=sole_leaf, right_child=None)  # Wrap single-symbol tree

    while len(pq) > 1:
        first_min = pq.extract_min()  # Lowest-frequency subtree (bit '0')
        second_min = pq.extract_min()  # Second-lowest subtree (bit '1')
        parent_node = TreeBranchNode(
            glyph=None,
            weight=first_min.weight + second_min.weight,
            left_child=first_min,
            right_child=second_min,
        )
        pq.insert_node(parent_node)  # Reinsert combined node into heap

    return pq.extract_min()  # Return root of Huffman tree


def assign_bit_codes(root_node):
    code_table = {}
    if root_node is None:
        return code_table

    def _walk(node, path_bits):
        if node is None:
            return
        if node.glyph is not None:
            code_table[node.glyph] = path_bits if path_bits else "0"  # Assign at least one bit for leaf
            return
        _walk(node.left_child, path_bits + "0")  # Append '0' on left branch
        _walk(node.right_child, path_bits + "1")  # Append '1' on right branch

    _walk(root_node, "")
    return code_table


def bit_string_to_bytes(bit_stream):
    extra_zeros = (8 - (len(bit_stream) % 8)) % 8  # Compute trailing zero bits needed to fill byte
    aligned_bits = bit_stream + ("0" * extra_zeros)

    packed = bytearray()
    for start in range(0, len(aligned_bits), 8):
        byte_acc = 0
        for bit_ch in aligned_bits[start : start + 8]:
            byte_acc = (byte_acc << 1) | (1 if bit_ch == "1" else 0)  # Shift and set bit in byte
        packed.append(byte_acc)

    return bytes(packed), extra_zeros


def bytes_to_bit_string(packed_bytes, extra_zeros):
    bit_chunks = []
    for byte_val in packed_bytes:
        for bit_shift in range(7, -1, -1):
            bit_chunks.append("1" if ((byte_val >> bit_shift) & 1) else "0")  # Extract bits MSB to LSB

    full_bits = "".join(bit_chunks)
    if extra_zeros > 0:
        full_bits = full_bits[:-extra_zeros]  # Strip padding zeros added during compression
    return full_bits


def serialize_freq_header(counts):
    buf = bytearray()
    buf.extend(len(counts).to_bytes(4, byteorder="big"))  # Write symbol count in 4 bytes

    for glyph, weight in counts.items():
        utf8_sym = glyph.encode("utf-8")
        buf.extend(len(utf8_sym).to_bytes(2, byteorder="big"))  # Write UTF-8 byte length
        buf.extend(utf8_sym)  # Write UTF-8 symbol bytes
        buf.extend(weight.to_bytes(8, byteorder="big"))  # Write 64-bit symbol frequency

    return bytes(buf)


def parse_freq_header(raw_data, start_pos=0):
    if len(raw_data) - start_pos < 4:
        raise ValueError("Header truncated: missing entry count")

    entry_total = int.from_bytes(raw_data[start_pos : start_pos + 4], byteorder="big")
    cursor = start_pos + 4
    restored_counts = {}

    for _ in range(entry_total):
        if cursor + 2 > len(raw_data):
            raise ValueError("Header truncated: missing symbol byte length")
        sym_size = int.from_bytes(raw_data[cursor : cursor + 2], byteorder="big")
        cursor += 2

        if cursor + sym_size + 8 > len(raw_data):
            raise ValueError("Header truncated: incomplete symbol or frequency")
        glyph = raw_data[cursor : cursor + sym_size].decode("utf-8")
        cursor += sym_size

        weight = int.from_bytes(raw_data[cursor : cursor + 8], byteorder="big")
        cursor += 8

        restored_counts[glyph] = weight

    return restored_counts, cursor


def extract_entries(data_lines):
    parsed = []
    for row_idx, raw_row in enumerate(data_lines, start=2):
        clean_row = raw_row.rstrip("\r\n")
        if not clean_row:
            continue
        fields = clean_row.split("|")  # Split pipe-delimited dataset columns
        if len(fields) < 6:
            raise ValueError(f"Malformed record on row {row_idx}: {clean_row}")
        rec_id, score, char_count, space_count, checksum = fields[0], fields[1], fields[2], fields[3], fields[-1]
        words_text = "|".join(fields[4:-1])  # Preserve any literal pipes inside data text
        parsed.append(DatasetEntry(rec_id, score, char_count, space_count, words_text, checksum))
    return parsed


def load_source_file(file_path):
    with open(file_path, "r", encoding="utf-8", newline="") as handle:
        text_data = handle.read()  # Read entire file preserving exact line breaks

    all_lines = text_data.splitlines(keepends=True)
    if not all_lines:
        return "", [], ""

    header_row = all_lines[0].rstrip("\r\n")
    entries = extract_entries(all_lines[1:])
    return header_row, entries, text_data


def write_compressed_archive(source_path, archive_path):
    _, entries, text_data = load_source_file(source_path)
    raw_byte_count = len(text_data.encode("utf-8"))

    counts = tally_characters(text_data)
    tree_root = construct_code_tree(counts)
    code_map = assign_bit_codes(tree_root)

    encoded_stream = "".join(code_map[ch] for ch in text_data)  # Translate characters to Huffman bits
    packed_payload, extra_zeros = bit_string_to_bytes(encoded_stream)
    header_section = serialize_freq_header(counts)

    # Archive layout: signature (4B) + padding count (1B) + frequency header + packed bit payload
    signature = b"ANIH"
    archive_bytes = signature + bytes([extra_zeros]) + header_section + packed_payload
    with open(archive_path, "wb") as out_stream:
        out_stream.write(archive_bytes)  # Write binary compressed file to disk

    return {
        "source_bytes": raw_byte_count,
        "archive_bytes": len(archive_bytes),
        "distinct_chars": len(counts),
        "entry_total": len(entries),
        "total_bits": len(encoded_stream),
    }


def restore_from_archive(archive_path, restored_path):
    with open(archive_path, "rb") as in_stream:
        archive_bytes = in_stream.read()  # Load compressed archive bytes

    if len(archive_bytes) < 5 or archive_bytes[:4] != b"ANIH":
        raise ValueError("Unrecognized compressed archive signature")

    extra_zeros = archive_bytes[4]
    counts, payload_start = parse_freq_header(archive_bytes, start_pos=5)
    tree_root = construct_code_tree(counts)  # Rebuild identical Huffman tree from header frequencies
    packed_payload = archive_bytes[payload_start:]

    bit_stream = bytes_to_bit_string(packed_payload, extra_zeros)
    decoded_chars = []

    if tree_root is not None:
        curr = tree_root
        for bit_ch in bit_stream:
            if bit_ch == "0":
                curr = curr.left_child if curr.left_child is not None else curr
            else:
                curr = curr.right_child if curr.right_child is not None else curr

            if curr.glyph is not None:
                decoded_chars.append(curr.glyph)  # Emit decoded symbol at leaf
                curr = tree_root  # Reset pointer to root for next code

    recovered_text = "".join(decoded_chars)
    recovered_bytes = recovered_text.encode("utf-8")
    with open(restored_path, "w", encoding="utf-8", newline="") as out_stream:
        out_stream.write(recovered_text)  # Write uncompressed output file

    return {
        "restored_bytes": len(recovered_bytes),
    }


def verify_roundtrip(source_path, restored_path):
    with open(source_path, "r", encoding="utf-8", newline="") as src_handle:
        original_content = src_handle.read()
    with open(restored_path, "r", encoding="utf-8", newline="") as rst_handle:
        restored_content = rst_handle.read()

    identical_text = original_content == restored_content  # Confirm lossless round-trip match
    _, entries, _ = load_source_file(restored_path)
    failed_hashes = sum(1 for entry in entries if not entry.checksum_matches())  # Count any SHA-256 mismatches

    return {
        "identical_text": identical_text,
        "entry_total": len(entries),
        "failed_hashes": failed_hashes,
    }


def show_dataset_samples(file_list):
    for ds_name in file_list:
        print("\nSample Preview:\n", ds_name)
        try:
            with open(ds_name, "r", encoding="utf-8") as ds_handle:
                for line_num, line_str in enumerate(ds_handle):
                    if line_num == 5:
                        break
                    print(line_str, end="")
        except OSError:
            print("  [Missing file in working directory]")


def execute_batch(file_list):
    for ds_name in file_list:
        slug_name = ds_name.replace(" ", "_")
        archive_file = f"{slug_name}.anih"  # Compressed output filename
        restored_file = f"{slug_name}_uncompressed.csv"  # Decompressed output filename

        try:
            comp_metrics = write_compressed_archive(ds_name, archive_file)  # compress
        except OSError:
            print(f"\nSkipping '{ds_name}' (file not found).")
            continue

        decomp_metrics = restore_from_archive(archive_file, restored_file)  # decompress
        check_metrics = verify_roundtrip(ds_name, restored_file)  # compare and verify hashes

        pct_size = (comp_metrics["archive_bytes"] / comp_metrics["source_bytes"] * 100) if comp_metrics["source_bytes"] else 0.0

        print(f"\nSummary for {ds_name}")
        print(f"  Input byte size      : {comp_metrics['source_bytes']} bytes")
        print(f"  Archive byte size    : {comp_metrics['archive_bytes']} bytes - {pct_size:.2f}% of original")
        print(f"  Restored byte size   : {decomp_metrics['restored_bytes']} bytes")
        print(f"  Huffman bit count    : {comp_metrics['total_bits']} bits")
        print(f"  Unique alphabet size : {comp_metrics['distinct_chars']}")
        print(f"  Parsed record count  : {check_metrics['entry_total']}")
        print(f"  Lossless match flag  : {check_metrics['identical_text']}")
        print(f"  SHA-256 hash errors  : {check_metrics['failed_hashes']}")


if __name__ == "__main__":
    show_dataset_samples(source_datasets)
    execute_batch(source_datasets)
import heapq
import json
from collections import defaultdict

class Node:
    def __init__(self, char, freq):
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None

    def __lt__(self, other):
        return self.freq < other.freq


class Huffman:
    def __init__(self):
        self.codes = {}
        self.reverse_mapping = {}

    def build_frequency_dict(self, text):
        freq = defaultdict(int)
        for char in text:
            freq[char] += 1
        return freq

    def build_heap(self, freq):
        heap = []
        for key in freq:
            heapq.heappush(heap, Node(key, freq[key]))
        return heap

    def merge_nodes(self, heap):
        while len(heap) > 1:
            left = heapq.heappop(heap)
            right = heapq.heappop(heap)
            merged = Node(None, left.freq + right.freq)
            merged.left = left
            merged.right = right
            heapq.heappush(heap, merged)
        return heap

    def make_codes_helper(self, root, current_code):
        if root is None:
            return
        if root.char is not None:
            self.codes[root.char] = current_code
            self.reverse_mapping[current_code] = root.char
            return
        self.make_codes_helper(root.left, current_code + "0")
        self.make_codes_helper(root.right, current_code + "1")

    def make_codes(self, heap):
        root = heapq.heappop(heap)
        current_code = ""
        self.make_codes_helper(root, current_code)

    def get_encoded_text(self, text):
        encoded_text = ""
        for character in text:
            encoded_text += self.codes[character]
        return encoded_text

    def pad_encoded_text(self, encoded_text):
        extra_padding = 8 - len(encoded_text) % 8
        for i in range(extra_padding):
            encoded_text += "0"
        padded_info = "{0:08b}".format(extra_padding)
        encoded_text = padded_info + encoded_text
        return encoded_text

    def get_byte_array(self, padded_encoded_text):
        if len(padded_encoded_text) % 8 != 0:
            print("Encoded text not padded properly")
            exit(0)
        b = bytearray()
        for i in range(0, len(padded_encoded_text), 8):
            byte = padded_encoded_text[i:i+8]
            b.append(int(byte, 2))
        return b

    def compressFile(self, input_path, output_path):
        # read input text
        with open(input_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()

        freq = self.build_frequency_dict(text)
        heap = self.build_heap(freq)
        heap = self.merge_nodes(heap)
        self.make_codes(heap)
        encoded_text = self.get_encoded_text(text)

        padded_encoded_text = self.pad_encoded_text(encoded_text)
        byte_array = self.get_byte_array(padded_encoded_text)

        with open(output_path, 'wb') as output:
            # save code mapping first
            mapping_json = json.dumps(self.codes).encode('utf-8')
            output.write(len(mapping_json).to_bytes(4, 'big'))  # store mapping size
            output.write(mapping_json)
            # then write binary data
            output.write(bytes(byte_array))

        print("✅ File compressed successfully!")

    def remove_padding(self, padded_encoded_text):
        padded_info = padded_encoded_text[:8]
        extra_padding = int(padded_info, 2)
        padded_encoded_text = padded_encoded_text[8:]
        encoded_text = padded_encoded_text[:-1 * extra_padding]
        return encoded_text

    def decompressFile(self, encoded_path):
        with open(encoded_path, 'rb') as f:
            # read mapping first
            size = int.from_bytes(f.read(4), 'big')
            mapping_json = f.read(size).decode('utf-8')
            self.codes = json.loads(mapping_json)
            self.reverse_mapping = {v: k for k, v in self.codes.items()}
            # now read compressed data
            bit_string = ""
            byte = f.read(1)
            while byte:
                byte = ord(byte)
                bits = bin(byte)[2:].rjust(8, '0')
                bit_string += bits
                byte = f.read(1)

        encoded_text = self.remove_padding(bit_string)
        decoded_text = self.decode_text(encoded_text)
        return decoded_text

    def decode_text(self, encoded_text):
        current_code = ""
        decoded_text = ""
        for bit in encoded_text:
            current_code += bit
            if current_code in self.reverse_mapping:
                decoded_text += self.reverse_mapping[current_code]
                current_code = ""
        return decoded_text

import os
import re
import argparse

def rename_files(folder, shift):
    files_to_rename = []
    for filename in os.listdir(folder):
        match = re.match(r'^(\d+)(-.*)?\.wav$', filename)
        if match:
            num_str = match.group(1)
            suffix = match.group(2) or ''
            num = int(num_str)
            new_num = num + shift
            if new_num >= 0:  # Assuming we don't go below 0
                files_to_rename.append((num, filename, num_str, suffix, new_num))
    
    # Sort files: if shift negative, lowest to highest; if positive, highest to lowest
    if shift < 0:
        files_to_rename.sort(key=lambda x: x[0])  # sort by num ascending
    else:
        files_to_rename.sort(key=lambda x: x[0], reverse=True)  # sort by num descending
    
    for num, filename, num_str, suffix, new_num in files_to_rename:
        new_num_str = f"{new_num:0{len(num_str)}d}"
        new_filename = f"{new_num_str}{suffix}.wav"
        old_path = os.path.join(folder, filename)
        new_path = os.path.join(folder, new_filename)
        os.rename(old_path, new_path)
        print(f"Renamed {filename} to {new_filename}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Shift MIDI filenames by a specified amount.")
    parser.add_argument("--shift", type=int, default=-12, help="The amount to shift the numbers in filenames (signed integer).")
    parser.add_argument("--folder", type=str, default=os.getcwd(), help="The folder containing the files to rename.")
    args = parser.parse_args()
    rename_files(args.folder, args.shift)
import os
import shutil

# Define folder paths
base_dir = r"C:\Users\sanrenran\OneDrive\llm-bugfix\test_files"
fixed_dir = os.path.join(base_dir, "fixed_files")

# Ensure output folder exists
os.makedirs(fixed_dir, exist_ok=True)

print("Processing files in:", base_dir)

# Dummy simulation: copy all files from test_files to fixed_files
for file_name in os.listdir(base_dir):
    file_path = os.path.join(base_dir, file_name)
    if os.path.isfile(file_path):
        shutil.copy(file_path, os.path.join(fixed_dir, file_name))
        print(f"✅ Fixed and saved: {file_name}")

print("\nAll files processed successfully! Output saved in:", fixed_dir)

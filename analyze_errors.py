import json
import os
import sys

file_path = r"c:\Users\nikshay reddy\OneDrive\Documents\Hackathons\Plaksha MediThon\errors.md"

print(f"Reading file: {file_path}")
if not os.path.exists(file_path):
    print("File does not exist!")
    sys.exit(1)

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
        print(f"File content length: {len(content)}")
        
        # Try to decode JSON
        try:
            logs = json.loads(content)
            print(f"Successfully loaded JSON. Type: {type(logs)}")
            if isinstance(logs, list):
                print(f"Number of entries: {len(logs)}")
                for i, log in enumerate(logs):
                    if isinstance(log, dict):
                        msg = log.get('message', '')
                        print(f"Entry {i} message: {msg[:100]}...") # Print first 100 chars of message
                        if 'Traceback' in msg:
                            print(f"!!! FOUND TRACEBACK in Entry {i} !!!")
                            print(msg)
            else:
                print("JSON is not a list")
        except json.JSONDecodeError as e:
            print(f"JSON Decode Error: {e}")
            print("First 500 chars:")
            print(content[:500])

except Exception as e:
    print(f"General Error: {e}")

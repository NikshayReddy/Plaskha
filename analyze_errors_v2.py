import json
import os
import sys

file_path = r"c:\Users\nikshay reddy\OneDrive\Documents\Hackathons\Plaksha MediThon\errors.md"

print(f"Reading file: {file_path}")

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
        if content.startswith("```"):
            content = content.split("\n", 1)[1]
        if content.endswith("```"):
            content = content.rsplit("\n", 1)[0]
            
        logs = json.loads(content)
        print(f"Successfully loaded {len(logs)} log entries.")
        
        for i, log in enumerate(logs):
            msg = log.get('message', '')
            if 'Traceback' in msg:
                print(f"\n!!! FOUND TRACEBACK at Entry {i} !!!")
                # Print this log and the next 20 logs to see the full traceback
                for j in range(i, min(i + 20, len(logs))):
                    print(f"[Entry {j}] {logs[j].get('message', '')}")
                break # Only print the first full traceback

except Exception as e:
    print(f"Error: {e}")

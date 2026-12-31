from collections import Counter
from pathlib import Path
import subprocess

def file_churn(repo: Path | str, max_files: int = 25) -> Counter[str]:
    result = subprocess.run(
        ["git","log","--no-merges","--name-only","--pretty=format:---COMMIT---"],
        cwd=repo,
        capture_output=True,
        text=True,
        check=True
    )
    counts: Counter[str] = Counter()
    commits = result.stdout.split("---COMMIT---")
    for blocks in commits:
        files = [line.strip() for line in blocks.splitlines() if line.strip()]
        if not files or len(files) > max_files:
            continue
        
        for filename in files:
            if filename.endswith((".c",".h")):
                counts[filename] += 1
    
    return counts

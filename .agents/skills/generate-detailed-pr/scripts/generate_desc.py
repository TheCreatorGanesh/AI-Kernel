#!/usr/bin/env python3
import subprocess
import sys
import json
import argparse

def run_git(args, cwd=None):
    try:
        result = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Error running git {' '.join(args)}: {e.stderr}", file=sys.stderr)
        sys.exit(1)

def get_commits(base, head, cwd=None):
    log_output = run_git(["log", f"{base}..{head}", "--pretty=format:%H|%h|%an|%ad|%s", "--date=short"], cwd=cwd)
    commits = []
    if not log_output:
        return commits
    for line in log_output.split("\n"):
        if not line:
            continue
        parts = line.split("|", 4)
        if len(parts) == 5:
            commits.append({
                "hash": parts[0],
                "abbrev": parts[1],
                "author": parts[2],
                "date": parts[3],
                "subject": parts[4]
            })
    return commits

def get_commit_files_and_body(commit_hash, cwd=None):
    body = run_git(["show", "--pretty=format:%b", "-s", commit_hash], cwd=cwd)
    files_output = run_git(["show", "--name-status", "--pretty=format:", commit_hash], cwd=cwd)
    
    files = []
    for line in files_output.split("\n"):
        if not line:
            continue
        parts = line.split("\t")
        if len(parts) >= 2:
            status = parts[0]
            path = parts[-1]
            files.append({"status": status, "path": path})
            
    return body, files

def main():
    parser = argparse.ArgumentParser(description="Extract git commits and changes to assist in detailed PR generation.")
    parser.add_argument("--base", default="main", help="Base branch (default: main)")
    parser.add_argument("--head", help="Head branch (default: current branch)")
    parser.add_argument("--repo-dir", help="Git repository directory path (default: current working directory)")
    parser.add_argument("--output-json", help="Path to write JSON output")
    
    args = parser.parse_args()
    
    cwd = args.repo_dir
    
    if not args.head:
        args.head = run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd)
        
    commits = get_commits(args.base, args.head, cwd=cwd)
    
    detailed_commits = []
    for commit in commits:
        body, files = get_commit_files_and_body(commit["hash"], cwd=cwd)
        detailed_commits.append({
            **commit,
            "body": body,
            "files": files
        })
        
    output_data = {
        "base": args.base,
        "head": args.head,
        "commits": detailed_commits
    }
    
    if args.output_json:
        with open(args.output_json, "w") as f:
            json.dump(output_data, f, indent=2)
        print(f"Commit details successfully written to {args.output_json}")
    else:
        print(json.dumps(output_data, indent=2))

if __name__ == "__main__":
    main()

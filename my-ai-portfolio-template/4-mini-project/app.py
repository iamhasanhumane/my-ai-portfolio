import re
import requests
import pandas as pd

# Update this filename to match your Excel sheet
INPUT_FILE = "students.xlsx"
OUTPUT_FILE = "mini_project_status.xlsx"

# Optional: Add a GitHub Personal Access Token if you hit rate limits (60/hr unauthenticated)
# headers = {"Authorization": "token YOUR_GITHUB_TOKEN", "Accept": "application/vnd.github.v3+json"}
headers = {"Accept": "application/vnd.github.v3+json"}

df = pd.read_excel(INPUT_FILE)
# Clean any accidental leading/trailing spaces in column names
df.columns = df.columns.str.strip()

statuses = []
usernames = []
file_counts = []
files_found_list = []

for _, row in df.iterrows():
    url = str(row["GITHUB URL"]).strip()
    
    # Match either full folder URL or base repo URL
    tree_match = re.search(r"github\.com/([^/]+)/([^/]+)/tree/([^/]+)/(.*)", url)
    repo_match = re.search(r"github\.com/([^/]+)/([^/]+)/?$", url)

    if tree_match:
        owner, repo, branch, path = tree_match.groups()
        repo = repo.removesuffix(".git")
    elif repo_match:
        owner, repo = repo_match.groups()
        repo = repo.removesuffix(".git")
        branch = "main"
        path = "my-ai-portfolio-template/4-mini-project"
    else:
        usernames.append("Unknown")
        statuses.append("Invalid URL format")
        file_counts.append(0)
        files_found_list.append("")
        continue

    usernames.append(owner)
    api_url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}?ref={branch}"

    try:
        resp = requests.get(api_url, headers=headers, timeout=10)
        if resp.status_code == 200:
            items = resp.json()
            names = [item["name"] for item in items]

            if len(names) == 1 and names[0].lower() == "readme.md":
                readme_resp = requests.get(items[0]["download_url"], timeout=10)
                if "Add your files here" in readme_resp.text:
                    status = "Not Done"
                else:
                    status = "Done (README only - modified)"
            elif len(names) > 1:
                status = "Done"
            else:
                status = "Not Done (Empty)"

            statuses.append(status)
            file_counts.append(len(names))
            files_found_list.append(", ".join(names))
        elif resp.status_code == 404:
            statuses.append("Not Found / Private Repo")
            file_counts.append(0)
            files_found_list.append("")
        else:
            statuses.append(f"Error ({resp.status_code})")
            file_counts.append(0)
            files_found_list.append("")
    except Exception as e:
        statuses.append(f"Error: {e}")
        file_counts.append(0)
        files_found_list.append("")

# Append the new columns right next to your existing columns
df["GITHUB USERNAME"] = usernames
df["STATUS"] = statuses
df["FILES COUNT"] = file_counts
df["FILES FOUND"] = files_found_list

df.to_excel(OUTPUT_FILE, index=False)
print(f"Done! Checked {len(df)} students and saved to {OUTPUT_FILE}")
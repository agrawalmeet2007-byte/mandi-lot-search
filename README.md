# Mandi lot search

Search 1,20,000 generated produce lots across ten Indian markets. A buyer can look up a crop or variety, narrow the results to a state, then compare asking prices per quintal. All producer groups, prices and arrival records are synthetic.

## Run on Windows in VS Code

1. Install Git and Python 3.11 or newer with SQLite FTS5 support. In VS Code press **Ctrl+Shift+P**, select **Git: Clone**, and paste `https://github.com/agrawalmeet2007-byte/mandi-lot-search.git`.
2. Choose a parent folder and click **Open**. The Explorer should show **app.py**, **seed.py** and **migrations**. The clone connects this folder to GitHub as `origin`.
3. Press **Ctrl+Shift+B**. Wait while the first run builds and seeds **mandi.sqlite3**. The browser opens a private local session with a bearer token already filled in. Later launches reuse the file.
4. Enter **Basmati**, choose **Punjab** as the state and **Lowest price** as the sort. Click **Search lots**, note the first lot ID, and click **Next page**.
5. Stop the server with **Ctrl+C**. Run **Tasks: Run Test Task** to check the tests. F5 starts the debugger when the recommended Python extensions are installed.

You can also double-click **start-demo.cmd** in an extracted folder. From a Windows terminal in the folder containing app.py, use these commands separately.

```powershell
py -X utf8 app.py
py -m unittest -v
py -X utf8 benchmark.py
```

On macOS or Linux, use `python3` in place of `py`. All runtime and test code uses the standard library. Only recording a new video requires Playwright, Chromium and ffmpeg. If port 8090 is in use, run `py app.py --port 8091`. If the browser stays closed, use the full private session link printed in the terminal. Restarting the server invalidates existing cursors.

## API usage

Open the [endpoint guide](docs/API.md) or import the [OpenAPI 3.0.3 file](docs/openapi.json) into Postman. The guide includes a PowerShell request. Open **API access** in the local console to copy your session token for that example. Keep tokens out of shared screenshots and Git commits. The server binds to loopback for local review.

## Review and submission

- [Short recording and API screenshot](https://github.com/agrawalmeet2007-byte/mandi-lot-search/releases/tag/demo-v1)
- [Query timings and SQLite EXPLAIN output](docs/query-plans.txt)
- [Automated test output](docs/tests.txt) and [test screenshot](docs/passing-tests.png)
- [Design note](DESIGN.md) and [code walkthrough](docs/CODE-TOUR.md)
- [Canva review in PDF](docs/project-review.pdf)
- [Completion note and submission links](docs/SUBMISSION.md)
- [Daily worksheet](docs/WORKSHEET.md)

To save your own edits, review the changes in VS Code's Source Control panel, stage the edited files, commit with a description and push using your GitHub account. To start a separate project later, use GitHub's **New repository** form, give it a name and choose its visibility, then clone that new URL.

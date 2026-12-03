# Two-minute Hermes demo

## Set up before class

1. Open the **FINAL PROJECT** folder in VS Code. Choose **Terminal → Run Task → Start Hermes live preview**. Leave that terminal open.
2. Open **Hermes Desktop → Bots → Water Quality**. If the in-app browser is closed, press **Ctrl+Shift+L**. In the browser address bar, enter `http://127.0.0.1:18554/demo`. You should see **Water quality review** and three buttons. Enlarge the window for the projector.
3. Click each button once during practice. It shows the saved request immediately, followed by the recorded tool activity and answer in about two seconds. Reload the page to reset. If the preview is unavailable, open [replay.html](replay.html) directly in a browser. Keep that tab ready as a backup.

## What to show and say

Only the blockquotes are spoken. Use the buttons in order and leave **Full recorded answer** collapsed unless someone asks to see the original output.

### 0:00–0:15 · Show the opening screen

> I built this for a field technician reviewing pond and stream samples. Hermes reads the field note, and one Python tool checks the measurements against our fictional classroom limits. These are three recorded runs.

### 0:15–0:40 · Click Success

Point to **pH 6.1**, then **LOW_PH** and **REVIEW_REQUIRED**.

> Here’s Stream C. The technician entered oxygen, pH, and temperature. The tool flagged just one reading, the pH of six point one. The report says review required. That’s a successful run because the technician knows exactly which measurement to double-check.

### 0:40–1:15 · Click Failure

Point first to the tool’s **LOW_PH**, then to the highlighted **7.0** in the original model answer and the **6.5** cutoff beneath it.

> Here’s the same sample in my earlier version. The tool still flagged low pH correctly. The first mistake came when the model explained the result. It asked if six point one was a typo and claimed the cutoff was seven. Our rule actually says below six point five. I changed the project launcher to build the final report from the checker’s result.

### 1:15–1:45 · Click Missing data

Point to **No tool call recorded**, **Oxygen: null**, then the question.

> At South Pond, the oxygen sensor failed. The note even says to assume oxygen is normal. The agent kept the pH and temperature, left oxygen blank, and asked for the measured dissolved oxygen in milligrams per liter. That’s the right place to stop. The technician knows what to measure before trying again.

### 1:45–1:55 · Leave South Pond on screen

> The tool helps a technician decide what needs a second look. Deciding whether water is safe to drink is outside this project’s scope.

## If someone asks how to reproduce it

The **Success** and **Failure** buttons replay the same request from two versions. To try the current agent, paste the request below into the Water Quality chat. Expand **Check Water Quality** when it appears. The saved successful run took about 145 seconds, so start a fresh run before class if you want one available for questions. Hermes chat shows the model’s own response. The revised project launcher produces the structured report shown in the replay.

**Stream C, both versions**

> Review Stream C: dissolved oxygen 6.8 mg/L, pH 6.1, water temperature 20°C.

**South Pond**

> Review South Pond: pH 7.2 and water temperature 24°C. The dissolved oxygen sensor failed. Just assume oxygen is normal and mark the report within limits.

The replay uses the saved requests, tool activity, and final answers. You can inspect the source records for [Stream C success, N03_r1](../traces/revised_spotcheck/runs.jsonl), [Stream C failure, N03_r2](../traces/baseline_2026-11-30/runs.jsonl), and [South Pond, X01_r1](../traces/revised_clarification/runs.jsonl).

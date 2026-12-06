<p align="center">
  <img src="docs/project-banner.svg" width="960" alt="EduShield · A desktop coding-exam and review prototype">
</p>

# EduShield

A Windows-oriented Python prototype with a PyQt desktop client for coding exams and a Flask dashboard for reviewing activity. The scoring module combines rules and a scikit-learn component. Scores support review and should be interpreted alongside the recorded activity.

| Component | Start here |
| --- | --- |
| Student desktop client | [Entry point](main.py) and [PyQt UI](ui/) |
| Review dashboard | [Flask application](backend/app.py) and [frontend files](frontend/) |
| Behavior scoring | [Risk engine](utils/risk_engine.py) and [model training](ml/train_model.py) |

## Run locally

Use a Windows Python environment because the desktop tracker imports Windows-specific dependencies. From the repository root, install the [dependencies](requirements.txt), then start the backend and client in separate terminals.

```bash
python -m pip install -r requirements.txt
python backend/app.py
```

Open a second terminal in the same environment and run `python main.py`. The original guide lists the local dashboard at `http://localhost:8000`.

See the [upstream project](https://github.com/Shivam-G25/edushield) for the fork’s source and history.

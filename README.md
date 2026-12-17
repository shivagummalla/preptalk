# PrepTalk

Interview practice app: answer a question aloud, get your transcript scored, and track progress.

## Tech Stack

React (Vite) · Flask · MongoDB

## Folder Structure

```
preptalk/
├── backend/                  Flask API and tests
├── frontend/                 React app
│   ├── src/
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
├── project-report-assets/    Report images and generator
├── .vscode/                  VS Code tasks
├── .gitignore
├── PrepTalk_Project_Report.docx
├── README.md
└── start-preptalk.cmd
```

## Setup (Windows)

Requires Python and Node.js. MongoDB is optional.

```
python -m venv .venv
.venv\Scripts\python -m pip install -r backend\requirements.txt
cd frontend
npm install
cd ..
start-preptalk.cmd
```

Open http://localhost:5173

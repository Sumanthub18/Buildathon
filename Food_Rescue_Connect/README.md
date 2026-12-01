# Food Rescue Connect

Food Rescue Connect bridges surplus food donors (restaurants, groceries, events) with local shelters and community kitchens, coordinating safety checks, smart matching, volunteer pickups, and real-time delivery tracking.

## Project Structure

```
Food_Rescue_Connect/
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── requirements.txt
│   ├── .env
│   ├── .env.example
│   ├── routes/
│   ├── services/
│   ├── utils/
│   └── tests/
├── frontend/
│   ├── index.html
│   ├── css/
│   ├── js/
│   └── assets/
├── README.md
└── .gitignore
```

## Quick Start

### Backend
```bash
cd backend
pip install -r requirements.txt
python app.py
```

### Tests
```bash
cd backend
python -m unittest discover -s tests -p "test_*.py"
```

### Frontend
Open `frontend/index.html` in a browser or serve it via a local static server while the Flask API runs on `http://localhost:5000`.

# Echo Filter 🕵️
### Fake Review Detection App — Python / AI-ML / SQL / Flask / Streamlit / Django / CSS

Echo Filter is a fake-product-review detector that classifies a review as **FAKE** (computer-generated) or **GENUINE** using a TF-IDF + Logistic Regression machine learning model.

The project includes:
- A Python ML pipeline to generate a review dataset and train a classifier.
- A Flask API and landing page.
- A Streamlit interactive UI for prediction and support.
- A Django backend with REST API and admin interface.
- An SQLite database store for review records.

## Project structure

```
FAKE REVIEW DETECTION/
├── data/
│   ├── generate_dataset.py   # builds and samples the dataset
│   └── reviews.csv           # generated review dataset
├── ml/
│   ├── train_model.py        # trains ML model and populates the database
│   └── model.pkl             # trained model file (generated)
├── flask_app/
│   ├── app.py                # Flask API + landing page
│   └── templates/index.html  # Flask UI template
├── streamlit_app/
│   ├── app.py                # Streamlit app launcher
│   └── pages/
│       ├── 1_Home.py          # review detection page
│       └── 2_Support.py       # about/support page
├── django_backend/
│   ├── manage.py
│   ├── echofilter/            # Django project settings and config
│   └── api/                   # review model, serializers, API views
├── static/style.css           # shared styling
├── requirements.txt          # Python dependencies
└── echofilter.db              # SQLite database (generated)
```

## Setup

1. Open the `FAKE REVIEW DETECTION` folder in VS Code.
2. Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Generate or refresh the dataset:

```bash
python data/generate_dataset.py
```

5. Train the ML model and populate the database:

```bash
python ml/train_model.py
```

## Run the app

### Flask API

```bash
cd flask_app
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

### Streamlit UI

```bash
streamlit run streamlit_app/app.py
```

The Streamlit app includes:
- **Home** — paste a review and get a FAKE / GENUINE prediction.
- **Support** — project information and contact details.

### Django backend (optional)

```bash
cd django_backend
python manage.py migrate
python manage.py load_reviews
python manage.py createsuperuser
python manage.py runserver
```

Admin panel: `http://127.0.0.1:8000/admin`
REST API: `http://127.0.0.1:8000/api/reviews/`

## Notes

- The bundled `data/reviews.csv` is a generated dataset that allows the pipeline to run end-to-end.
- If you want to use a real Kaggle dataset, add it under `data/` and update the generator script accordingly.
- To switch from SQLite to another database, modify `DATABASES` in `django_backend/echofilter/settings.py`.

## Contact

- Instagram: [@sharma_g5911](https://instagram.com/sharma_g5911)
- Email: madhav06060@gmail.com    

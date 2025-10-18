<!-- Health Searcher API -->
A simple API to search medical notes using similarity search.

<!-- what it does -->
1. Add patient notes to a database
2. Search notes using natural language
3. Uses AI to find similar notes

<!-- requirements -->
- Docker
- Python 3.9+

<!-- To quick  start run below command-->
./deploy.sh

Wait a few minutes till it installs everything needed and start database and api and insert dummy data needed for testing

The API runs at: http://localhost:8000
<!-- Add a note -->
use authentication token 1234567890 to add a note and for searching use same token

<!-- Testing -->
To run all tests:

```bash
pytest -v
```
To run individual tests:
```bash
pytest test_add_note.py
pytest test_search_note.py
```

<!-- Design Decisions -->

<!-- Technology choices -->
- FastAPI: Easy to use and fast web framework
- PostgreSQL: Reliable database with vector support
- pgvector: Best tool for similarity search
- sentence-transformers: Good AI model for text

<!-- Architecture -->
- Postgress Database hosted in Docker
- API runs locally for better performance
- Pytest for testing

<!-- Database design -->
- Simple table with patient_id, note, and vector embedding
- One note per patient to keep it simple
- Vector column for AI similarity search


<!-- Time spent on the task -->
- 3 hours(1 hour for understanding how vector embedding works and 1-2 hours for implemting core functionality)
- 1-2 hours for completing bonus challenges

<!-- Features implemented -->
- Basic API with add and search
- Docker database setup
- basic Authentication
- Automatic deployment script
- Simple tests

<!-- limitations -->
- Only one note per patient
- Simple authentication (not production ready)
- no user interface only api allowd

<!-- Dificulties faced -->
- understanding how to use and implement sentence-transformers
- understanding the pgvector extension for postgresql
- Setting up Docker and PostgreSQL with pgvector
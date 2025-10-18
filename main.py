from fastapi import FastAPI, HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from sqlalchemy.orm import Session
import database
import model as models

app = FastAPI(
    title = "Health Searcher",
    description = "A health searher service for semantic search of health notes."
)

# Create tables
models.Base.metadata.create_all(bind=database.engine)

# initializing the model
model = SentenceTransformer('all-MiniLM-L6-v2')

# database connection
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()


class NoteRequest(BaseModel):
    patient_id: str
    note: str

class NoteResponse(BaseModel):
    patient_id: str
    note: str
    similarity_score: float

bearer = HTTPBearer()

API_TOKEN = "1234567890"

def validate_token(credentials: HTTPAuthorizationCredentials = Security(bearer)):
    if credentials.scheme != "Bearer" or credentials.credentials != API_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid or missing authentication token")
    return credentials

# API endpoints
@app.post("/add_note", status_code=201, dependencies=[Depends(validate_token)])
def add_note(note_request: NoteRequest,db:Session=Depends(get_db)):
    note_text = note_request.note
    patient_id = note_request.patient_id
    
    if not note_text.strip() or not patient_id.strip():
        raise HTTPException(status_code=400, detail="Note and patient ID cannot be empty")
    
    existing_note = db.query(models.Note).filter(models.Note.patient_id == patient_id).first()
    if existing_note:
        raise HTTPException(status_code=400, detail=f"Note for patient {patient_id} already exists")
    
    new_note= models.Note(
        patient_id=patient_id,
        note=note_text,
        embedding=model.encode([note_text])[0]
    )
    db.add(new_note)
    db.commit()
    db.refresh(new_note)
    
    return {"message": f"Note for patient {patient_id} added successfully"}

@app.get("/search_notes", response_model=list[NoteResponse], dependencies=[Depends(validate_token)])
def search_notes(query: str, db: Session = Depends(get_db)):
    """Search for similar notes using AI"""
    
    # Check if search query is not empty
    if not query.strip():
        raise HTTPException(status_code=400, detail="search query cannot be empty")
    
    # Check if there are any notes in the database
    note_count = db.query(models.Note).count()
    if note_count == 0:
        return []
    
    query_embedding = model.encode([query])[0]

    similar_notes = db.query(
        models.Note,
        models.Note.embedding.cosine_distance(query_embedding).label('distance')
    ).order_by(models.Note.embedding.cosine_distance(query_embedding)).limit(3).all()

    if not similar_notes:
        return []
    
    results = []
    for note, distance in similar_notes:
        # Convert cosine distance to cosine similarity: similarity = 1 - distance
        similarity_score = 1 - distance
        results.append({
            "patient_id": note.patient_id,
            "note": note.note,
            "similarity_score": float(similarity_score)
        })
    
    return results

@app.get("/")
def read_root():
    return {"message": "Health Searcher API is running!"}
    


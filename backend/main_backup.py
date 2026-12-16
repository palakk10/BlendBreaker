from fastapi import FastAPI, File, UploadFile, Depends, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker, Session
import bcrypt
from datetime import datetime, timedelta
from jose import JWTError, jwt
from ultralytics import YOLO
import shutil, os, base64, cv2
import numpy as np

# --- 1. DATABASE SETUP ---
SQLALCHEMY_DATABASE_URL = "sqlite:///./blendbreaker.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    gender = Column(String)
    hashed_password = Column(String)

class DetectionHistory(Base):
    __tablename__ = "history"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, index=True)
    image_data = Column(String)
    confidence = Column(Float)
    detected_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

# --- 2. SECURITY SETUP ---
SECRET_KEY = "super_secret_blendbreaker_key"
ALGORITHM = "HS256"
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

def get_password_hash(password):
    pwd_bytes = password.encode('utf-8')[:72]
    return bcrypt.hashpw(pwd_bytes, bcrypt.gensalt()).decode('utf-8')

def verify_password(plain_password, hashed_password):
    pwd_bytes = plain_password.encode('utf-8')[:72]
    return bcrypt.checkpw(pwd_bytes, hashed_password.encode('utf-8'))

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=60)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None: raise HTTPException(status_code=401, detail="Invalid token")
        user = db.query(User).filter(User.email == email).first()
        if user is None: raise HTTPException(status_code=401, detail="User not found")
        return user
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# --- 3. APP & MODELS LOADING ---
app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# Yahan hum dono models load kar rahe hain (Ensure karein ki dono files folder me hain)
DET_MODEL_PATH = os.path.join(os.path.dirname(__file__), "detection_best.pt")
SEG_MODEL_PATH = os.path.join(os.path.dirname(__file__), "segmentation_best.pt")

det_model = YOLO(DET_MODEL_PATH) if os.path.exists(DET_MODEL_PATH) else None
seg_model = YOLO(SEG_MODEL_PATH) if os.path.exists(SEG_MODEL_PATH) else None

# --- 4. PYDANTIC MODELS ---
class UserSignup(BaseModel):
    name: str
    email: str
    gender: str
    password: str

class SaveHistoryRequest(BaseModel):
    image_data: str
    confidence: float

# --- 5. ROUTES ---

@app.post("/signup")
def signup(user: UserSignup, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    new_user = User(
        name=user.name, 
        email=user.email, 
        gender=user.gender, 
        hashed_password=get_password_hash(user.password)
    )
    db.add(new_user)
    db.commit()
    return {"message": "User created successfully"}

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer", "name": user.name, "email": user.email}

# Naya /predict endpoint jo frontend se mode (detection/segmentation) accept karega
@app.post("/predict")
async def predict(
    file: UploadFile = File(...), 
    mode: str = Form("detection"), # Default detection
    current_user: User = Depends(get_current_user)
):
    file_location = f"temp_{file.filename}"
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    original_img = cv2.imread(file_location)
    if original_img is None:
        os.remove(file_location)
        raise HTTPException(status_code=400, detail="Invalid image")
        
    h, w = original_img.shape[:2]
    
    # Mode ke hisaab se model select karein
    active_model = det_model if mode == "detection" else seg_model
    
    if not active_model:
        os.remove(file_location)
        raise HTTPException(status_code=500, detail=f"{mode} model not loaded. Check .pt files.")

    results = active_model(file_location)
    result = results[0] if results else None
    
    confidence = 0.0
    x, y, w_box, h_box = 0, 0, 0, 0
    mask_base64 = None
    status = "No Object Detected"

    if result and len(result.boxes) > 0 and result.boxes[0].conf[0].item() > 0.1:
        box = result.boxes[0]
        x, y, w_box, h_box = box.xywhn[0].tolist()
        confidence = box.conf[0].item()
        status = "Camouflaged Object Detected"
        
        # Agar Segmentation mode hai aur mask available hai
        if mode == "segmentation" and result.masks is not None:
            mask_data = result.masks.data[0].cpu().numpy()
            mask_resized = cv2.resize(mask_data, (w, h))
            mask_binary = (mask_resized > 0.5).astype('uint8') * 255
            _, buffer = cv2.imencode('.png', mask_binary)
            mask_base64 = base64.b64encode(buffer).decode('utf-8')

    # Image draw karein
    img_to_save = original_img.copy()
    if confidence > 0:
        cv2.rectangle(img_to_save, (int((x - w_box/2)*w), int((y - h_box/2)*h)), 
                      (int((x + w_box/2)*w), int((y + h_box/2)*h)), (0, 255, 0), 3)
                      
    _, img_buffer = cv2.imencode('.jpg', img_to_save)
    saved_img_base64 = base64.b64encode(img_buffer).decode('utf-8')

    os.remove(file_location)
    
    return {
        "status": status,
        "confidence": round(confidence * 100),
        "boundingBox": {"x": x - (w_box/2), "y": y - (h_box/2), "width": w_box, "height": h_box} if confidence > 0 else None,
        "maskBase64": f"data:image/png;base64,{mask_base64}" if mask_base64 else None,
        "saved_image_data": f"data:image/jpeg;base64,{saved_img_base64}"
    }

@app.post("/save_detection")
def save_detection(data: SaveHistoryRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    new_entry = DetectionHistory(
        email=current_user.email,
        image_data=data.image_data,
        confidence=data.confidence
    )
    db.add(new_entry)
    db.commit()
    return {"message": "Saved to history successfully"}

@app.get("/history")
def get_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    history = db.query(DetectionHistory).filter(DetectionHistory.email == current_user.email).order_by(DetectionHistory.id.desc()).all()
    return [{"id": h.id, "image": h.image_data, "confidence": h.confidence, "date": h.detected_at} for h in history]

@app.get("/examples")
def get_examples(db: Session = Depends(get_db)):
    history = db.query(DetectionHistory).order_by(DetectionHistory.id.desc()).limit(12).all()
    return [{"id": h.id, "image": h.image_data, "confidence": h.confidence} for h in history]

@app.delete("/history/{item_id}")
def delete_history(item_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(DetectionHistory).filter(DetectionHistory.id == item_id, DetectionHistory.email == current_user.email).first()
    if not item: raise HTTPException(status_code=404, detail="Item not found")
    db.delete(item)
    db.commit()
    return {"message": "Deleted successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
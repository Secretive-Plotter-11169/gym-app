from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from db.database import get_db
from models.models import User, Workout, Exercise
from utils.utils import get_password_hash, verify_password, format_error_response
from pydantic import BaseModel
from typing import List

router = APIRouter(prefix="/api", tags=["API"])

# ==================== Pydantic Models (for request/response) ====================

class UserCreate(BaseModel):
    name: str
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    is_active: bool
    
    class Config:
        from_attributes = True

class WorkoutCreate(BaseModel):
    title: str
    duration_minutes: int
    calories_burned: float = None
    intensity: str = None

class WorkoutResponse(BaseModel):
    id: int
    user_id: int
    title: str
    duration_minutes: int
    calories_burned: float = None
    intensity: str = None
    
    class Config:
        from_attributes = True

class ExerciseCreate(BaseModel):
    name: str
    sets: int = None
    reps: int = None
    weight_kg: float = None
    notes: str = None

class ExerciseResponse(BaseModel):
    id: int
    workout_id: int
    name: str
    sets: int = None
    reps: int = None
    weight_kg: float = None
    notes: str = None
    
    class Config:
        from_attributes = True

# ==================== User Endpoints ====================

@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """
    Create a new user.
    """
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user with hashed password
    hashed_password = get_password_hash(user.password)
    db_user = User(
        name=user.name,
        email=user.email,
        password_hash=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@router.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """
    Get a specific user by ID.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@router.get("/users", response_model=List[UserResponse])
def list_users(db: Session = Depends(get_db)):
    """
    List all users.
    """
    return db.query(User).all()


# ==================== Workout Endpoints ====================

@router.post("/workouts", response_model=WorkoutResponse, status_code=status.HTTP_201_CREATED)
def create_workout(
    user_id: int,
    workout: WorkoutCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new workout for a user.
    """
    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    db_workout = Workout(
        user_id=user_id,
        title=workout.title,
        duration_minutes=workout.duration_minutes,
        calories_burned=workout.calories_burned,
        intensity=workout.intensity
    )
    db.add(db_workout)
    db.commit()
    db.refresh(db_workout)
    return db_workout


@router.get("/workouts/{workout_id}", response_model=WorkoutResponse)
def get_workout(workout_id: int, db: Session = Depends(get_db)):
    """
    Get a specific workout by ID.
    """
    workout = db.query(Workout).filter(Workout.id == workout_id).first()
    if not workout:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found"
        )
    return workout


@router.get("/users/{user_id}/workouts", response_model=List[WorkoutResponse])
def get_user_workouts(user_id: int, db: Session = Depends(get_db)):
    """
    Get all workouts for a specific user.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return db.query(Workout).filter(Workout.user_id == user_id).all()


# ==================== Exercise Endpoints ====================

@router.post("/exercises", response_model=ExerciseResponse, status_code=status.HTTP_201_CREATED)
def create_exercise(
    workout_id: int,
    exercise: ExerciseCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new exercise for a workout.
    """
    # Verify workout exists
    workout = db.query(Workout).filter(Workout.id == workout_id).first()
    if not workout:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found"
        )
    
    db_exercise = Exercise(
        workout_id=workout_id,
        name=exercise.name,
        sets=exercise.sets,
        reps=exercise.reps,
        weight_kg=exercise.weight_kg,
        notes=exercise.notes
    )
    db.add(db_exercise)
    db.commit()
    db.refresh(db_exercise)
    return db_exercise


@router.get("/workouts/{workout_id}/exercises", response_model=List[ExerciseResponse])
def get_workout_exercises(workout_id: int, db: Session = Depends(get_db)):
    """
    Get all exercises for a specific workout.
    """
    workout = db.query(Workout).filter(Workout.id == workout_id).first()
    if not workout:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found"
        )
    
    return db.query(Exercise).filter(Exercise.workout_id == workout_id).all()


# ==================== Health Check ====================

@router.get("/health")
def health_check():
    """
    Simple health check endpoint.
    Use this to verify the API is running.
    """
    return {"status": "healthy", "message": "FastAPI backend is running"}

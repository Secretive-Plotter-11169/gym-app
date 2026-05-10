# Fit1 Project - Complete Technical Implementation Guide

## 📖 Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Backend Implementation](#backend-implementation)
3. [Frontend Implementation](#frontend-implementation)
4. [How Everything Works Together](#how-everything-works-together)
5. [Data Flow Examples](#data-flow-examples)
6. [Database Schema](#database-schema)
7. [Error Handling](#error-handling)

---

## Architecture Overview

### **Technology Stack**

**Frontend:**
- **Expo**: React Native framework for cross-platform mobile development
- **TypeScript**: Type-safe JavaScript for better code quality
- **Axios**: HTTP client for API requests with built-in interceptors

**Backend:**
- **FastAPI**: Modern Python web framework with automatic documentation
- **SQLAlchemy**: ORM for database operations
- **PostgreSQL**: Robust relational database
- **Uvicorn**: ASGI server to run FastAPI

**Communication:**
- **REST API**: HTTP-based API for frontend-backend communication
- **JSON**: Data format for requests/responses
- **CORS**: Cross-Origin Resource Sharing for cross-domain requests

---

## Backend Implementation

### **1. Configuration Management (`config.py`)**

```python
# Loads environment variables from .env file
class Settings(BaseSettings):
    database_url: str  # PostgreSQL connection string
    api_host: str      # Where API listens (0.0.0.0 = all interfaces)
    api_port: int      # Port (8000)
    api_debug: bool    # Enable debug mode and hot reload
    frontend_url: str  # Frontend URL for CORS
```

**Why it matters:**
- Keeps sensitive data (passwords) out of source code
- Allows different configurations for development/production
- `@lru_cache()` ensures settings are loaded only once

---

### **2. Database Connection (`db/database.py`)**

```python
engine = create_engine(
    settings.database_url,
    echo=settings.api_debug,      # Log all SQL queries
    pool_pre_ping=True             # Check connection before using
)

SessionLocal = sessionmaker(...)   # Factory to create database sessions

def get_db():
    # FastAPI dependency that provides database session
    # Automatically closes after request is done
    db = SessionLocal()
    try:
        yield db  # Give session to route handler
    finally:
        db.close()
```

**Key Concepts:**
- **Connection Pool**: Manages multiple database connections efficiently
- **Sessions**: Each request gets its own database session
- **Dependency Injection**: FastAPI automatically injects `db` into routes
- **Automatic Cleanup**: `finally` block ensures connections are returned to pool

---

### **3. Database Models (`models/models.py`)**

```python
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)      # Auto-increment ID
    name = Column(String, nullable=False)       # Required
    email = Column(String, unique=True)         # No duplicates
    password_hash = Column(String)               # Never store plain password
    is_active = Column(Boolean, default=True)   # Soft delete support
    created_at = Column(DateTime, server_default=func.now())  # Auto timestamp
    updated_at = Column(DateTime, onupdate=func.now())        # Auto update
```

**How it works:**
- SQLAlchemy converts Python class to database table
- `Column` definitions become table columns
- `server_default=func.now()` means database sets the timestamp (not Python)
- `is_active` allows soft deletes (mark as inactive instead of deleting)

**Relationships between models:**
- **User** → has many **Workouts** (1-to-many)
- **Workout** → has many **Exercises** (1-to-many)

---

### **4. API Routes (`routes/api.py`)**

#### **Pydantic Models (Request/Response Validation)**

```python
class UserCreate(BaseModel):
    name: str
    email: str
    password: str

# This tells FastAPI:
# - Validate incoming JSON matches these fields
# - Return response as JSON with matching fields
# - Generate API documentation automatically
```

#### **Route Examples**

```python
@router.post("/api/users", response_model=UserResponse, status_code=201)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    # FastAPI automatically:
    # 1. Validates user JSON matches UserCreate schema
    # 2. Converts JSON to UserCreate object
    # 3. Calls this function with user object and db session
    
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Hash password (never store plain passwords!)
    hashed_password = get_password_hash(user.password)
    
    # Create database record
    db_user = User(
        name=user.name,
        email=user.email,
        password_hash=hashed_password
    )
    db.add(db_user)      # Stage the change
    db.commit()          # Actually save to database
    db.refresh(db_user)  # Reload from DB to get auto-generated ID
    
    return db_user  # FastAPI converts to JSON matching UserResponse
```

**Status Codes:**
- `200`: Success (GET, PUT, PATCH)
- `201`: Created (POST)
- `204`: No Content (DELETE)
- `400`: Bad Request (validation error)
- `401`: Unauthorized (need login)
- `404`: Not Found
- `500`: Server Error

---

### **5. Main Application (`main.py`)**

```python
app = FastAPI()

# Add CORS middleware to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8081"],  # Your frontend
    allow_credentials=True,
    allow_methods=["*"],                       # Allow GET, POST, etc.
    allow_headers=["*"],                       # Allow all headers
)

# Include all routes from routes/api.py
app.include_router(router)

# Startup event
@app.on_event("startup")
async def startup():
    print("API is starting...")
    # Good place to initialize database, load caches, etc.
```

**CORS Explanation:**
- **Problem**: Browser security prevents cross-domain requests
- **Solution**: Server tells browser "Yes, http://localhost:8081 can access me"
- **In production**: Change to your actual domain

---

## Frontend Implementation

### **1. API Configuration (`src/config/apiConfig.ts`)**

```typescript
// Detect if we're in development or production
const isDevelopment = __DEV__;  // Expo's development flag

// Different API URLs for different environments:
// - Android emulator: 10.0.2.2 (special IP that means "host machine")
// - iOS simulator: localhost
// - Physical device: your computer's IP (e.g., 192.168.1.100)
// - Production: your actual server domain

export const API_BASE_URL = isDevelopment
  ? "http://10.0.2.2:8000"
  : "https://api.yourdomain.com";

export const API_ENDPOINTS = {
  HEALTH: "/api/health",
  USERS: "/api/users",
  USER_DETAIL: (id) => `/api/users/${id}`,  // Template function
  // ...
};
```

**Why multiple URLs?**
- Android emulator can't use localhost (it's inside a VM)
- 10.0.2.2 is special address that routes to host machine
- iOS simulator can use localhost
- Physical devices need actual IP address
- Production needs real domain

---

### **2. API Service (`src/services/api.ts`)**

```typescript
// Create axios instance with default config
const apiClient = axios.create({
  baseURL: API_BASE_URL,           // Prepend to all URLs
  timeout: 10000,                  // 10 second timeout
  headers: { "Content-Type": "application/json" }
});

// Request interceptor runs before sending request
apiClient.interceptors.request.use((config) => {
  console.log("API Request:", config.method, config.url);
  // Could add authentication token here:
  // const token = await AsyncStorage.getItem("token");
  // config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// Response interceptor runs after receiving response
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error("API Error:", error.response?.status);
    // Handle different error codes:
    if (error.response?.status === 401) {
      // Unauthorized - send to login
    }
    return Promise.reject(error);
  }
);
```

**Interceptors Explanation:**
- **Request Interceptor**: Modify outgoing request (add auth token, logging)
- **Response Interceptor**: Handle response or error (error logging, token refresh)
- Runs for every request/response automatically

---

### **3. Using the API in Components**

```typescript
import { createUser, getUserWorkouts } from './src/services/api';

export default function SignUpScreen() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSignUp = async () => {
    if (!name || !email || !password) {
      setError("All fields required");
      return;
    }

    setLoading(true);
    setError("");

    try {
      // Call API function (already typed with TypeScript)
      const user = await createUser(name, email, password);
      
      // Save user data
      await AsyncStorage.setItem("user_id", String(user.id));
      
      // Navigate to home screen
      navigation.navigate("Home");
    } catch (err) {
      // Error handling
      if (axios.isAxiosError(err)) {
        setError(err.response?.data?.detail || "Signup failed");
      } else {
        setError("Network error");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <View>
      {error && <Text style={{ color: "red" }}>{error}</Text>}
      <TextInput 
        value={name} 
        onChangeText={setName}
        editable={!loading}
      />
      <TextInput 
        value={email} 
        onChangeText={setEmail}
        editable={!loading}
      />
      <TextInput 
        value={password} 
        onChangeText={setPassword}
        secureTextEntry
        editable={!loading}
      />
      <Button 
        title={loading ? "Signing up..." : "Sign Up"}
        onPress={handleSignUp}
        disabled={loading}
      />
    </View>
  );
}
```

---

## How Everything Works Together

### **Complete Request Flow**

```
1. USER ACTION (Mobile App)
   └─ User taps "Create Workout" button

2. FRONTEND PROCESSING
   └─ React component calls: createWorkout(userId, "Running", 30)

3. API SERVICE
   ├─ Axios creates HTTP request:
   │  POST /api/workouts
   │  Body: { "title": "Running", "duration_minutes": 30 }
   │  Query: user_id=1
   │
   └─ Request interceptor adds logging

4. NETWORK TRANSMISSION
   └─ HTTPS request sent to http://10.0.2.2:8000

5. BACKEND - FASTAPI
   ├─ CORS middleware checks if request is allowed
   ├─ Router matches endpoint: POST /api/workouts
   ├─ Validates request body against WorkoutCreate schema
   │
   └─ Calls create_workout() function

6. BACKEND - DATABASE
   ├─ get_db() provides database session
   ├─ SQLAlchemy checks if user_id=1 exists
   ├─ Creates Workout object:
   │  INSERT INTO workouts (user_id, title, duration_minutes, ...)
   │  VALUES (1, 'Running', 30, ...)
   │
   └─ Returns created workout with ID=5

7. BACKEND - RESPONSE
   ├─ Convert Workout object to WorkoutResponse
   └─ Return JSON:
      {
        "id": 5,
        "user_id": 1,
        "title": "Running",
        "duration_minutes": 30,
        "calories_burned": null,
        "intensity": null
      }

8. FRONTEND - RESPONSE HANDLING
   ├─ Response interceptor logs success
   ├─ Component receives workout object:
   │  { id: 5, user_id: 1, ... }
   │
   └─ Update UI to show new workout

9. DISPLAY
   └─ User sees "Workout created: Running - 30 min"
```

---

## Data Flow Examples

### **Example 1: User Registration → Database → App**

```
Step 1: User enters data in app
────────────────────────────────
Name: "Alice Johnson"
Email: "alice@example.com"
Password: "SecurePass123"


Step 2: Frontend sends request
───────────────────────────────
POST http://10.0.2.2:8000/api/users
{
  "name": "Alice Johnson",
  "email": "alice@example.com",
  "password": "SecurePass123"
}


Step 3: Backend validates & processes
─────────────────────────────────────
✓ Check if email already exists
✓ Hash password: "SecurePass123" → "a1b2c3d4..."
✓ Create User object
✓ Save to database


Step 4: Database operation
──────────────────────────
INSERT INTO users (name, email, password_hash, is_active, created_at)
VALUES (
  'Alice Johnson',
  'alice@example.com',
  'a1b2c3d4...',
  true,
  2024-01-15 10:30:45
)
RETURNING id;  -- Returns: 7


Step 5: Backend returns response
────────────────────────────────
{
  "id": 7,
  "name": "Alice Johnson",
  "email": "alice@example.com",
  "is_active": true
}


Step 6: Frontend receives & stores
──────────────────────────────────
const user = {
  id: 7,
  name: "Alice Johnson",
  email: "alice@example.com",
  is_active: true
}

// Save user ID for future requests
await AsyncStorage.setItem("user_id", "7");

// Navigate to home
navigation.navigate("Home");


Result: User is registered and logged in ✓
```

---

### **Example 2: Create Workout with Exercises**

```
Frontend Call:
──────────────
const workout = await createWorkout(7, "Gym Session", 60, 500, "high");
const exercises = [
  { name: "Squats", sets: 4, reps: 8, weight_kg: 80 },
  { name: "Bench Press", sets: 4, reps: 8, weight_kg: 100 },
];
for (let ex of exercises) {
  await createExercise(workout.id, ex.name, ex.sets, ex.reps, ex.weight_kg);
}


Backend Processing:
───────────────────
1. Create workout in database
   INSERT INTO workouts (user_id, title, duration_minutes, calories_burned, intensity)
   RETURNS: { "id": 12, "user_id": 7, ... }

2. For each exercise:
   INSERT INTO exercises (workout_id, name, sets, reps, weight_kg)
   VALUES (12, "Squats", 4, 8, 80)
   INSERT INTO exercises (workout_id, name, sets, reps, weight_kg)
   VALUES (12, "Bench Press", 4, 8, 100)


Database State:
───────────────
workouts table:
┌────┬─────────┬──────────────┬──────────┐
│ id │ user_id │ title        │ duration │
├────┼─────────┼──────────────┼──────────┤
│ 12 │ 7       │ Gym Session  │ 60       │
└────┴─────────┴──────────────┴──────────┘

exercises table:
┌────┬────────────┬───────────────┬──────┬──────┬──────┐
│ id │ workout_id │ name          │ sets │ reps │ wgt  │
├────┼────────────┼───────────────┼──────┼──────┼──────┤
│ 45 │ 12         │ Squats        │ 4    │ 8    │ 80   │
│ 46 │ 12         │ Bench Press   │ 4    │ 8    │ 100  │
└────┴────────────┴───────────────┴──────┴──────┴──────┘


Frontend Result:
────────────────
workout = { id: 12, user_id: 7, title: "Gym Session", ... }
exercises = [
  { id: 45, workout_id: 12, name: "Squats", ... },
  { id: 46, workout_id: 12, name: "Bench Press", ... }
]

Display: "Gym Session created with 2 exercises ✓"
```

---

## Database Schema

```
┌─────────────────────────────────┐
│ users                           │
├─────────────────────────────────┤
│ id (PK)                         │  ← Primary Key (Auto-increment)
│ name (String)                   │
│ email (String, UNIQUE)          │
│ password_hash (String)          │
│ is_active (Boolean)             │
│ created_at (DateTime)           │  ← Auto-set on creation
│ updated_at (DateTime)           │  ← Auto-update
└─────────────────────────────────┘
         │
         │ 1-to-Many
         │
         ▼
┌─────────────────────────────────┐
│ workouts                        │
├─────────────────────────────────┤
│ id (PK)                         │
│ user_id (FK) ──────────────┐    │
│ title (String)             │    │
│ duration_minutes (Integer) │    │
│ calories_burned (Float)    │    │
│ intensity (String)         │    │
│ created_at (DateTime)      │    │
│ updated_at (DateTime)      │    │
└─────────────────────────────────┘
         │
         │ 1-to-Many
         │
         ▼
┌─────────────────────────────────┐
│ exercises                       │
├─────────────────────────────────┤
│ id (PK)                         │
│ workout_id (FK) ────────────┐   │
│ name (String)               │   │
│ sets (Integer)              │   │
│ reps (Integer)              │   │
│ weight_kg (Float)           │   │
│ notes (String)              │   │
│ created_at (DateTime)       │   │
└─────────────────────────────────┘

Legend:
PK = Primary Key (unique identifier for each row)
FK = Foreign Key (reference to another table)
```

---

## Error Handling

### **Frontend Error Handling Pattern**

```typescript
try {
  const result = await apiFunction();
  // Handle success
} catch (error) {
  // Check if it's an Axios error
  if (axios.isAxiosError(error)) {
    const status = error.response?.status;
    
    switch (status) {
      case 400:
        // Bad request (validation error)
        setError(error.response.data.detail);
        break;
      case 401:
        // Unauthorized (need to login again)
        navigation.navigate("Login");
        break;
      case 404:
        // Not found
        setError("Resource not found");
        break;
      case 500:
        // Server error
        setError("Server error. Please try again later");
        break;
      default:
        setError("Unknown error");
    }
  } else {
    // Network error or other issue
    setError("Network error");
  }
}
```

### **Backend Error Response Pattern**

```python
# Validation error
if not email:
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Email is required"
    )

# Not found
if not user:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="User not found"
    )

# Already exists
if existing_user:
    raise HTTPException(
        status_code=status.HTTP_409_CONFLICT,  # Conflict
        detail="Email already registered"
    )

# Unauthorized
if user.password_hash != hashed_input:
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid password"
    )
```

---

## Summary: How Everything Works Together

1. **User interacts** with mobile app (button tap, form submission)
2. **React component** calls API service function (e.g., `createUser()`)
3. **API service** (Axios) creates HTTP request and sends to FastAPI backend
4. **FastAPI** receives request, validates data, calls route handler
5. **Database session** is injected into route handler via `get_db()`
6. **SQLAlchemy ORM** converts operations into SQL and executes against PostgreSQL
7. **Database** stores/retrieves data and returns results
8. **FastAPI** converts results to JSON response
9. **API service** receives response, runs response interceptor
10. **React component** receives data and updates UI
11. **User** sees the result on their screen

**All with proper error handling, type safety, and clean separation of concerns!**

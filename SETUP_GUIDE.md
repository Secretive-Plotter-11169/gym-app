# Fit1 - Expo + FastAPI Integration Guide

## 📋 Overview

This project connects your Expo React Native frontend with a FastAPI Python backend to create a complete fitness tracking application. Here's how everything works together:

### **Architecture**
```
┌─────────────────────────────────────────────────────────────┐
│  Expo React Native Frontend (Mobile App)                    │
│  - Runs on Android, iOS, or Web                             │
│  - Uses axios to make HTTP requests to FastAPI             │
│  - Manages user interface and state                         │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP Requests
                       │ (REST API calls)
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  FastAPI Backend (Python)                                   │
│  - Runs on http://localhost:8000                            │
│  - Manages business logic                                   │
│  - Handles database operations                              │
│  - Provides REST API endpoints                              │
└──────────────────────┬──────────────────────────────────────┘
                       │ SQL Queries
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  PostgreSQL Database                                        │
│  - Stores all application data                              │
│  - Tables: users, workouts, exercises                       │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 **Step 1: Setup PostgreSQL Database**

### On Windows:
1. Download PostgreSQL from https://www.postgresql.org/download/windows/
2. Install with default settings (remember the password you set for `postgres`)
3. After installation, open pgAdmin (password manager that comes with PostgreSQL)
4. Create a new database:
   - Right-click "Databases" → "Create" → "Database"
   - Name: `fit1_db`
   - Click Save

### Verify PostgreSQL is running:
```powershell
psql -U postgres -c "SELECT 1"
```

---

## 🐍 **Step 2: Setup Python Backend**

### Create and Activate Virtual Environment:

```powershell
# Navigate to fit1 directory
cd "C:\Users\ayuke\Desktop\Prototypes\react prototypes\RNP\fit1"

# Create virtual environment
python -m venv venv

# Activate it (you'll see (venv) in your terminal)
.\venv\Scripts\activate
```

### Install Dependencies:

```powershell
# Make sure you're in the fit1 directory with (venv) active
pip install -r Backend/requirements.txt
```

### Setup Environment Variables:

```powershell
# Create .env file in Backend directory
cd Backend

# Copy the template
Copy-Item ".env.example" ".env"

# Edit .env with your PostgreSQL password:
# Open Backend/.env and update:
# DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/fit1_db
```

Example `.env` file:
```
DATABASE_URL=postgresql://postgres:mypassword123@localhost:5432/fit1_db
API_HOST=0.0.0.0
API_PORT=8000
API_DEBUG=True
FRONTEND_URL=http://localhost:8081
```

### Run the Backend:

```powershell
# From Backend directory (make sure (venv) is active)
python main.py
```

You should see:
```
Fit1 API is starting...
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Test the API:
- Open browser: http://localhost:8000/docs (Swagger UI)
- You'll see all available endpoints
- Test health check: http://localhost:8000/api/health

---

## ⚛️ **Step 3: Setup React Native Frontend**

### Open a NEW terminal (keep backend running in first terminal)

```powershell
# Navigate to fit1 directory
cd "C:\Users\ayuke\Desktop\Prototypes\react prototypes\RNP\fit1"

# Install frontend dependencies
npm install

# or if you prefer yarn
yarn install
```

### Start the Expo Development Server:

```powershell
npm start
# or
yarn start
```

You should see:
```
> Expo Go app is ready to receive connections
Press 's' for Android
Press 'i' for iOS
Press 'w' for web
```

---

## 🔌 **How Frontend Communicates with Backend**

### **Step-by-step example: Creating a User**

1. **User clicks "Sign Up" button in app**
   ```javascript
   // In your component
   import { createUser } from './src/services/api';
   
   const handleSignUp = async () => {
     try {
       const user = await createUser("John Doe", "john@example.com", "password123");
       console.log("User created:", user);
     } catch (error) {
       console.error("Error creating user:", error);
     }
   };
   ```

2. **API service builds HTTP request**
   ```javascript
   // src/services/api.ts - createUser function
   POST http://10.0.2.2:8000/api/users  // Android emulator
   // or http://localhost:8000/api/users (iOS simulator)
   
   Body:
   {
     "name": "John Doe",
     "email": "john@example.com",
     "password": "password123"
   }
   ```

3. **FastAPI backend processes request**
   ```python
   # Backend/routes/api.py
   @router.post("/api/users")
   def create_user(user: UserCreate, db: Session = Depends(get_db)):
     # 1. Checks if email already exists
     # 2. Hashes the password
     # 3. Saves user to PostgreSQL database
     # 4. Returns created user
   ```

4. **Database stores data**
   ```sql
   INSERT INTO users (name, email, password_hash, is_active)
   VALUES ('John Doe', 'john@example.com', 'hashed_password', true)
   ```

5. **Backend sends response**
   ```json
   {
     "id": 1,
     "name": "John Doe",
     "email": "john@example.com",
     "is_active": true
   }
   ```

6. **Frontend displays result**
   ```javascript
   console.log("User created:", { id: 1, name: "John Doe", ... })
   ```

---

## 📁 **File Structure & Purposes**

### **Backend Files**

| File | Purpose |
|------|---------|
| `main.py` | FastAPI app initialization, CORS setup, route registration |
| `config.py` | Environment variables and settings management |
| `db/database.py` | Database connection, session management, table creation |
| `models/models.py` | SQLAlchemy database models (User, Workout, Exercise) |
| `routes/api.py` | All API endpoints (CRUD operations) |
| `utils/utils.py` | Helper functions (password hashing, error formatting) |
| `requirements.txt` | Python package dependencies |
| `.env` | Your local configuration (database password, ports, etc.) |

### **Frontend Files**

| File | Purpose |
|------|---------|
| `src/config/apiConfig.ts` | API base URL, endpoints, error messages |
| `src/services/api.ts` | Axios client, HTTP methods for backend communication |
| `package.json` | Node.js dependencies (includes axios) |

---

## 🔑 **Key Concepts Explained**

### **1. CORS (Cross-Origin Resource Sharing)**
- Allows your frontend (http://localhost:8081) to communicate with backend (http://localhost:8000)
- Configured in `main.py`:
  ```python
  origins = [
      "http://localhost:8081",  # Expo development
      "http://localhost:8000",  # Alternative
  ]
  ```

### **2. Dependency Injection (FastAPI)**
- `get_db` function provides database session to routes:
  ```python
  def create_user(user: UserCreate, db: Session = Depends(get_db)):
      # db is automatically provided and closed after request
  ```

### **3. Pydantic Models**
- Define data validation and serialization:
  ```python
  class UserCreate(BaseModel):
      name: str
      email: str
      password: str
  ```
- Automatically converts JSON → Python objects
- Validates data types and required fields

### **4. SQLAlchemy ORM**
- Object-relational mapping for database:
  ```python
  user = db.query(User).filter(User.id == user_id).first()
  # SQL: SELECT * FROM users WHERE id = user_id LIMIT 1
  ```

### **5. Axios Interceptors**
- Run code before/after every request:
  ```javascript
  // Log all requests
  apiClient.interceptors.request.use((config) => {
    console.log("API Request:", config.method, config.url);
    return config;
  });
  ```

---

## 🧪 **Testing the Full Integration**

### **1. Test with Swagger UI**
- Backend running? Open: http://localhost:8000/docs
- Try "Create User" endpoint
- Check if user appears in PostgreSQL

### **2. Test from Expo App**
```javascript
import { healthCheck, createUser } from './src/services/api';

export default function App() {
  const testConnection = async () => {
    try {
      // Test 1: Health check
      const health = await healthCheck();
      console.log("✓ Backend is running:", health);
      
      // Test 2: Create user
      const user = await createUser("Test User", "test@example.com", "password");
      console.log("✓ User created:", user);
    } catch (error) {
      console.error("✗ Error:", error);
    }
  };
  
  return (
    <View>
      <Button title="Test Connection" onPress={testConnection} />
    </View>
  );
}
```

### **3. Verify Database**
```powershell
# In new terminal
psql -U postgres -d fit1_db

# Inside psql:
SELECT * FROM users;
SELECT * FROM workouts;
SELECT * FROM exercises;
```

---

## 🛠️ **Troubleshooting**

### **Error: "Cannot connect to database"**
```
❌ ERROR: (psycopg2.OperationalError) could not connect to server
```
**Solution:**
- Check PostgreSQL is running
- Verify DATABASE_URL in `.env` is correct
- Check password is correct

### **Error: "Network Error. Please check your connection"**
```
❌ Error: connect ECONNREFUSED 10.0.2.2:8000
```
**Solution:**
- Backend is not running. Start it with: `python main.py`
- If on iOS simulator, change `apiConfig.ts`:
  ```javascript
  // Change from: "http://10.0.2.2:8000"
  // To: "http://localhost:8000"
  ```

### **Error: "CORS policy"**
```
❌ Access to XMLHttpRequest has been blocked by CORS policy
```
**Solution:**
- Make sure your frontend URL is in `main.py` origins list
- Restart the backend server

### **Error: Module not found**
```
❌ ModuleNotFoundError: No module named 'fastapi'
```
**Solution:**
```powershell
# Make sure (venv) is activated
.\venv\Scripts\activate
pip install -r Backend/requirements.txt
```

---

## 📚 **API Endpoints Reference**

### **Health Check**
```
GET /api/health
Response: { "status": "healthy", "message": "FastAPI backend is running" }
```

### **User Endpoints**
```
POST   /api/users                    - Create user
GET    /api/users                    - List all users
GET    /api/users/{user_id}         - Get specific user
```

### **Workout Endpoints**
```
POST   /api/workouts               - Create workout (requires user_id as query param)
GET    /api/workouts/{workout_id}  - Get specific workout
GET    /api/users/{user_id}/workouts - Get all workouts for user
```

### **Exercise Endpoints**
```
POST   /api/exercises                          - Create exercise (requires workout_id)
GET    /api/workouts/{workout_id}/exercises   - Get all exercises in workout
```

---

## ✅ **Deployment Checklist**

Before going to production:

- [ ] Change `API_DEBUG = False` in `.env`
- [ ] Use strong database password
- [ ] Deploy backend to a cloud server (Heroku, Railway, AWS)
- [ ] Update `API_BASE_URL` in frontend to production URL
- [ ] Add proper authentication (JWT tokens)
- [ ] Add input validation and error handling
- [ ] Enable HTTPS for production
- [ ] Setup database backups
- [ ] Monitor API performance

---

## 📞 **Quick Reference Commands**

```powershell
# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies
pip install -r Backend/requirements.txt

# Run backend
python Backend/main.py

# Run frontend
npm start

# Install frontend packages
npm install

# Check database
psql -U postgres -d fit1_db
```

---

## 🎯 **Next Steps**

1. ✅ Setup PostgreSQL
2. ✅ Setup Python backend virtual environment
3. ✅ Start FastAPI server
4. ✅ Install frontend dependencies
5. ✅ Start Expo development server
6. ✅ Test endpoints in Swagger UI
7. ✅ Test from your mobile app
8. Build your app features!

---

**Your Expo + FastAPI setup is complete! 🎉**

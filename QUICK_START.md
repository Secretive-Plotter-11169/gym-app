# Fit1 Project - Quick Start Guide 🚀

## 📋 Prerequisites
- PostgreSQL installed and running
- Node.js and npm installed
- Python 3.8+ installed

---

## ⚡ Quick Start (5 Minutes)

### **Terminal 1: Backend Setup**

```powershell
# Navigate to fit1 directory
cd "C:\Users\ayuke\Desktop\Prototypes\react prototypes\RNP\fit1"

# Create Python virtual environment
python -m venv venv

# Activate virtual environment (you should see (venv) prefix)
.\venv\Scripts\activate

# Install Python dependencies
pip install -r Backend/requirements.txt

# Create .env file (copy from example and add your database password)
cd Backend
Copy-Item ".env.example" ".env"

# Edit .env file and update DATABASE_URL with your PostgreSQL password
# Example: DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/fit1_db

# Start FastAPI backend
python main.py
```

**Expected output**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

✅ Backend is running! Keep this terminal open.

---

### **Terminal 2: Frontend Setup**

```powershell
# Open a NEW terminal (keep Terminal 1 running)

# Navigate to fit1 directory
cd "C:\Users\ayuke\Desktop\Prototypes\react prototypes\RNP\fit1"

# Install frontend dependencies
npm install

# Start Expo development server
npm start
```

**Expected output**:
```
> Expo Go app is ready to receive connections
Press 's' for Android
Press 'i' for iOS
Press 'w' for web
```

✅ Frontend is ready! Keep this terminal open.

---

### **Terminal 3: Test Everything**

```powershell
# Open a THIRD terminal

# Test backend is running
curl http://localhost:8000/api/health

# Should return:
# {"status":"healthy","message":"FastAPI backend is running"}
```

✅ Everything is working!

---

## 🧪 Test the Integration

### **Option 1: Use Swagger UI (Easiest)**

1. Open browser: http://localhost:8000/docs
2. Expand "POST /api/users" endpoint
3. Click "Try it out"
4. Enter test data:
   ```json
   {
     "name": "Test User",
     "email": "test@example.com",
     "password": "password123"
   }
   ```
5. Click "Execute"
6. You should see:
   ```json
   {
     "id": 1,
     "name": "Test User",
     "email": "test@example.com",
     "is_active": true
   }
   ```

✅ User was created in database!

---

### **Option 2: Test from Expo App**

Add this code to your main component:

```typescript
import { useEffect } from 'react';
import { View, Text, Button } from 'react-native';
import { healthCheck, createUser } from './src/services/api';

export default function App() {
  useEffect(() => {
    testConnection();
  }, []);

  const testConnection = async () => {
    try {
      // Test 1: Health check
      const health = await healthCheck();
      console.log("✓ Backend is running:", health);
      
      // Test 2: Create a test user
      const user = await createUser(
        "App Test", 
        "apptest@example.com", 
        "testpass123"
      );
      console.log("✓ User created:", user);
    } catch (error) {
      console.error("✗ Error:", error);
    }
  };

  return (
    <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center' }}>
      <Text>Fit1 App</Text>
      <Button title="Test Connection" onPress={testConnection} />
    </View>
  );
}
```

---

## 📊 Database Verification

### **Check if user was created**

```powershell
# Open new terminal

# Connect to database
psql -U postgres -d fit1_db

# Inside psql:
SELECT * FROM users;

# You should see your test user:
# id |    name    |        email        | is_active | created_at
# ---+------------+---------------------+-----------+--------------------
#  1 | Test User  | test@example.com    | t         | 2024-01-15 10:30:45
```

✅ Data is in database!

---

## 📱 Run on Different Platforms

### **Android Emulator**
```powershell
# In Terminal 2 (Expo):
# Press 's' for Android
```

**Important**: Android emulator uses `10.0.2.2` to refer to host machine. This is already configured in `src/config/apiConfig.ts`.

---

### **iOS Simulator**
```powershell
# In Terminal 2 (Expo):
# Press 'i' for iOS
```

**Note**: iOS simulator can use `localhost`. The config detects this automatically.

---

### **Web Browser**
```powershell
# In Terminal 2 (Expo):
# Press 'w' for web
```

Opens at http://localhost:3000 or http://localhost:8081

---

### **Physical Device**
1. Install Expo Go app on your phone
2. Find your computer's IP:
   ```powershell
   ipconfig
   # Look for "IPv4 Address" (e.g., 192.168.1.100)
   ```
3. Update `src/config/apiConfig.ts`:
   ```typescript
   export const API_BASE_URL = isDevelopment
     ? "http://192.168.1.100:8000"  // Your IP address
     : "https://api.yourdomain.com";
   ```
4. In Expo terminal, scan QR code with your phone

---

## 🔌 Common API Calls in Your App

### **Create a User (Sign Up)**
```typescript
import { createUser } from './src/services/api';

const handleSignUp = async (name, email, password) => {
  try {
    const user = await createUser(name, email, password);
    console.log("User created:", user);
    // Save user ID
    await AsyncStorage.setItem("user_id", String(user.id));
    // Navigate to home
    navigation.navigate("Home");
  } catch (error) {
    console.error("Sign up failed:", error);
  }
};
```

### **Create a Workout**
```typescript
import { createWorkout } from './src/services/api';

const handleCreateWorkout = async () => {
  try {
    const userId = await AsyncStorage.getItem("user_id");
    const workout = await createWorkout(
      parseInt(userId),
      "Morning Run",      // title
      30,                 // duration_minutes
      250,                // calories_burned
      "medium"            // intensity
    );
    console.log("Workout created:", workout);
  } catch (error) {
    console.error("Failed to create workout:", error);
  }
};
```

### **Get User's Workouts**
```typescript
import { getUserWorkouts } from './src/services/api';

const loadUserWorkouts = async () => {
  try {
    const userId = await AsyncStorage.getItem("user_id");
    const workouts = await getUserWorkouts(parseInt(userId));
    console.log("User's workouts:", workouts);
    // Display workouts in your app
  } catch (error) {
    console.error("Failed to load workouts:", error);
  }
};
```

### **Add Exercise to Workout**
```typescript
import { createExercise } from './src/services/api';

const handleAddExercise = async (workoutId) => {
  try {
    const exercise = await createExercise(
      workoutId,
      "Squats",      // name
      4,             // sets
      8,             // reps
      80             // weight_kg
    );
    console.log("Exercise added:", exercise);
  } catch (error) {
    console.error("Failed to add exercise:", error);
  }
};
```

---

## 🐛 Troubleshooting

### **"Cannot connect to database"**
```
Error: FATAL: password authentication failed for user "postgres"
```
**Fix**: Check your DATABASE_URL in Backend/.env
```
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/fit1_db
```

---

### **"Axios ERR_NETWORK"**
```
Error: connect ECONNREFUSED 10.0.2.2:8000
```
**Fix**: Backend is not running. Start it:
```powershell
# In Terminal 1:
python Backend/main.py
```

---

### **"CORS policy: blocked"**
```
Access to XMLHttpRequest blocked by CORS policy
```
**Fix**: Make sure your frontend URL is in Backend/main.py:
```python
origins = [
    "http://localhost:8081",    # Your frontend
    "http://localhost:3000",    # Alternative
]
```

---

### **"Module 'fastapi' not found"**
```
ModuleNotFoundError: No module named 'fastapi'
```
**Fix**: Install dependencies and activate virtual environment:
```powershell
.\venv\Scripts\activate
pip install -r Backend/requirements.txt
```

---

### **"Port 8000 already in use"**
```
ERROR: Address already in use ('::', 8000)
```
**Fix**: Kill the process using port 8000:
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill it (replace PID with the number)
taskkill /PID 1234 /F

# Or use a different port
python main.py --port 8001
```

---

## ✅ Verification Checklist

- [ ] PostgreSQL installed and running
- [ ] Virtual environment created: `python -m venv venv`
- [ ] Virtual environment activated: `.\venv\Scripts\activate`
- [ ] Backend dependencies installed: `pip install -r Backend/requirements.txt`
- [ ] .env file created with correct DATABASE_URL
- [ ] Backend running: `python Backend/main.py`
- [ ] Backend accessible: http://localhost:8000/api/health
- [ ] Swagger UI works: http://localhost:8000/docs
- [ ] Frontend dependencies installed: `npm install`
- [ ] Frontend running: `npm start`
- [ ] Can create user via Swagger UI
- [ ] User appears in database: `psql -U postgres -d fit1_db` → `SELECT * FROM users;`
- [ ] Frontend receives API responses (check console logs)

---

## 📚 Documentation Files

For more detailed information, see:
- **SETUP_GUIDE.md** - Complete installation and configuration guide
- **TECHNICAL_GUIDE.md** - Deep dive into how everything works
- **CHANGES_SUMMARY.md** - Summary of all files created and modified

---

## 🎯 You're Ready!

Your Expo + FastAPI integration is complete. Now you can:

1. ✅ Create users
2. ✅ Create workouts
3. ✅ Add exercises
4. ✅ Retrieve data from the database
5. ✅ Build your fitness tracking features!

---

## 💡 Pro Tips

1. **Use Swagger UI for testing**: http://localhost:8000/docs
   - Much easier than curl or Postman
   - See request/response examples
   - Try all endpoints without writing code

2. **Enable debug logging**: Set `API_DEBUG=True` in Backend/.env
   - See all SQL queries
   - Better error messages
   - Slower performance (don't use in production)

3. **Keep terminals organized**:
   - Terminal 1: Backend (python main.py)
   - Terminal 2: Frontend (npm start)
   - Terminal 3: Your terminal for other commands

4. **Check logs in both terminals**:
   - Frontend: Logs from React/Expo
   - Backend: SQL queries and API requests

5. **Use AsyncStorage for user ID**:
   ```typescript
   // Save after login/signup
   await AsyncStorage.setItem("user_id", String(user.id));
   
   // Retrieve for API calls
   const userId = await AsyncStorage.getItem("user_id");
   ```

---

**Happy coding! 🚀**

/**
 * API Service
 *
 * Handles all HTTP communication with the FastAPI backend.
 * Uses axios for making requests with better error handling and interceptors.
 */

import axios from "axios";
import { API_BASE_URL, API_CONFIG, ERROR_MESSAGES } from "../config/apiConfig";

// Create axios instance with default configuration
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: API_CONFIG.timeout,
  headers: API_CONFIG.headers,
});

// ==================== Interceptors ====================

// Request interceptor - runs before each request
apiClient.interceptors.request.use(
  (config) => {
    // You can add auth token here later
    // const token = await AsyncStorage.getItem("auth_token");
    // if (token) {
    //   config.headers.Authorization = `Bearer ${token}`;
    // }

    console.log("API Request:", config.method?.toUpperCase(), config.url);
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor - runs after each response
apiClient.interceptors.response.use(
  (response) => {
    console.log("API Response:", response.status, response.config.url);
    return response;
  },
  (error) => {
    console.error("API Error:", error.response?.status, error.message);

    // Handle different error codes
    if (error.response?.status === 401) {
      console.log("Unauthorized - redirecting to login");
    } else if (error.response?.status === 404) {
      console.log("Not found");
    } else if (error.response?.status === 500) {
      console.log("Server error");
    }

    return Promise.reject(error);
  }
);

// ==================== API Methods ====================

/**
 * Health Check
 * Verify if the API server is running
 */
export const healthCheck = async () => {
  try {
    const response = await apiClient.get("/api/health");
    return response.data;
  } catch (error) { 
    throw error;
  }
};

// ==================== User Endpoints ====================

/**
 * Create a new user
 */
export const createUser = async (name, email, password) => {
  try {
    const response = await apiClient.post("/api/users", {
      name,
      email,
      password,
    });
    return response.data;
  } catch (error) {
    handleError(error);
    throw error;
  }
};

/**
 * Get user by ID
 */
export const getUser = async (userId) => {
  try {
    const response = await apiClient.get(`/api/users/${userId}`);
    return response.data;
  } catch (error) {
    handleError(error);
    throw error;
  }
};

/**
 * Get all users (admin only)
 */
export const listUsers = async () => {
  try {
    const response = await apiClient.get("/api/users");
    return response.data;
  } catch (error) {
    handleError(error);
    throw error;
  }
};

// ==================== Workout Endpoints ====================

/**
 * Create a new workout
 */
export const createWorkout = async (
  userId,
  title,
  durationMinutes,
  caloriesBurned,
  intensity
) => {
  try {
    const response = await apiClient.post(
      "/api/workouts",
      {
        title,
        duration_minutes: durationMinutes,
        calories_burned: caloriesBurned,
        intensity,
      },
      {
        params: { user_id: userId },
      }
    );
    return response.data;
  } catch (error) {
    handleError(error);
    throw error;
  }
};

/**
 * Get workout by ID
 */
export const getWorkout = async (workoutId) => {
  try {
    const response = await apiClient.get(`/api/workouts/${workoutId}`);
    return response.data;
  } catch (error) {
    handleError(error);
    throw error;
  }
};

/**
 * Get all workouts for a specific user
 */
export const getUserWorkouts = async (userId) => {
  try {
    const response = await apiClient.get(`/api/users/${userId}/workouts`);
    return response.data;
  } catch (error) {
    handleError(error);
    throw error;
  }
};

// ==================== Exercise Endpoints ====================

/**
 * Create a new exercise
 */
export const createExercise = async (
  workoutId,
  name,
  sets,
  reps,
  weightKg,
  notes
) => {
  try {
    const response = await apiClient.post(
      "/api/exercises",
      {
        name,
        sets,
        reps,
        weight_kg: weightKg,
        notes,
      },
      {
        params: { workout_id: workoutId },
      }
    );
    return response.data;
  } catch (error) {
    handleError(error);
    throw error;
  }
};

/**
 * Get all exercises for a specific workout
 */
export const getWorkoutExercises = async (workoutId) => {
  try {
    const response = await apiClient.get(
      `/api/workouts/${workoutId}/exercises`
    );
    return response.data;
  } catch (error) {
    handleError(error);
    throw error;
  }
};

// ==================== Error Handling ====================

/**
 * Handle API errors and log them
 */
const handleError = (error) => {
  if (axios.isAxiosError(error)) {
    const axiosError = error;

    if (!axiosError.response) {
      console.error(ERROR_MESSAGES.NETWORK_ERROR);
    } else {
      const status = axiosError.response.status;
      const data = axiosError.response.data;

      switch (status) {
        case 400:
          console.error(ERROR_MESSAGES.VALIDATION_ERROR, data);
          break;
        case 401:
          console.error(ERROR_MESSAGES.UNAUTHORIZED);
          break;
        case 404:
          console.error(ERROR_MESSAGES.NOT_FOUND);
          break;
        case 500:
          console.error(ERROR_MESSAGES.SERVER_ERROR);
          break;
        default:
          console.error("API Error:", status, data);
      }
    }
  } else {
    console.error("Unknown error:", error);
  }
};

// Export the axios instance for custom requests
export default apiClient;

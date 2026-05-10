/**
 * API Configuration
 *
 * This file contains all API endpoint constants and configuration.
 * Change API_BASE_URL based on environment (development/production).
 */

// API Server Configuration
const isDevelopment = __DEV__; // Expo development mode check

// For Android emulator, use 10.0.2.2 instead of localhost
// For iOS simulator, use localhost
// For physical device, use your computer's IP address
export const API_BASE_URL = isDevelopment
  ? "http://10.0.2.2:8000" // Android emulator
  // ? "http://localhost:8000" // iOS simulator or web
  // ? "http://192.168.x.x:8000" // Physical device (replace with your IP)
  : "https://api.yourdomain.com"; // Production

// API Endpoints
export const API_ENDPOINTS = {
  // Health check
  HEALTH: "/api/health",
  
  // User endpoints
  USERS: "/api/users",
  USER_DETAIL: (id) => `/api/users/${id}`,
  
  // Workout endpoints
  WORKOUTS: "/api/workouts",
  WORKOUT_DETAIL: (id) => `/api/workouts/${id}`,
  USER_WORKOUTS: (userId) => `/api/users/${userId}/workouts`,
  
  // Exercise endpoints
  EXERCISES: "/api/exercises",
  WORKOUT_EXERCISES: (workoutId) => `/api/workouts/${workoutId}/exercises`,
};

// API Request Configuration
export const API_CONFIG = {
  timeout: 10000, // 10 seconds
  headers: {
    "Content-Type": "application/json",
  },
};

// Error messages
export const ERROR_MESSAGES = {
  NETWORK_ERROR: "Network error. Please check your connection.",
  SERVER_ERROR: "Server error. Please try again later.",
  NOT_FOUND: "Resource not found.",
  UNAUTHORIZED: "Unauthorized. Please log in.",
  VALIDATION_ERROR: "Validation error. Please check your input.",
};

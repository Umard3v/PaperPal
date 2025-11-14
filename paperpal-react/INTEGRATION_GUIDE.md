# Flask Backend + React Frontend Integration Guide

## Overview
This guide explains how to run both the Flask backend and React frontend together for the PaperPal application.

## Backend Setup (Flask)

1. **Navigate to the Flask backend directory:**
   ```bash
   cd ../PaperPal
   ```

2. **Install Flask-CORS for cross-origin requests:**
   ```bash
   pip install flask-cors
   ```

3. **Start the Flask backend:**
   ```bash
   python app.py
   ```
   
   The Flask backend will run on `http://localhost:5000`

## Frontend Setup (React)

1. **Navigate to the React frontend directory:**
   ```bash
   cd paperpal-react
   ```

2. **Install dependencies (if not done already):**
   ```bash
   npm install
   ```

3. **Start the React development server:**
   ```bash
   npm run dev
   ```
   
   The React frontend will run on `http://localhost:5173`

## Integration Features

### ✅ Implemented Features:

1. **Authentication Integration:**
   - React forms send data to Flask `/auth/login` and `/auth/register` endpoints
   - Session-based authentication with Flask-Login
   - User state management in React Context

2. **API Endpoints:**
   - `/api/search` - Paper search functionality
   - `/api/library` - Get user's library
   - `/api/save_to_library` - Save individual papers
   - `/api/add_to_library` - Add multiple papers
   - `/api/upload` - PDF upload endpoint
   - `/api/user` - Get current user info

3. **CORS Configuration:**
   - Cross-origin requests enabled for React dev server
   - Credentials support for session-based auth
   - Proper headers and methods allowed

4. **Data Transformation:**
   - Flask model data transformed to JSON format
   - React components updated to work with Flask API responses
   - Error handling and loading states

### 🔄 How It Works:

1. **User Authentication:**
   - User logs in through React frontend
   - Credentials sent to Flask `/auth/login`
   - Flask creates session and returns success
   - React stores user data and auth token (mock)

2. **Paper Search:**
   - React Search component calls `/api/search`
   - Flask processes search through existing services
   - Results returned as JSON to React
   - Papers can be saved to library through API

3. **Library Management:**
   - React Library component loads data from `/api/library`
   - Flask returns user's papers with proper formatting
   - CRUD operations handled through API endpoints

4. **File Upload:**
   - React Upload component sends files to `/api/upload`
   - Flask processes PDFs using existing PDF service
   - Extracted data returned for user review

## Environment Configuration

### React (.env)
```
VITE_API_URL=http://localhost:5000
VITE_NODE_ENV=development
```

### Flask Environment Variables
Set these in your Flask environment:
- `DATABASE_URL` - Your MySQL database connection
- `SESSION_SECRET` - Secret key for sessions

## Running Both Applications

1. **Terminal 1 - Start Flask Backend:**
   ```bash
   cd ../PaperPal
   python app.py
   ```

2. **Terminal 2 - Start React Frontend:**
   ```bash
   cd paperpal-react
   npm run dev
   ```

3. **Access the Application:**
   - Open `http://localhost:5173` in your browser
   - The React app will communicate with Flask backend automatically

## API Endpoints Reference

### Authentication
- `POST /auth/login` - User login
- `POST /auth/register` - User registration  
- `POST /auth/logout` - User logout

### API Endpoints
- `GET /api/user` - Get current user info
- `POST /api/search` - Search papers across libraries
- `GET /api/library` - Get user's paper library
- `POST /api/save_to_library` - Save single paper
- `POST /api/add_to_library` - Add multiple papers
- `POST /api/upload` - Upload PDF files

## Development Notes

### Key Changes Made:

1. **API Service Layer:**
   - Created `src/services/api.js` for Flask communication
   - Handles authentication, search, library, and upload operations

2. **Context Updates:**
   - `AuthContext` now uses Flask authentication endpoints
   - Session-based authentication with CORS support

3. **Component Integration:**
   - Search, Library, and Upload components use real API calls
   - Error handling and loading states implemented
   - Data transformation between Flask and React formats

4. **Flask Backend:**
   - Added `api_routes.py` with JSON endpoints for React
   - CORS configuration for cross-origin requests
   - Existing business logic reused through API layer

### Testing the Integration:

1. Start both servers (Flask on :5000, React on :5173)
2. Register a new user through React frontend
3. Login with the created user
4. Try searching for papers
5. Save papers to library
6. Upload PDF files
7. View library and manage papers

The integration maintains all existing Flask functionality while providing a modern React frontend interface.
# PaperPal React Application

A modern React application for research paper analysis and organization, converted from the original Flask-based PaperPal application.

## 🚀 Features

- **Multi-Library Search**: Search across Google Scholar, IEEE Xplore, ACM, ScienceDirect, and PubMed
- **PDF Upload & Processing**: Upload PDFs with automatic text extraction and analysis
- **Research Library Management**: Organize, categorize, and manage your paper collection
- **Duplicate Detection**: Automatically identify and remove duplicate papers
- **Data Export**: Export your library to CSV or Excel formats
- **Responsive Design**: Works seamlessly on desktop and mobile devices
- **Dark/Light Mode**: Built-in support for dark and light themes

## 🛠️ Technology Stack

- **Frontend Framework**: React 18 with Vite
- **Styling**: Tailwind CSS
- **Routing**: React Router
- **Icons**: React Icons (Font Awesome)
- **State Management**: React Context API

## 📦 Installation

1. **Install dependencies**
   ```bash
   npm install
   ```

2. **Start the development server**
   ```bash
   npm run dev
   ```

3. **Open in browser**
   Navigate to `http://localhost:5173`

## 🏗️ Project Structure

```
src/
├── components/          # Reusable UI components
├── context/            # React Context providers
├── pages/              # Page components
├── App.jsx            # Main application component
└── main.jsx           # Application entry point
```

## 🎯 Key Pages

- **Dashboard**: Statistics and quick actions
- **Search**: Multi-library paper search
- **Library**: Personal paper collection
- **Upload**: PDF upload interface
- **Authentication**: Login/Register forms

## 🔄 Migration Status

✅ All Flask templates converted to React components
✅ Bootstrap styling migrated to Tailwind CSS
✅ JavaScript functionality converted to React hooks
✅ Routing system implemented
✅ State management with Context API

## Expanding the ESLint configuration

If you are developing a production application, we recommend using TypeScript with type-aware lint rules enabled. Check out the [TS template](https://github.com/vitejs/vite/tree/main/packages/create-vite/template-react-ts) for information on how to integrate TypeScript and [`typescript-eslint`](https://typescript-eslint.io) in your project.

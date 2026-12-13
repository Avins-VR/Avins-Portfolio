# 🌐 Avins Portfolio

This is my **personal full stack portfolio website** built using modern frontend and backend technologies.  
It showcases my skills, projects, and includes a **contact feature** that allows users to send messages directly to my email.

🔗 **Live Website:**  
👉 https://avins.netlify.app/

---

## 🚀 Features

- Modern and responsive UI
- Smooth animations and interactive sections
- Contact form with email sending functionality
- Clean and professional design
- Full stack integration (Frontend + Backend)

---

## 🖥️ Frontend

The frontend focuses on performance, responsiveness, and user experience.

### 🔧 Technologies Used
- HTML
- Tailwind CSS
- JavaScript
- React.js

### ✨ Frontend Highlights
- Fully responsive design
- Component-based architecture using React
- Tailwind CSS utility-first styling
- Interactive sections (About, Skills, Projects, Contact)

---
## ⚙️ Backend

The backend handles contact form submissions, validates user input, and sends email notifications using the **Resend API**.

### 🔧 Technologies Used
- Python
- Flask
- Flask-CORS
- Resend API
- Python-dotenv

### ✉️ Backend Functionality
- Receives contact form submissions through REST API endpoints.
- Validates user input, including name, email, and message.
- Sends email notifications directly to my inbox using the Resend API.
- Implements rate limiting to prevent excessive form submissions.
- Handles API errors and provides appropriate responses.
- Manages environment variables securely.

---

## 🧱 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React.js, HTML, Tailwind CSS, JavaScript |
| Backend | Python, Flask |
| Email Service | Resend API |
| Deployment (Frontend) | Netlify |
| Deployment (Backend) | Render |

---

## 📬 Contact Feature Workflow

1. User fills out the contact form on the portfolio website.
2. Frontend sends the form data to the Flask backend API.
3. Flask receives and validates the submitted data.
4. Backend sends the email using the Resend API.
5. Resend delivers the message to my email inbox.
6. Backend returns the appropriate success or error response to the frontend.

---

## 📦 Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/your-portfolio.git
cd your-portfolio

# Navigate to the backend folder
cd Backend

# Create a virtual environment
python -m venv venv

# Activate the virtual environment (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install frontend dependencies
cd ../frontend
npm install
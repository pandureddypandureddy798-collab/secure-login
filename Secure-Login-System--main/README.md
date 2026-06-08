# Secure Login System

A production-ready, highly secure user authentication system built with Python and Flask. This project offers a beautiful, modern glassmorphism UI while maintaining strict security standards under the hood.

## 🌟 Features

- **Modern UI/UX**: Built with Bootstrap 5 and custom CSS for a stunning glassmorphism dark theme.
- **Robust Authentication**: Secure user registration, login, and logout functionalities.
- **Password Security**: Uses **bcrypt** for robust, salted password hashing.
- **Session Management**: Secure, server-side session handling.
- **Protection Measures**: Built-in protection against SQL Injection, CSRF (Cross-Site Request Forgery), and Brute Force attacks (Account lockouts after 5 failed attempts).
- **Two-Factor Authentication (2FA)**: Full support for TOTP via authenticator apps (Google Authenticator, Authy).
- **Interactive UI Elements**: "Watch Toggle" for password visibility, dynamic flash messages, and micro-animations.
- **Password Management**: In-app secure password change feature.

## 🛠️ Tech Stack

- **Backend**: Python, Flask
- **Database**: SQLite (via Flask-SQLAlchemy)
- **Forms & Validation**: Flask-WTF
- **Authentication**: Flask-Login, Flask-Bcrypt
- **2FA**: pyotp, qrcode
- **Frontend**: HTML5, CSS3, Bootstrap 5, FontAwesome

## 🚀 Getting Started

### Prerequisites
Make sure you have Python 3.8+ installed on your machine.

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/secure-login-system.git
   cd secure-login-system
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables (Optional but recommended for production):**
   Create a `.env` file in the root directory and add:
   ```env
   SECRET_KEY=your_super_secret_key
   DATABASE_URL=sqlite:///app.db
   ```

5. **Run the Application:**
   ```bash
   python app.py
   ```
   *Note: The SQLite database (`app.db`) will automatically initialize on the first run.*

6. **Access the App:**
   Open your browser and navigate to `http://127.0.0.1:5000`

## 🔒 Security Highlights

- **Bcrypt Hashing**: Passwords are never stored in plain-text. They are hashed and salted.
- **SQLAlchemy ORM**: Mitigates SQL injection by automatically escaping variables.
- **CSRF Tokens**: Every form submission is validated with a unique token to prevent cross-site request forgery.
- **Account Lockout Mechanism**: Temporary 15-minute lockouts after 5 failed login attempts to thwart brute force attacks.
- **Strict Password Policies**: Enforced via regex (Minimum 8 chars, 1 uppercase, 1 lowercase, 1 number).

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing
Contributions, issues, and feature requests are welcome! Feel free to check the [issues page](https://github.com/yourusername/secure-login-system/issues).

---

Developed by **Hansraj Jat**

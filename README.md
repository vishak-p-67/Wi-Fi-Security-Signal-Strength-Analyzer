# Wi-Fi Security & Signal Strength Analyzer

[![Django Version](https://img.shields.io/badge/django-5.2-092E20?style=flat&logo=django)](https://www.djangoproject.com/)
[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue?style=flat&logo=python)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green?style=flat)](LICENSE)

A comprehensive, professional web tool designed to profile, analyze, and secure local Wi-Fi networks. Built with Django, this application allows individuals and businesses to assess signal performance, optimize coverage, audit network security (including encryption protocols), and manage analysis reports via an advanced, session-isolated administration console.

---

## 📸 Project Gallery

### Main Application Dashboard
![Main Dashboard](image/board.png)

### Admin Console
![Admin Console](image/admin_dashboard.png)

### Authentication Suite
| User Sign-In | User Registration | Admin Login |
|:---:|:---:|:---:|
| ![Login Page](image/login_page.png) | ![Register Page](image/register_page.png) | ![Admin Login](image/admin_login.png) |

---

## 🚀 Key Features

- **📶 Real-Time Wi-Fi Signal Profiling:**
  - Auto-scan and profile nearby networks using native Windows command-line utilities.
  - Track signal strength percentage and assess coverage qualities (Excellent, Good, Fair, Weak).

- **🔒 Advanced Security Auditing:**
  - Detect network encryption protocols (WPA, WPA2, WPA3, Open).
  - Highlight open networks, estimate saved profile password strengths, and flag high-risk vulnerabilities.

- **📊 Session-Isolated Administration Panel:**
  - Independent database logging of session connectivity, signal strength statistics, and user interaction.
  - Custom multi-role cookie swapping middleware (`AdminSessionMiddleware`) enabling admins and standard users to remain logged in simultaneously on the same browser session without conflicts.
  - Search, filter, and export records as custom PDFs (via ReportLab) and CSV lists.

- **💬 User Feedback Loops:**
  - Easy-to-use user dashboard for reporting network anomalies, providing direct feedback, and logging local signal metrics.

---

## 🛠️ Technology Stack

- **Backend:** Django Web Framework, Django ORM (SQLite3 Database)
- **Reporting Engine:** ReportLab (Dynamic PDF generation)
- **Frontend:** Responsive HTML5, Vanilla JavaScript, and Modern HSL CSS (Glassmorphism layout, subtle micro-animations)
- **System Integration:** Python `subprocess` and `re` module for direct interaction with system-level wireless adapters (`netsh wlan`)

---

## ⚙️ Installation & Setup

Follow these steps to set up the Wi-Fi Security Signal Analysis tool on your local machine:

### Prerequisites
- Python 3.10 or higher
- Windows OS (required for native wireless adapter integration via `netsh`)

### Installation Steps

1. **Clone the Repository:**
   ```bash
   git clone https://github.com/vishak-p-67/Security-Analysis-of-Wi-Fi-Networks-Based-on-Signal-Strength-Profiling.git
   cd Security-Analysis-of-Wi-Fi-Networks-Based-on-Signal-Strength-Profiling
   ```

2. **Configure Virtual Environment:**
   ```bash
   python -m venv venv
   # Activate on Windows:
   .\venv\Scripts\activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Prepare Database:**
   ```bash
   python manage.py migrate
   ```

5. **Create an Admin Superuser (For Admin Console):**
   ```bash
   python manage.py createsuperuser
   ```

6. **Start the Application:**
   ```bash
   python manage.py runserver
   ```
   Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your web browser.

---

## 🛡️ Architecture & Session Isolation

To resolve standard session conflicts on a shared domain, this project employs a custom middleware solution:

```mermaid
sequenceDiagram
    participant Browser as Web Browser
    participant Middleware as AdminSessionMiddleware
    participant Django as Django Session/Auth Middleware
    
    Browser->>Middleware: Request to /admindashboard/ (Cookie: admin_sessionid=XYZ)
    Note over Middleware: Detects admin path & maps:<br/>admin_sessionid -> sessionid
    Middleware->>Django: request.COOKIES['sessionid'] = XYZ
    Django->>Middleware: Processes View & Sets response cookie (sessionid=XYZ)
    Note over Middleware: Intercepts response & maps:<br/>sessionid -> admin_sessionid
    Middleware->>Browser: Set-Cookie: admin_sessionid=XYZ (Removes sessionid)
```

This keeps standard user authentication (`sessionid`) and admin panel authentication (`admin_sessionid`) cleanly separated, allowing both views to run concurrently without logging each other out.

---

## 🤝 Contributing

Contributions make the open-source community an amazing place to learn, inspire, and create. Any contributions you make are **greatly appreciated**.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

Distributed under the MIT License. See [LICENSE](LICENSE) for more information.

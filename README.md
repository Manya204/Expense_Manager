# Smart Group Expense Manager

A full-stack group expense management system that helps friends and groups track shared expenses, split bills fairly, and settle up efficiently. Built with Python FastAPI backend, MySQL database, and a modern HTML/CSS/JavaScript frontend.

---

## 🎯 Project Overview

**Problem Statement:**
Groups currently track expenses in chats and spreadsheets, leading to confusion and no single source of truth.

**Solution:**
A complete expense management system where users can:
- Create and manage groups
- Add members to groups
- Record expenses with flexible split options (equal, custom, percentage-based)
- Track individual balances per group
- Generate settlement suggestions
- View detailed expense breakdowns

---

## ✅ Core Features Implemented

### 1. **Users and Groups Management**
- ✅ User registration and authentication
- ✅ Create and manage groups
- ✅ Add/remove members from groups
- ✅ List all groups and group members
- ✅ Password hashing with security best practices

### 2. **Expense Management**
- ✅ Add expenses with payer, amount, description, date, and group
- ✅ **Equal Split** - Divide expenses equally among members with proper rounding (e.g., $1 split 3 ways = 0.33, 0.33, 0.34)
- ✅ **Custom Split** - Define specific amounts for each member
- ✅ **Percentage-based Split** - Split by percentage distribution
- ✅ List expenses per group with split details
- ✅ View expense history with filters

### 3. **Balance and Settlement**
- ✅ Compute net balance per member in each group
- ✅ Show who owes whom and how much
- ✅ Generate settlement suggestions
- ✅ Settle up between members
- ✅ Track settlement history

---

## 🎁 Extra Features Implemented

### Advanced Features Beyond Requirements:
- ✅ **Frontend UI** - Complete HTML/CSS/JavaScript dashboard
- ✅ **Dashboard** - View all groups, create new groups, quick stats
- ✅ **Expense Management Interface** - Add, view, and manage expenses with visual details
- ✅ **Settlement Calculator** - Interactive settlement page with payment suggestions
- ✅ **User Authentication** - Login/logout with session management
- ✅ **Balance Tracking** - Real-time balance display per group
- ✅ **Database Seeding** - Automated test data generation with various split types
- ✅ **Repository Pattern** - Clean separation of data access logic
- ✅ **Service Layer** - Business logic isolation
- ✅ **Dynamic Member Selection** - Flexible member selection for splits without forced inclusion

---

## 🛠 Technology Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: MySQL 8.0
- **ORM**: SQLAlchemy
- **Database Migrations**: Alembic
- **Password Hashing**: Passlib with bcrypt
- **Type Hints**: Full type annotation throughout

### Frontend
- **HTML5** - Semantic markup
- **CSS3** - Responsive styling
- **JavaScript (Vanilla)** - No frameworks, pure JS for simplicity
- **Fetch API** - For REST API communication

### DevOps & Tools
- **Containerization**: Docker & Docker Compose
- **Database**: MySQL with persistent volumes
- **Logging**: Python logging module
- **Code Quality**: Type hints, structured error handling

---

## 📁 Project Structure

```
smart-expense-manager/
├── backend/                  # Backend application
│   ├── app/                  # FastAPI application
│   ├── alembic/              # Alembic migrations
│   ├── tests/                # Backend tests
│   ├── Dockerfile            # Dockerfile for backend
│   └── requirements.txt      # Python dependencies
│
├── frontend/                 # Frontend application
│   ├── public/               # Public assets
│   ├── src/                  # Source files
│   ├── index.html           # Main HTML file
│   ├── styles.css           # Global styles
│   ├── app.js                # Main JavaScript file
│   └── package.json          # Node.js dependencies
│
├── docker-compose.yml        # Docker Compose configuration
├── README.md                 # Project documentation
└── .gitignore                # Git ignore file
```

---

## 🚀 Getting Started

To get a local copy up and running, follow these simple steps.

### Prerequisites

- Docker and Docker Compose installed
- Git installed
- Node.js and npm installed (for frontend development)
- Python 3.8+ and pip installed (for backend development)

### Clone the repository

```bash
git clone https://git.epam.com/manya_malhotra/smart_expense_manager.git
cd smart_expense_manager
```

### Backend Setup

1. Navigate to the backend directory:
    ```bash
    cd backend
    ```

2. (Optional) Create a virtual environment:
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows use `venv\Scripts\activate`
    ```

3. Install Python dependencies:
    ```bash
    pip install -r requirements.txt
    ```

4. Run database migrations:
    ```bash
    alembic upgrade head
    ```

5. Start the backend server:
    ```bash
    uvicorn app.main:app --reload
    ```

### Frontend Setup

1. Navigate to the frontend directory:
    ```bash
    cd ../frontend
    ```

2. Install Node.js dependencies:
    ```bash
    npm install
    ```

3. Start the frontend development server:
    ```bash
    npm start
    ```

### Docker Setup (Optional)

To run the application using Docker, use the provided Docker Compose configuration.

1. Build and start the containers:
    ```bash
    docker-compose up --build
    ```

2. Access the application at `http://localhost`.

---

## 📚 Usage

1. Register a new user or login with an existing account.
2. Create a new group and add members.
3. Record expenses with flexible split options.
4. View individual balances and settlement suggestions.
5. Settle up with group members.

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a new branch (`git checkout -b feature/YourFeature`)
3. Make your changes
4. Commit your changes (`git commit -m 'Add some feature'`)
5. Push to the branch (`git push origin feature/YourFeature`)
6. Open a pull request

Please ensure your code follows the project's coding standards and includes relevant tests.

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 📅 Roadmap

Future enhancements and features planned for the project:

- Mobile application development
- Advanced analytics and reporting
- Integration with payment gateways
- Support for multiple currencies and languages
- Enhanced security features

---

## 👥 Authors and Acknowledgments

- **Manya Malhotra** - *Initial work* - [manya_malhotra](https://git.epam.com/manya_malhotra)

Special thanks to [OpenAI](https://openai.com) for their GPT-3 technology, which was used to assist in the development of this project.

---

## 📞 Support

For support, please open an issue on the GitLab repository or contact the project maintainer.

---

## 🔄 Project Status

The project is currently in active development. Check the [issues](https://git.epam.com/manya_malhotra/smart_expense_manager/-/issues) for current tasks and feature requests.

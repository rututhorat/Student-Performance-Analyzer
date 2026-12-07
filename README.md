
# Student Performance Analyzer

A Python-based application to manage student academic records, analyze academic performance, visualize results, and generate reports.

## Features

- Student registration and management
- MySQL database integration
- Student performance analysis
- Data visualization using Matplotlib and Seaborn
- Excel report generation
- Machine learning-based performance estimation
- Streamlit interactive dashboard
- Admin and teacher login
- Input validation

## Technologies Used

- Python
- MySQL
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Scikit-learn
- Streamlit
- OpenPyXL
- Joblib

## Project Structure

```text
Student-Performance-Analyzer/
├── ai/
├── algorithms/
├── analytics/
├── config/
├── core/
├── data/
├── database/
├── docs/
├── gui/
├── models/
├── reports/
├── webapp/
├── main.py
├── requirements.txt
└── README.md
```

## Installation

1. Clone the repository:

   git clone YOUR_GITHUB_REPOSITORY_URL

2. Navigate to the project folder:

   cd Student-Performance-Analyzer

3. Create a virtual environment:

   python -m venv .venv

4. Activate it:

   .venv\Scripts\Activate.ps1

5. Install dependencies:

   python -m pip install -r requirements.txt

6. Configure your MySQL database credentials.

7. Run the dashboard:

   python -m streamlit run gui/dashboard.py

## Database

This project uses MySQL.

Create the database named:

studentperformancedb

Configure your database connection before running the application.

## Author

Rutuja Subhash Thorat

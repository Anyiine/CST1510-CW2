# COVID-19 Data Dashboard

## CST1510 Coursework 2

This project is a Python application that displays and manages COVID-19 data from different countries using Streamlit and SQLite.

## Features

- User registration and login
- Password hashing
- Data searching and sorting
- Interactive dashboard and charts
- Adding, editing and deleting records
- AI assistant

## Data Source

https://disease.sh/v3/covid-19/countries

## How to Run

1. Install the required libraries:

   python -m pip install -r requirements.txt

2. Fetch the data:

   python fetch_data.py

3. Load the database:

   python load_data.py

4. Start the application:

   streamlit run main.py

## AI Assistant Setup

Copy .streamlit/secrets.toml.example to .streamlit/secrets.toml and add your API key. Keep this file private.

## Technologies Used

- Python
- Streamlit
- SQLite
- Pandas
- Bcrypt
- GitHub

## Author

Gideon Kabanda Anyiine

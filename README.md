# NoSQL MongoDB Project

A CLI-based CRUD application for student management using MongoDB with GridFS for file storage.

## Features

- **CRUD operations**: Insert, view, update, delete student records
- **File management**: Upload, list, download files via GridFS
- **Data import**: Import student data from JSON and CSV files
- **Visualization**: Bar chart of student marks using matplotlib

## Setup

1. Ensure MongoDB is running locally on port 27017

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python project.py
   ```

## Usage

```
1.Insert  2.View  3.Update  4.Delete
5.Upload File  6.List Files  7.Download File
8.Import JSON  9.Import CSV  10.Show Graph  0.Exit
```

## Sample Data

- `students.json` - Sample student records in JSON format
- `students.csv` - Sample student records in CSV format

## Tech Stack

- Python
- MongoDB (pymongo)
- GridFS
- matplotlib

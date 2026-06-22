from pymongo import MongoClient
import gridfs
import json
import csv
import os

# ---------------- CONNECT ----------------
client = MongoClient("mongodb://localhost:27017/")
db = client["student_db"]
students = db["students"]
fs = gridfs.GridFS(db)

print("Connected to MongoDB\n")

# ---------------- STRUCTURED (CRUD) ----------------
def get_int(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("✖ Please enter a valid number\n")

def insert_student():
    name = input("Name: ").strip()
    if not name:
        print("✖ Name cannot be empty\n")
        return
    age = get_int("Age: ")
    marks = get_int("Marks: ")
    doc = {"name": name, "age": age, "marks": marks}
    students.insert_one(doc)
    print("✔ Inserted\n")

def view_students():
    print("\n--- Students ---")
    for s in students.find({}, {"_id": 0}):
        print(s)
    print()

def update_student():
    name = input("Enter name to update: ").strip()
    new_marks = get_int("New marks: ")
    res = students.update_one({"name": name}, {"$set": {"marks": new_marks}})
    if res.matched_count:
        print("✔ Updated\n")
    else:
        print("✖ Student not found\n")

def delete_student():
    name = input("Enter name to delete: ").strip()
    res = students.delete_one({"name": name})
    if res.deleted_count:
        print("✔ Deleted\n")
    else:
        print("✖ Student not found\n")

# ---------------- UNSTRUCTURED (FILES via GridFS) ----------------
def upload_file():
    path = input("Enter full file path: ").strip()
    if not os.path.exists(path):
        print("✖ File path not found\n")
        return
    filename = os.path.basename(path)
    with open(path, "rb") as f:
        file_id = fs.put(f, filename=filename)
    print(f"✔ Uploaded as '{filename}' (id={file_id})\n")

def list_files():
    print("\n--- Files in DB ---")
    found = False
    for f in fs.find():
        found = True
        print(f"Name: {f.filename} | Size: {f.length} bytes")
    if not found:
        print("No files found")
    print()

def download_file():
    filename = input("Enter file name to download: ").strip()
    file = fs.find_one({"filename": filename})
    if not file:
        print("✖ File not found\n")
        return
    out_name = "downloaded_" + filename
    with open(out_name, "wb") as out:
        out.write(file.read())
    print(f"✔ Saved as {out_name}\n")

# ---------------- IMPORT (CSV / JSON) ----------------
def import_json():
    path = input("Enter JSON file path: ").strip()
    if not os.path.exists(path):
        print("✖ File not found\n")
        return
    with open(path, "r") as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = [data]
    students.insert_many(data)
    print("✔ JSON imported\n")

def import_csv():
    path = input("Enter CSV file path: ").strip()
    if not os.path.exists(path):
        print("✖ File not found\n")
        return
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        data = list(reader)

    for row in data:
        if "age" in row: row["age"] = int(row["age"])
        if "marks" in row: row["marks"] = int(row["marks"])

    if data:
        students.insert_many(data)
        print("✔ CSV imported\n")
    else:
        print("✖ CSV empty\n")

# ---------------- SEARCH ----------------
def search_students():
    print("\nSearch by:")
    print("1. Name (partial match)")
    print("2. Marks range")
    opt = input("Choice: ").strip()
    if opt == "1":
        q = input("Enter name: ").strip()
        results = students.find({"name": {"$regex": q, "$options": "i"}}, {"_id": 0})
    elif opt == "2":
        lo = get_int("Min marks: ")
        hi = get_int("Max marks: ")
        results = students.find({"marks": {"$gte": lo, "$lte": hi}}, {"_id": 0})
    else:
        print("✖ Invalid choice\n")
        return
    results = list(results)
    if results:
        print(f"\n--- Found {len(results)} student(s) ---")
        for s in results:
            print(s)
    else:
        print("No matching students found")
    print()

# ---------------- STATISTICS ----------------
def show_stats():
    total = students.count_documents({})
    if total == 0:
        print("No data available\n")
        return
    pipeline = [
        {"$group": {
            "_id": None,
            "avg_marks": {"$avg": "$marks"},
            "max_marks": {"$max": "$marks"},
            "min_marks": {"$min": "$marks"},
            "passed": {"$sum": {"$cond": [{"$gte": ["$marks", 40]}, 1, 0]}},
            "failed": {"$sum": {"$cond": [{"$lt": ["$marks", 40]}, 1, 0]}}
        }}
    ]
    stats = list(students.aggregate(pipeline))[0]
    print("\n--- Class Statistics ---")
    print(f"Total Students: {total}")
    print(f"Average Marks: {stats['avg_marks']:.1f}")
    print(f"Highest Marks: {stats['max_marks']}")
    print(f"Lowest Marks:  {stats['min_marks']}")
    print(f"Passed: {stats['passed']}  |  Failed: {stats['failed']}")
    print(f"Pass Percentage: {stats['passed']/total*100:.1f}%\n")

# ---------------- GRAPH ----------------
def show_graph():
    import matplotlib.pyplot as plt

    names = []
    marks = []

    for student in students.find():
        names.append(student["name"])
        marks.append(student["marks"])

    if not names:
        print("No data to display graph\n")
        return

    plt.bar(names, marks)
    plt.xlabel("Students")
    plt.ylabel("Marks")
    plt.title("Student Performance")

    plt.show()

# ---------------- MENU ----------------
def menu():
    while True:
        print("1.Insert  2.View  3.Update  4.Delete")
        print("5.Search  6.Stats  7.Upload File  8.List Files")
        print("9.Download File  10.Import JSON  11.Import CSV  12.Show Graph  0.Exit")

        choice = input("Enter choice: ").strip()

        if choice == "1": insert_student()
        elif choice == "2": view_students()
        elif choice == "3": update_student()
        elif choice == "4": delete_student()
        elif choice == "5": search_students()
        elif choice == "6": show_stats()
        elif choice == "7": upload_file()
        elif choice == "8": list_files()
        elif choice == "9": download_file()
        elif choice == "10": import_json()
        elif choice == "11": import_csv()
        elif choice == "12": show_graph()
        elif choice == "0":
            print("Exiting...")
            break
        else:
            print("Invalid choice\n")

# ---------------- RUN ----------------
if __name__ == "__main__":
    menu()
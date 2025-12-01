Smart Attendance Management System (DAA Project)

Author: Aditya Gandhi
Repo: Smart-attendance-management-system

Project Overview

This project implements a smart attendance management system using Data Structures and Algorithm (DAA) concepts.
It stores student records efficiently, supports fast searches, and identifies students with low attendance.
These low-attendance students are then assigned optimally to limited remedial slots using the Hopcroft–Karp algorithm.

Key Components
	1.	AVL Tree
	•	Stores student records (ID, name, attendance).
	•	Self-balancing ensures consistent log-time operations.
	2.	Trie
	•	Supports prefix-based searches for student names/roll numbers.
	•	Useful for autocomplete and fast lookups.
	3.	Hopcroft–Karp Algorithm
	•	Implements maximum bipartite matching.
	•	Used to assign low-attendance students to a fixed number of remedial slots efficiently.

Algorithm Explanations

AVL Tree

A self-balancing binary search tree that maintains height balance using rotations (LL, RR, LR, RL).
Use in project:
	•	Storing student info
	•	Fast search, insert, delete
Time Complexity: O(log n) for all operations.

Trie

A character-by-character prefix tree.
Use in project:
	•	Searching students by name prefix
	•	Autocomplete-style lookup
Time Complexity: O(L), where L is the key length.

Hopcroft–Karp

A maximum bipartite matching algorithm with complexity O(E√V).
Use in project:
	•	Assigning students with attendance below the threshold to available remedial slots.
	•	Ensures optimal & fair allocation.


  Project Structure (Example)

/DAA_project
├─ src/
│  ├─ avl.cpp
│  ├─ trie.cpp
│  ├─ hopcroft_karp.cpp
│  └─ main.cpp
├─ include/
│  └─ *.h
├─ data/
│  ├─ students.csv
│  └─ attendance.csv
├─ README.md
└─ build/ (optional)

Compilation & Execution

Using g++ (example):

Compile:
g++ -std=c++17 src/*.cpp -o build/attendance_app

Run:
./build/attendance_app

Notes
	•	Ensure students.csv and attendance.csv are in the correct data folder or update their paths.
	•	The system uses AVL + Trie + Hopcroft–Karp as core DAA algorithms.



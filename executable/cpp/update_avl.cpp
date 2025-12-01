#include "avl.h" // Includes AVLNode and AVLTree definitions
#include <iostream>
#include <fstream>
#include <string>
#include <vector>
#include <memory>
#include <algorithm>
#include <map>

using namespace std;

int main(int argc, char* argv[]) {
    if (argc != 4) {
        cerr << "Usage: " << argv[0] << " <dat_file_name> <new_attendance> <student_id>" << endl;
        return 1;
    }

    const string datFilename = argv[1];
    int newAttendance;
    
    // FIX: Change studentId from int to string, and read directly from argv[3]
    const string studentId = argv[3];
    
    try {
        newAttendance = stoi(argv[2]);
        
        if (newAttendance < 0 || newAttendance > 100) {
            cerr << "Attendance should be between 0 and 100" << endl;
            return 1;
        }
    } catch (const exception& e) {
        cerr << "Error parsing arguments: " << e.what() << endl;
        return 1;
    }
    
    AVLTree avlTree;
    
    bool deserialize_success = avlTree.deserialize(datFilename);
    
    if (!deserialize_success) {
        cout << "File not found or failed to load. Initializing new AVL tree for student ID " << studentId << "." << endl;
    } 

    bool studentFoundBeforeUpdate = avlTree.updateAttendance(studentId, newAttendance);
    
    if (studentFoundBeforeUpdate) {
        cout << "Updated attendance for student ID " << studentId << " to " << newAttendance << endl;
    } else {
        cout << "Inserted new entry for student ID " << studentId << " with attendance " << newAttendance << endl;
    }
    
    if (!avlTree.serialize(datFilename)) {
        cerr << "Failed to serialize the updated AVL tree to " << datFilename << endl;
        return 1;
    }
    
    return 0;
}
#include <iostream>
#include <vector>
#include <queue>
#include <algorithm>
#include <map>
#include <string>

using namespace std;

vector<vector<int>> adj; 
int N, M; 
vector<int> match_to;
vector<int> match_from;
vector<int> dist;

const int INF = 1e9;

bool bfs() {
    queue<int> Q;
    for (int v = 1; v <= N; ++v) {
        if (match_from[v] == 0) {
            dist[v] = 0;
            Q.push(v);
        } else {
            dist[v] = INF;
        }
    }
    dist[0] = INF;
    
    while (!Q.empty()) {
        int v = Q.front();
        Q.pop();
        if (dist[v] < dist[0]) {
            for (int u : adj[v]) {
                if (dist[match_to[u]] == INF) {
                    dist[match_to[u]] = dist[v] + 1;
                    Q.push(match_to[u]);
                }
            }
        }
    }
    return dist[0] != INF;
}

bool dfs(int v) {
    if (v != 0) {
        for (int u : adj[v]) {
            if (dist[match_to[u]] == dist[v] + 1) {
                if (dfs(match_to[u])) {
                    match_to[u] = v;
                    match_from[v] = u;
                    return true;
                }
            }
        }
        dist[v] = INF;
        return false;
    }
    return true;
}

int hopcroftKarp() {
    match_to.assign(M + 1, 0);
    match_from.assign(N + 1, 0);
    int matching = 0;
    
    while (bfs()) {
        for (int v = 1; v <= N; ++v) {
            if (match_from[v] == 0 && dfs(v)) {
                matching++;
            }
        }
    }
    return matching;
}

int main(int argc, char* argv[]) {
    if (argc < 3 || (argc - 3) % 2 != 0) {
        cerr << "Usage: " << argv[0] << " <N_students> <M_slots> <student_id_1> <slot_id_1> ... (Pairs)\n";
        return 1;
    }

    try {
        N = stoi(argv[1]);
        M = stoi(argv[2]);
    } catch (const exception& e) {
        cerr << "Error: N_students and M_slots must be integers.\n";
        return 1;
    }

    if (N == 0 || M == 0) {
        cout << "No assignments needed." << endl;
        return 0;
    }

    adj.assign(N + 1, vector<int>());
    dist.assign(N + 1, 0);
    
    map<string, int> studentIdToIndex;
    map<string, int> slotIdToIndex;
    map<int, string> indexToStudentId;
    map<int, string> indexToSlotId;
    
    int student_idx = 1;
    int slot_idx = 1;
    
    for (int i = 3; i < argc; i += 2) {
        string student_str = argv[i];
        string slot_str = argv[i+1];
        
        if (studentIdToIndex.find(student_str) == studentIdToIndex.end()) {
            studentIdToIndex[student_str] = student_idx;
            indexToStudentId[student_idx] = student_str;
            student_idx++;
        }
        
        if (slotIdToIndex.find(slot_str) == slotIdToIndex.end()) {
            slotIdToIndex[slot_str] = slot_idx;
            indexToSlotId[slot_idx] = slot_str;
            slot_idx++;
        }
        
        adj[studentIdToIndex[student_str]].push_back(slotIdToIndex[slot_str]);
    }
    
    int matching_size = hopcroftKarp();

    vector<pair<string, string>> assignments;
    if (matching_size > 0) {
        for (int u = 1; u <= M; ++u) {
            if (match_to[u] != 0) {
                string student_id = indexToStudentId[match_to[u]];
                string slot_id = indexToSlotId[u];
                assignments.push_back({student_id, slot_id});
            }
        }
    }
    
    if (!assignments.empty()) {
        for (const auto& assignment : assignments) {
            cout << assignment.first << " " << assignment.second << endl;
        }
    } else {
        cout << "0" << endl;
    }
    
    return 0;
}
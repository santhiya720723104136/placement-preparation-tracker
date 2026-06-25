import sqlite3
import os
from datetime import date, timedelta
import random

def get_db(app):
    db = sqlite3.connect(app.config['DATABASE'])
    db.row_factory = sqlite3.Row
    return db

def init_db(app):
    os.makedirs('instance', exist_ok=True)
    db = sqlite3.connect(app.config['DATABASE'])
    db.row_factory = sqlite3.Row
    cursor = db.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS problems (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            problem_name TEXT NOT NULL,
            platform     TEXT NOT NULL,
            difficulty   TEXT NOT NULL,
            topic        TEXT NOT NULL,
            date_solved  TEXT NOT NULL,
            created_at   TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS study_hours (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            study_date   TEXT NOT NULL UNIQUE,
            dsa          REAL DEFAULT 0,
            aptitude     REAL DEFAULT 0,
            python        REAL DEFAULT 0,
            core_subjects REAL DEFAULT 0,
            created_at   TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS goals (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            title     TEXT NOT NULL,
            target    INTEGER NOT NULL,
            current   INTEGER DEFAULT 0,
            category  TEXT DEFAULT 'General',
            created_at TEXT DEFAULT (datetime('now'))
        );
    """)
    db.commit()

    # Seed sample data only if empty
    count = cursor.execute("SELECT COUNT(*) FROM problems").fetchone()[0]
    if count == 0:
        seed_data(cursor)
        db.commit()

    db.close()

def seed_data(cursor):
    topics    = ['Array','String','Stack','Queue','Linked List','Tree','Graph','DP','Greedy','Binary Search','Hashing','Recursion','Sorting','Two Pointers','Sliding Window']
    platforms = ['LeetCode','CodeChef','HackerRank']
    diffs     = ['Easy','Medium','Hard']
    weights   = [0.35, 0.45, 0.20]

    problems_data = [
        ('Two Sum', 'LeetCode', 'Easy', 'Array'),
        ('Best Time to Buy and Sell Stock', 'LeetCode', 'Easy', 'Array'),
        ('Maximum Subarray', 'LeetCode', 'Medium', 'Array'),
        ('3Sum', 'LeetCode', 'Medium', 'Two Pointers'),
        ('Product of Array Except Self', 'LeetCode', 'Medium', 'Array'),
        ('Valid Parentheses', 'LeetCode', 'Easy', 'Stack'),
        ('Min Stack', 'LeetCode', 'Medium', 'Stack'),
        ('Largest Rectangle in Histogram', 'LeetCode', 'Hard', 'Stack'),
        ('Reverse Linked List', 'LeetCode', 'Easy', 'Linked List'),
        ('Merge Two Sorted Lists', 'LeetCode', 'Easy', 'Linked List'),
        ('Linked List Cycle', 'LeetCode', 'Easy', 'Linked List'),
        ('LRU Cache', 'LeetCode', 'Medium', 'Linked List'),
        ('Binary Tree Inorder Traversal', 'LeetCode', 'Easy', 'Tree'),
        ('Maximum Depth of Binary Tree', 'LeetCode', 'Easy', 'Tree'),
        ('Binary Tree Level Order Traversal', 'LeetCode', 'Medium', 'Tree'),
        ('Validate Binary Search Tree', 'LeetCode', 'Medium', 'Tree'),
        ('Lowest Common Ancestor', 'LeetCode', 'Medium', 'Tree'),
        ('Binary Tree Maximum Path Sum', 'LeetCode', 'Hard', 'Tree'),
        ('Serialize and Deserialize Binary Tree', 'LeetCode', 'Hard', 'Tree'),
        ('Number of Islands', 'LeetCode', 'Medium', 'Graph'),
        ('Clone Graph', 'LeetCode', 'Medium', 'Graph'),
        ('Course Schedule', 'LeetCode', 'Medium', 'Graph'),
        ('Pacific Atlantic Water Flow', 'LeetCode', 'Medium', 'Graph'),
        ('Word Ladder', 'LeetCode', 'Hard', 'Graph'),
        ('Climbing Stairs', 'LeetCode', 'Easy', 'DP'),
        ('Coin Change', 'LeetCode', 'Medium', 'DP'),
        ('Longest Common Subsequence', 'LeetCode', 'Medium', 'DP'),
        ('Word Break', 'LeetCode', 'Medium', 'DP'),
        ('Longest Increasing Subsequence', 'LeetCode', 'Medium', 'DP'),
        ('Edit Distance', 'LeetCode', 'Hard', 'DP'),
        ('Regular Expression Matching', 'LeetCode', 'Hard', 'DP'),
        ('Valid Anagram', 'LeetCode', 'Easy', 'String'),
        ('Longest Palindromic Substring', 'LeetCode', 'Medium', 'String'),
        ('Group Anagrams', 'LeetCode', 'Medium', 'Hashing'),
        ('Top K Frequent Elements', 'LeetCode', 'Medium', 'Hashing'),
        ('Binary Search', 'LeetCode', 'Easy', 'Binary Search'),
        ('Search in Rotated Sorted Array', 'LeetCode', 'Medium', 'Binary Search'),
        ('Find Minimum in Rotated Sorted Array', 'LeetCode', 'Medium', 'Binary Search'),
        ('Jump Game', 'LeetCode', 'Medium', 'Greedy'),
        ('Meeting Rooms II', 'LeetCode', 'Medium', 'Greedy'),
        ('Basic Problems', 'HackerRank', 'Easy', 'Array'),
        ('Chef and Strings', 'CodeChef', 'Easy', 'String'),
        ('Implement Queue using Stack', 'LeetCode', 'Easy', 'Queue'),
        ('Sliding Window Maximum', 'LeetCode', 'Hard', 'Sliding Window'),
        ('Minimum Window Substring', 'LeetCode', 'Hard', 'Sliding Window'),
        ('Subarray Sum Equals K', 'LeetCode', 'Medium', 'Hashing'),
        ('Count Sort', 'HackerRank', 'Easy', 'Sorting'),
        ('Merge Sort', 'CodeChef', 'Medium', 'Sorting'),
        ('Fibonacci Using Recursion', 'HackerRank', 'Easy', 'Recursion'),
        ('Power Set', 'LeetCode', 'Medium', 'Recursion'),
    ]

    today = date.today()
    for i, (name, plat, diff, topic) in enumerate(problems_data):
        days_ago = random.randint(0, 60)
        solved   = (today - timedelta(days=days_ago)).isoformat()
        cursor.execute(
            "INSERT INTO problems (problem_name, platform, difficulty, topic, date_solved) VALUES (?,?,?,?,?)",
            (name, plat, diff, topic, solved)
        )

    # Study hours last 30 days
    for i in range(30):
        d = (today - timedelta(days=i)).isoformat()
        if random.random() > 0.2:
            cursor.execute(
                """INSERT OR IGNORE INTO study_hours (study_date, dsa, aptitude, python, core_subjects)
                   VALUES (?,?,?,?,?)""",
                (d, round(random.uniform(1,4),1), round(random.uniform(0,2),1),
                 round(random.uniform(0,2),1), round(random.uniform(0,1.5),1))
            )

    # Default goals
    goals = [
        ('300 LeetCode Problems', 300, 50, 'DSA'),
        ('100 Aptitude Tests', 100, 22, 'Aptitude'),
        ('50 Python Projects', 50, 12, 'Python'),
        ('OS & Networks Revision', 30, 8, 'Core'),
        ('DBMS Practice Sets', 20, 5, 'Core'),
        ('Mock Interviews', 25, 3, 'Interview'),
    ]
    for title, target, current, cat in goals:
        cursor.execute(
            "INSERT INTO goals (title, target, current, category) VALUES (?,?,?,?)",
            (title, target, current, cat)
        )

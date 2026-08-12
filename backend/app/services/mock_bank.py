"""Mock question bank used when LLM_API_KEY is not set."""

from app.models.schemas import Question

# Enough questions to cover 5 or 10 for any topic in local/dev.
_MOCK_POOL: list[dict] = [
    {
        "text": "What is the average time complexity of binary search on a sorted array?",
        "options": ["O(n)", "O(log n)", "O(n log n)", "O(1)"],
        "correctAnswer": 1,
        "explanation": "Binary search halves the search space each step, giving O(log n).",
    },
    {
        "text": "Which data structure is typically used for BFS?",
        "options": ["Stack", "Queue", "Min-heap", "Hash set only"],
        "correctAnswer": 1,
        "explanation": "BFS explores level by level using a queue.",
    },
    {
        "text": "What does a hash map provide on average for insert and lookup?",
        "options": ["O(n)", "O(log n)", "O(1)", "O(n log n)"],
        "correctAnswer": 2,
        "explanation": "Average-case hash map operations are constant time.",
    },
    {
        "text": "Which traversal visits a binary tree node before its children?",
        "options": ["Inorder", "Preorder", "Postorder", "Level-order only"],
        "correctAnswer": 1,
        "explanation": "Preorder is root, then left, then right.",
    },
    {
        "text": "What is the space complexity of an iterative in-place reverse of an array?",
        "options": ["O(n)", "O(log n)", "O(1)", "O(n^2)"],
        "correctAnswer": 2,
        "explanation": "Two-pointer reverse uses constant extra space.",
    },
    {
        "text": "In SQL, which clause filters rows before aggregation?",
        "options": ["HAVING", "WHERE", "ORDER BY", "LIMIT"],
        "correctAnswer": 1,
        "explanation": "WHERE filters rows; HAVING filters groups after aggregation.",
    },
    {
        "text": "Which SOLID principle suggests depending on abstractions?",
        "options": [
            "Single Responsibility",
            "Open/Closed",
            "Liskov Substitution",
            "Dependency Inversion",
        ],
        "correctAnswer": 3,
        "explanation": "Dependency Inversion: high-level modules depend on abstractions.",
    },
    {
        "text": "What does CAP theorem say a distributed system cannot guarantee all at once?",
        "options": [
            "Consistency, Availability, Partition tolerance",
            "Caching, Auth, Persistence",
            "CPU, Memory, Disk",
            "Create, Read, Update",
        ],
        "correctAnswer": 0,
        "explanation": "CAP: Consistency, Availability, and Partition tolerance.",
    },
    {
        "text": "In Java, which keyword prevents a class from being subclassed?",
        "options": ["static", "final", "private", "volatile"],
        "correctAnswer": 1,
        "explanation": "A final class cannot be extended.",
    },
    {
        "text": "Which indexing structure is commonly used for primary keys in relational DBs?",
        "options": ["Linked list", "B-tree / B+ tree", "Bloom filter only", "Graph"],
        "correctAnswer": 1,
        "explanation": "B-trees/B+ trees support efficient range and equality lookups.",
    },
]


def build_mock_questions(count: int) -> list[Question]:
    questions: list[Question] = []
    for i in range(count):
        item = _MOCK_POOL[i % len(_MOCK_POOL)]
        questions.append(
            Question(
                id=i + 1,
                text=item["text"],
                options=list(item["options"]),
                correctAnswer=item["correctAnswer"],
                explanation=item["explanation"],
            )
        )
    return questions

# question_bank.py
# Static interview question bank per skill, used to generate prep questions
# for the skills that are missing from a candidate's resume.

QUESTION_BANK = {
    "Spring Boot": [
        "What is dependency injection and how does Spring Boot implement it?",
        "Explain the purpose of @RestController and @RequestMapping.",
        "What is the difference between Spring and Spring Boot?",
        "How does Spring Boot auto-configuration work?",
        "What is an embedded server in Spring Boot, and why is it useful?",
    ],
    "Docker": [
        "What is the difference between a Docker image and a Docker container?",
        "Explain what a Dockerfile is and list 3 common instructions used in it.",
        "What is the purpose of Docker volumes?",
        "How is Docker different from a virtual machine?",
        "What does 'docker-compose' do, and when would you use it?",
    ],
    "AWS": [
        "What is the difference between EC2 and Lambda?",
        "Explain what an S3 bucket is used for.",
        "What is IAM in AWS and why is it important?",
        "How would you deploy a simple web app on AWS?",
        "What is the difference between horizontal and vertical scaling?",
    ],
    "Kubernetes": [
        "What is a Pod in Kubernetes?",
        "Explain the difference between a Deployment and a Service.",
        "What is the role of the kube-scheduler?",
        "How does Kubernetes handle scaling and self-healing?",
    ],
    "SQL": [
        "What is the difference between INNER JOIN and LEFT JOIN?",
        "Explain normalization and why it's used.",
        "What is a primary key vs a foreign key?",
        "Write a query to find the second-highest salary from an Employee table.",
        "What is the difference between WHERE and HAVING?",
    ],
    "DBMS": [
        "What is ACID in the context of databases?",
        "Explain the difference between DBMS and RDBMS.",
        "What are indexes and how do they improve performance?",
        "Explain normalization forms (1NF, 2NF, 3NF, BCNF) briefly.",
    ],
    "System Design": [
        "How would you design a URL shortener?",
        "What is the difference between horizontal and vertical scaling?",
        "Explain the CAP theorem.",
        "What is a load balancer and why is it needed?",
    ],
    "Git": [
        "What is the difference between git merge and git rebase?",
        "How do you resolve a merge conflict?",
        "What does 'git stash' do?",
        "Explain the difference between git fetch and git pull.",
    ],
    "REST API": [
        "What makes an API RESTful?",
        "Explain the difference between PUT and PATCH.",
        "What are HTTP status codes 401, 403, and 404 used for?",
        "What is statelessness in REST APIs?",
    ],
    "Microservices": [
        "What are the advantages and challenges of microservices vs a monolith?",
        "How do microservices typically communicate with each other?",
        "What is service discovery?",
    ],
    "JWT": [
        "What is a JWT and what are its three parts?",
        "How is a JWT different from a traditional session-based auth?",
        "What are the security risks of storing JWTs in localStorage?",
    ],
    "Docker/Kubernetes DevOps": [
        "Walk through a CI/CD pipeline you've built or understand.",
    ],
    "OOP": [
        "Explain the four pillars of OOP with examples.",
        "What is the difference between method overloading and overriding?",
        "What is an abstract class vs an interface?",
    ],
    "Machine Learning": [
        "What is the difference between supervised and unsupervised learning?",
        "Explain overfitting and how to prevent it.",
        "What is the bias-variance tradeoff?",
    ],
    "Computer Networks": [
        "Explain the OSI model layers briefly.",
        "What is the difference between TCP and UDP?",
        "What happens when you type a URL into a browser and press Enter?",
    ],
    "Operating Systems": [
        "What is the difference between a process and a thread?",
        "Explain deadlock and one way to prevent it.",
        "What is virtual memory?",
    ],
}

GENERIC_QUESTIONS = [
    "Can you explain the fundamentals of {skill}?",
    "What real-world problem would you use {skill} to solve?",
    "What's a common mistake beginners make with {skill}?",
]


def get_questions_for_skill(skill: str, limit: int = 4):
    if skill in QUESTION_BANK:
        return QUESTION_BANK[skill][:limit]
    return [q.format(skill=skill) for q in GENERIC_QUESTIONS][:limit]
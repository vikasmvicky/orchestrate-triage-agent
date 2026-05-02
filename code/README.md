Multi-Domain Support Triage Agent
Setup Instructions
Install Dependencies:Open the terminal in the code/ folder and run:pip install -r requirements.txt
Run the Agent:Ensure data/ and support_issues/ folders are in the parent directory.Run:python main.py
Approach Overview
I implemented a Rule-Based Safety Agent to strictly adhere to the "no hallucinations" constraint.

Safety & Escalation:
I defined a set of high-risk keywords (e.g., "fraud", "legal", "unauthorized").
If the ticket contains these, the system automatically escalates to a human agent to ensure safety.
Grounded Retrieval:
For standard tickets, I used a keyword-based retriever to find relevant documents in the provided corpus (data/ folder).
The system does not use external LLMs (like GPT) to generate text, preventing hallucinated policies.
Response Generation:
The response is constructed strictly using the text retrieved from the corpus.
If no documents are found, the system escalates to a human rather than guessing.
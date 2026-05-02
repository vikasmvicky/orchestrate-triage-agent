import logging
import re
from pathlib import Path
from collections import Counter
from utils import DATA_DIR

class SimpleRetriever:
    def __init__(self):
        self.documents = []
        self.load_corpus()

    def load_corpus(self):
        """
        Reads all text/md files from the data/ directory into memory.
        """
        logging.info("Loading support corpus...")
        if not DATA_DIR.exists():
            logging.error("Data directory not found!")
            return

        # Walk through all subfolders in data/
        for file_path in DATA_DIR.rglob("*.txt"): # You can add "*.md" here too
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Store metadata: relative path helps identify which company it belongs to
                    rel_path = file_path.relative_to(DATA_DIR)
                    self.documents.append({
                        "path": str(rel_path),
                        "content": content,
                        "raw_words": self._extract_words(content)
                    })
            except Exception as e:
                logging.warning(f"Failed to read {file_path}: {e}")
        
        logging.info(f"Loaded {len(self.documents)} documents into retriever.")

    def _extract_words(self, text):
        """Simple tokenizer to get words for matching."""
        # Lowercase and remove non-alphanumeric chars
        words = re.findall(r'\w+', text.lower())
        return set(words) # Use a set for faster intersection lookups

    def retrieve(self, query, top_k=3):
        """
        Finds the most relevant documents based on keyword overlap.
        """
        query_words = self._extract_words(query)
        scored_docs = []

        for doc in self.documents:
            # Calculate overlap score (Jaccard-ish)
            overlap = len(query_words.intersection(doc['raw_words']))
            
            if overlap > 0:
                scored_docs.append((overlap, doc))

        # Sort by score (descending) and take top K
        scored_docs.sort(key=lambda x: x[0], reverse=True)
        top_docs = [doc for score, doc in scored_docs[:top_k]]

        logging.info(f"Query: '{query}' -> Retrieved {len(top_docs)} docs.")
        return top_docs
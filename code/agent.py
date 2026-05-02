import logging
from retriever import SimpleRetriever
from config import (
    ESCALATION_KEYWORDS, 
    KEYWORDS_BUG, 
    KEYWORDS_FEATURE, 
    KEYWORDS_INVALID,
    RESPONSE_TEMPLATE
)

class TriageAgent:
    def __init__(self):
        self.retriever = SimpleRetriever()
        logging.info("TriageAgent initialized (Rule-Based / Schema V2).")

    def _classify_request_type(self, text):
        """
        Classify into: product_issue, feature_request, bug, invalid
        """
        text_lower = text.lower()
        
        # Check for Invalid (low effort/gibberish)
        # Simple check: very short or only contains common filler words
        if len(text) < 5:
            return "invalid"
        for word in KEYWORDS_INVALID:
            if word in text_lower and len(text) < 10:
                return "invalid"

        # Check for Bug
        for word in KEYWORDS_BUG:
            if word in text_lower:
                return "bug"

        # Check for Feature Request
        for word in KEYWORDS_FEATURE:
            if word in text_lower:
                return "feature_request"
        
        # Default: Product Issue
        return "product_issue"

    def _should_escalate(self, text):
        """Checks if escalation is needed based on risk."""
        text_lower = text.lower()
        for keyword in ESCALATION_KEYWORDS:
            if keyword in text_lower:
                return True
        return False

    def _get_product_area(self, filepath):
        """Extract area from file path."""
        parts = filepath.replace("\\", "/").split("/")
        if len(parts) > 1:
            topic = parts[-1].replace(".txt", "").replace(".md", "").replace("_", " ").title()
            return topic
        return "General"

    def process_ticket(self, issue_text, company):
        """
        Processes a single ticket row.
        """
        
        # 1. Classify Request Type
        request_type = self._classify_request_type(issue_text)
        
        # 2. Safety Check (Escalation Logic)
        escalate = self._should_escalate(issue_text)
        
        # If request is invalid, we might just reply saying so, or escalate. 
        # Per rules: "decide whether to reply or escalate".
        # Let's treat Invalid as 'replied' with a standard message unless high risk.
        
        justification = ""
        response_content = ""
        product_area = "General"
        status = "replied" # Default

        if escalate:
            status = "escalated"
            justification = "Issue contains sensitive keywords or high-risk indicators (billing/legal/security). Escalated to human agent."
            response_content = "This request involves sensitive information or a potential security issue. It has been escalated to a human specialist for immediate review."
            logging.info(f"Decision: ESCALATED (Risk detected)")

        elif request_type == "invalid":
            justification = "Ticket appears to be spam, test, or irrelevant."
            response_content = "This ticket does not appear to contain a valid support request. If this is an error, please provide more details."
            logging.info(f"Decision: REPLIED (Invalid)")

        elif request_type == "feature_request":
            # Usually feature requests don't need docs, but we try to find info
            justification = "User requesting a new feature or improvement."
            response_content = "Thank you for your suggestion. While we cannot implement custom features on demand, your feedback has been noted for our product team."
            logging.info(f"Decision: REPLIED (Feature Request)")

        else:
            # 3. Retrieve Documentation (For Bugs & Product Issues)
            docs = self.retriever.retrieve(issue_text)
            
            if docs:
                best_doc = docs[0]
                product_area = self._get_product_area(best_doc['path'])
                doc_text = best_doc['content']
                
                response_content = RESPONSE_TEMPLATE.format(context=doc_text)
                
                justification = f"Identified as '{request_type}'. Retrieved relevant documentation from corpus ({best_doc['path']})."
                logging.info(f"Decision: REPLIED (Retrieved from {best_doc['path']})")
            else:
                # No docs found -> Escalate (Safer)
                status = "escalated"
                justification = "No relevant documentation found in corpus for this query."
                response_content = "We could not find specific documentation for your query. A human agent will review this shortly to assist you."
                logging.info(f"Decision: ESCALATED (No docs found)")

        return {
            "status": status,
            "request_type": request_type,
            "product_area": product_area,
            "response": response_content,
            "justification": justification
        }
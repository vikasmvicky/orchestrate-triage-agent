import logging
import pandas as pd
import time
import os
from utils import setup_logging, save_predictions
from agent import TriageAgent

def main():
    # 1. Setup
    setup_logging()
    logging.info("Starting Multi-Domain Support Triage System...")

    # 2. Load Data
    # FIXED: Correct filename to 'support_issues.csv'
    file_path = "support_issues/support_issues.csv"
    
    from utils import ROOT_DIR
    
    # Try to read relative to script first, fallback to absolute path
    if os.path.exists(file_path):
        # FIXED: on_bad_lines='skip' handles the ParserError
        df = pd.read_csv(file_path, on_bad_lines='skip')
    else:
        df = pd.read_csv(ROOT_DIR / "support_issues" / "support_issues.csv", on_bad_lines='skip')

    logging.info(f"Loaded {len(df)} tickets from CSV.")
    logging.info(f"Columns: {df.columns.tolist()}")

    # 3. Initialize Agent
    agent = TriageAgent()

    results = []

    # The input columns in the CSV are Capitalized: Issue, Subject, Company
    text_column = 'Issue'
    
    # 4. Process Tickets
    for index, row in df.iterrows():
        issue_text = row.get(text_column, "")
        company = row.get('Company', None)
        subject = row.get('Subject', "")
        
        if not issue_text or pd.isna(issue_text):
            logging.warning(f"Row {index} has empty issue text, skipping.")
            continue

        try:
            # Get decision from agent
            decision = agent.process_ticket(issue_text, company)
            
            # Build the output row matching the required schema
            results.append({
                "issue": issue_text,
                "subject": subject,
                "company": company,
                "response": decision['response'],
                "product_area": decision['product_area'],
                "status": decision['status'],
                "request_type": decision['request_type'],
                "justification": decision['justification']
            })
            
            # Small delay for stability
            time.sleep(0.1)

        except Exception as e:
            logging.error(f"Failed to process row {index}: {e}")
            # Fallback entry for errors
            results.append({
                "issue": issue_text,
                "subject": subject,
                "company": company,
                "response": "System Error. Escalating to human.",
                "product_area": "General",
                "status": "escalated",
                "request_type": "invalid",
                "justification": "Critical error during processing."
            })

    # 5. Save Output
    output_df = pd.DataFrame(results)
    save_predictions(output_df)
    logging.info("Processing complete.")

if __name__ == "__main__":
    main()
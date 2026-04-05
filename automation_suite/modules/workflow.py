from utils.logger import setup_logger
from modules import WebScraper, FileOrganizer, EmailSender

logger = setup_logger("workflow", "workflow.log")

class WorkflowAutomation:
    """Orchestrates multiple modules to run combined tasks."""
    def __init__(self):
        self.scraper = WebScraper()
        self.email_sender = EmailSender()
        self.file_organizer = FileOrganizer()

    def daily_report_workflow(self, url, recipient):
        """Example Workflow: Scrape data, save it, email a success notification."""
        logger.info("Starting daily report workflow...")
        try:
            # 1. Scrape data
            html = self.scraper.fetch(url)
            if not html:
                raise Exception("Failed to fetch data.")
            
            # Simple mock parsing
            parsed_data = [{"url": url, "status": "Success", "length": len(html)}]
            
            # 2. Export data
            filename = "daily_report.json"
            self.scraper.export_data(parsed_data, filename, fmt="json")
            
            # 3. Email notification
            subject = "Daily Automation Report"
            body = f"The daily report was successfully generated and saved as {filename}.\n\nScraped URL: {url}"
            self.email_sender.send_email(recipient, subject, body)
            
            logger.info("Daily report workflow completed successfully.")
            return True
            
        except Exception as e:
            logger.error(f"Daily report workflow failed: {e}")
            return False

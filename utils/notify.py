"""
Notification utility for BackupForge
"""
import requests
import json
from utils.logging import setup_logging

def send_slack_notification(webhook_url, message, status='info'):
    """Send a notification to Slack using a webhook"""
    logger = setup_logging()
    
    try:
        # Format the message based on status
        if status == 'success':
            color = "good"
            title = "Backup Success"
        elif status == 'error':
            color = "danger"
            title = "Backup Error"
        else:
            color = "#3AA3E3"
            title = "Backup Notification"
        
        payload = {
            "text": title,
            "attachments": [
                {
                    "color": color,
                    "fields": [
                        {
                            "title": title,
                            "value": message,
                            "short": False
                        }
                    ]
                }
            ]
        }
        
        response = requests.post(
            webhook_url,
            data=json.dumps(payload),
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            logger.info("Slack notification sent successfully")
            return True
        else:
            logger.error(f"Failed to send Slack notification: {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"Error sending Slack notification: {str(e)}")
        return False

def send_backup_completion_notification(webhook_url, db_type, database, status, details=""):
    """Send a backup completion notification"""
    if status == 'success':
        message = f"Backup completed successfully for {db_type} database: {database}"
        status_type = 'success'
    else:
        message = f"Backup failed for {db_type} database: {database}. {details}"
        status_type = 'error'
    
    if webhook_url:
        return send_slack_notification(webhook_url, message, status_type)
    else:
        return False

def send_restore_completion_notification(webhook_url, db_type, database, status, details=""):
    """Send a restore completion notification"""
    if status == 'success':
        message = f"Restore completed successfully for {db_type} database: {database}"
        status_type = 'success'
    else:
        message = f"Restore failed for {db_type} database: {database}. {details}"
        status_type = 'error'
    
    if webhook_url:
        return send_slack_notification(webhook_url, message, status_type)
    else:
        return False
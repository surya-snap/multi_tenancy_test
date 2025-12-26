from itertools import islice
import csv
from collections import defaultdict
from datetime import datetime
from django.utils import timezone
from common.tenant_context import get_current_tenant
from apps.support_tickets.models import TicketPriority, TicketStatus, SupportTicket, TicketImpact

class ImporterService:
    
    @staticmethod
    def parse_date(date_str):
        """Parse date from CSV format '29/May/2023 6:43 AM' to Django datetime"""
        try:
            # Parse the date string in the format: "29/May/2023 6:43 AM"
            dt = datetime.strptime(date_str, "%d/%b/%Y %I:%M %p")
            # Make it timezone-aware
            return timezone.make_aware(dt)
        except (ValueError, AttributeError):
            # If parsing fails, return current time
            return timezone.now()
    
    @staticmethod
    def import_dummy_data():
        try:
            print(f"Importing dummy data for tenant: {get_current_tenant()}")
            count = 0
            
            with open("jira-dataset/GFG_FINAL.csv", "r") as f:
                reader = csv.DictReader(f)

                created_statuses = set()
                created_priorities = set()
                created_impacts = set()
                STATUS_COLUMN = "Status"
                PRIORITY_COLUMN = "Priority"
                IMPACT_COLUMN = "Custom field (Impact)"
                ID_COLUMN = "Issue id"
                SUMMARY_COLUMN = "Summary"
                DESCRIPTION_COLUMN = "Description"
                CREATED_COLUMN = "Created"
                UPDATED_COLUMN = "Updated"
                
                for row in islice(reader, 100):
                    if row[STATUS_COLUMN] not in created_statuses or not TicketStatus.objects.filter(name=row[STATUS_COLUMN]).exists():
                        TicketStatus.objects.create(name=row[STATUS_COLUMN])
                        created_statuses.add(row[STATUS_COLUMN])
                    if row[PRIORITY_COLUMN] not in created_priorities or not TicketPriority.objects.filter(name=row[PRIORITY_COLUMN]).exists():
                        TicketPriority.objects.create(name=row[PRIORITY_COLUMN])
                        created_priorities.add(row[PRIORITY_COLUMN])
                    if row[IMPACT_COLUMN] not in created_impacts or not TicketImpact.objects.filter(name=row[IMPACT_COLUMN]).exists():
                        TicketImpact.objects.create(name=row[IMPACT_COLUMN])
                        created_impacts.add(row[IMPACT_COLUMN])
                    
                    SupportTicket.objects.update_or_create(
                        title=row[ID_COLUMN] + " - " + row[SUMMARY_COLUMN],
                        defaults={
                            "description": row[DESCRIPTION_COLUMN],
                            "priority": TicketPriority.objects.filter(name=row[PRIORITY_COLUMN]).last(),
                            "status": TicketStatus.objects.filter(name=row[STATUS_COLUMN]).last(),
                            "impact": TicketImpact.objects.filter(name=row[IMPACT_COLUMN]).last(),
                            "created_at": ImporterService.parse_date(row[CREATED_COLUMN]),
                            "updated_at": ImporterService.parse_date(row[UPDATED_COLUMN]),
                        }
                    )
                    count += 1

            return {'success': True, 'count': count}
        
        except FileNotFoundError:
            return {'success': False, 'error': 'Dataset file not found. Please ensure jira-dataset/GFG_FINAL.csv exists.'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
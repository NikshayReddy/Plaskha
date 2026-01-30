from django.core.management.base import BaseCommand
from medicines.models import ReimbursementPolicy, Medicine
import random

class Command(BaseCommand):
    help = 'Generate mock reimbursement policies'

    def handle(self, *args, **kwargs):
        # Get unique manufacturers
        manufacturers = Medicine.objects.values_list('manufacturer_name', flat=True).distinct()
        
        policies = []
        for manufacturer in manufacturers:
            # Randomly assign a policy
            coverage = random.choice([30, 50, 70, 80, 90, 100])
            policy_name = f"Tier {random.choice([1, 2, 3])} Plan"
            
            policies.append(ReimbursementPolicy(
                manufacturer_name=manufacturer,
                policy_name=policy_name,
                coverage_percentage=coverage
            ))
            
            if len(policies) >= 5000:
                ReimbursementPolicy.objects.bulk_create(policies)
                policies = []
                self.stdout.write(self.style.SUCCESS('Created batch of 5000 policies'))

        if policies:
            ReimbursementPolicy.objects.bulk_create(policies)
            
        self.stdout.write(self.style.SUCCESS('Successfully generated mock reimbursement policies'))

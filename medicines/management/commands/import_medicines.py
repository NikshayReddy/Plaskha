import csv
import os
from django.core.management.base import BaseCommand
from medicines.models import Medicine
from django.conf import settings

class Command(BaseCommand):
    help = 'Import medicines from CSV file'

    def handle(self, *args, **kwargs):
        file_path = os.path.join(settings.BASE_DIR, 'A_Z_medicines_dataset_of_India.csv')
        
        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f'File not found: {file_path}'))
            return

        with open(file_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            medicines = []
            for row in reader:
                # Handle boolean field
                is_discontinued = row['Is_discontinued'].strip().upper() == 'TRUE'
                
                # Handle price (remove empty or invalid prices if necessary, though assumed valid here)
                try:
                    price = float(row['price(₹)'])
                except ValueError:
                    price = 0.0

                medicine = Medicine(
                    name=row['name'],
                    price=price,
                    is_discontinued=is_discontinued,
                    manufacturer_name=row['manufacturer_name'],
                    type=row['type'],
                    pack_size_label=row['pack_size_label'],
                    short_composition1=row['short_composition1'],
                    short_composition2=row['short_composition2']
                )
                medicines.append(medicine)
                
                # Bulk create in chunks to avoid memory issues
                if len(medicines) >= 5000:
                    Medicine.objects.bulk_create(medicines)
                    medicines = []
                    self.stdout.write(self.style.SUCCESS('Imported batch of 5000 medicines'))

            if medicines:
                Medicine.objects.bulk_create(medicines)
                self.stdout.write(self.style.SUCCESS(f'Imported remaining {len(medicines)} medicines'))
                
        self.stdout.write(self.style.SUCCESS('Successfully imported all medicines'))

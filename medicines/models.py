from django.db import models

class Medicine(models.Model):
    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    is_discontinued = models.BooleanField(default=False)
    manufacturer_name = models.CharField(max_length=255)
    type = models.CharField(max_length=100)
    pack_size_label = models.CharField(max_length=255)
    short_composition1 = models.CharField(max_length=255, blank=True, null=True)
    short_composition2 = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.name

class ReimbursementPolicy(models.Model):
    manufacturer_name = models.CharField(max_length=255)
    policy_name = models.CharField(max_length=100)
    coverage_percentage = models.IntegerField()
    
    def __str__(self):
        return f"{self.manufacturer_name} - {self.coverage_percentage}%"

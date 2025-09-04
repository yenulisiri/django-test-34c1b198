from django.db import models
from django.contrib.auth.models import User

class Calculation(models.Model):
    input1 = models.DecimalField(max_digits=20, decimal_places=10)
    input2 = models.DecimalField(max_digits=20, decimal_places=10)
    operation = models.CharField(max_length=10, choices=[
        ('add', 'Addition'),
        ('subtract', 'Subtraction'),
        ('multiply', 'Multiplication'),
        ('divide', 'Division'),
    ])
    result = models.DecimalField(max_digits=20, decimal_places=10, blank=True, null=True)
    error = models.CharField(max_length=255, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.input1} {self.operation} {self.input2} = {self.result or self.error}"

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.operation == 'divide' and self.input2 == 0:
            raise ValidationError("Division by zero is not allowed.")

    def save(self, *args, **kwargs):
        self.clean()  # Validate before saving

        try:
            if self.operation == 'add':
                self.result = self.input1 + self.input2
            elif self.operation == 'subtract':
                self.result = self.input1 - self.input2
            elif self.operation == 'multiply':
                self.result = self.input1 * self.input2
            elif self.operation == 'divide':
                self.result = self.input1 / self.input2
            self.error = None
        except Exception as e:
            self.result = None
            self.error = str(e)

        super().save(*args, **kwargs)
from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation

class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = ['id', 'input1', 'input2', 'operation', 'result', 'error', 'timestamp']
        read_only_fields = ['id', 'result', 'error', 'timestamp']

    def validate(self, data):
        """
        Check that input2 is not zero if operation is divide.
        """
        if data['operation'] == 'divide' and data['input2'] == 0:
            raise serializers.ValidationError("Division by zero is not allowed.")
        return data
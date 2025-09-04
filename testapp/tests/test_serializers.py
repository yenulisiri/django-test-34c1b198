from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer
from decimal import Decimal

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_serializer_valid_data(self):
        data = {
            'input1': Decimal('5.0'),
            'input2': Decimal('3.0'),
            'operation': 'add'
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        validated_data = serializer.validated_data
        self.assertEqual(validated_data['input1'], Decimal('5.0'))
        self.assertEqual(validated_data['input2'], Decimal('3.0'))
        self.assertEqual(validated_data['operation'], 'add')
        calculation = serializer.save()

        self.assertEqual(calculation.input1, Decimal('5.0'))
        self.assertEqual(calculation.input2, Decimal('3.0'))
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, Decimal('8.0'))
        self.assertIsNone(calculation.error)

    def test_serializer_invalid_data(self):
        data = {
            'input1': Decimal('5.0'),
            'input2': Decimal('0.0'),
            'operation': 'divide'
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("Division by zero is not allowed.", serializer.errors['non_field_errors'])

        data = {
            'input1': Decimal('5.0'),
            'operation': 'add'
        }

        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('input2', serializer.errors)
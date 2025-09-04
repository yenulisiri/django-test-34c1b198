from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from decimal import Decimal

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_model_creation(self):
        calculation = Calculation.objects.create(
            input1=Decimal('5.0'),
            input2=Decimal('3.0'),
            operation='add'
        )
        self.assertEqual(calculation.input1, Decimal('5.0'))
        self.assertEqual(calculation.input2, Decimal('3.0'))
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, Decimal('8.0'))
        self.assertIsNone(calculation.error)

    def test_model_validation(self):
        with self.assertRaises(ValidationError) as context:
            Calculation.objects.create(
                input1=Decimal('5.0'),
                input2=Decimal('0.0'),
                operation='divide'
            )
        self.assertEqual(str(context.exception), "['Division by zero is not allowed.']")

        calculation = Calculation(
            input1=Decimal('5.0'),
            input2=Decimal('2.0'),
            operation='divide'
        )
        try:
            calculation.clean()
        except ValidationError:
            self.fail("ValidationError raised unexpectedly.")
        calculation.save()
        self.assertEqual(calculation.result, Decimal('2.5'))


    def test_model_methods(self):
        calculation_add = Calculation.objects.create(
            input1=Decimal('5.0'),
            input2=Decimal('3.0'),
            operation='add'
        )
        self.assertEqual(str(calculation_add), "5.0000000000 add 3.0000000000 = 8.0000000000")

        calculation_div_by_zero = Calculation.objects.create(
            input1=Decimal('5.0'),
            input2=Decimal('0.0'),
            operation='divide',
            result=None,
            error="Division by zero is not allowed."
        )
        calculation_div_by_zero.result = None
        calculation_div_by_zero.save()
        self.assertEqual(str(calculation_div_by_zero), "5.0000000000 divide 0.0000000000 = Division by zero is not allowed.")

    def test_calculation_operations(self):
        calculation_add = Calculation.objects.create(input1=Decimal('5.0'), input2=Decimal('3.0'), operation='add')
        self.assertEqual(calculation_add.result, Decimal('8.0'))

        calculation_subtract = Calculation.objects.create(input1=Decimal('5.0'), input2=Decimal('3.0'), operation='subtract')
        self.assertEqual(calculation_subtract.result, Decimal('2.0'))

        calculation_multiply = Calculation.objects.create(input1=Decimal('5.0'), input2=Decimal('3.0'), operation='multiply')
        self.assertEqual(calculation_multiply.result, Decimal('15.0'))

        calculation_divide = Calculation.objects.create(input1=Decimal('6.0'), input2=Decimal('3.0'), operation='divide')
        self.assertEqual(calculation_divide.result, Decimal('2.0'))

        calculation_divide_zero = Calculation(input1=Decimal('6.0'), input2=Decimal('0.0'), operation='divide')
        with self.assertRaises(ValidationError):
            calculation_divide_zero.clean()
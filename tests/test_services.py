import unittest
import os
from src.services.formatters import format_currency_co, format_weight_co

class TestServices(unittest.TestCase):
    
    def test_format_currency(self):
        self.assertEqual(format_currency_co(1000.50), "1.000,50")
        self.assertEqual(format_currency_co(1000000), "1.000.000,00")
        self.assertEqual(format_currency_co(0), "0,00")
        
    def test_format_weight(self):
        self.assertEqual(format_weight_co(50.5), "50,50 kg")
        self.assertEqual(format_weight_co(1000), "1.000,00 kg")

if __name__ == '__main__':
    unittest.main()

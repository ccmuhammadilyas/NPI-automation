"""
NPI Service - Wraps a.py functions for Django API usage
"""
import sys
import os

# Add project root to Python path for a.py import
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.append(project_root)

from a import get_npi_full_data_by_number, search_npi_full_data_by_name

class NPILookupService:
    @staticmethod
    def lookup_by_npi(npi_number):
        return get_npi_full_data_by_number(str(npi_number))

    @staticmethod
    def lookup_by_name(first_name, last_name, middle_name=None):
        return search_npi_full_data_by_name(first_name, last_name, middle_name)

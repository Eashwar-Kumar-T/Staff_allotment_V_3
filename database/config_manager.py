"""
Configuration Manager for date-specific exam configurations
"""

import json
import os
from typing import Dict, List, Tuple
from database.models import DateConfiguration, Room, ExamSettings
from config import DB_FILES


class ConfigurationManager:
    """Manages date-specific room and exam configurations"""

    def __init__(self):
        """Initialize configuration manager"""
        self.configurations: Dict[str, dict] = {}

    def load_configurations(self):
        """Load configurations from file"""
        try:
            if os.path.exists(DB_FILES['classes']):
                with open(DB_FILES['classes'], 'r') as f:
                    self.configurations = json.load(f)
        except Exception as e:
            print(f"Error loading configurations: {str(e)}")
            self.configurations = {}

    def save_configurations(self) -> bool:
        """
        Save configurations to file

        Returns:
            True if successful, False otherwise
        """
        try:
            # Ensure data directory exists
            os.makedirs(os.path.dirname(DB_FILES['classes']), exist_ok=True)

            # Save configurations
            with open(DB_FILES['classes'], 'w') as f:
                json.dump(self.configurations, f, indent=4)
            return True
        except Exception as e:
            print(f"Error saving configurations: {str(e)}")
            return False

    def get_date_config(self, date: str) -> dict:
        """
        Get configuration for a specific date

        Args:
            date: Date string (YYYY-MM-DD format)

        Returns:
            Configuration dictionary with 'rooms' and 'settings'
        """
        return self.configurations.get(date, {
            'rooms': [],
            'settings': {
                'reporting_time': '',
                'assessment_name': '',
                'exam_time': '',
                'exam_details': ''
            }
        })

    def get_date_config_object(self, date: str) -> DateConfiguration:
        """
        Get configuration for a specific date as DateConfiguration object

        Args:
            date: Date string (YYYY-MM-DD format)

        Returns:
            DateConfiguration instance
        """
        config_dict = self.get_date_config(date)
        return DateConfiguration.from_dict(date, config_dict)

    def set_date_config(self, date: str, config: dict) -> bool:
        """
        Set configuration for a specific date

        Args:
            date: Date string (YYYY-MM-DD format)
            config: Configuration dictionary

        Returns:
            True if successful, False otherwise
        """
        self.configurations[date] = config
        return self.save_configurations()

    def set_date_config_object(self, date_config: DateConfiguration) -> bool:
        """
        Set configuration using DateConfiguration object

        Args:
            date_config: DateConfiguration instance

        Returns:
            True if successful, False otherwise
        """
        config_dict = date_config.to_dict()
        return self.set_date_config(date_config.date, config_dict)

    def get_all_dates(self) -> List[str]:
        """
        Get list of all configured dates

        Returns:
            Sorted list of date strings
        """
        return sorted(self.configurations.keys())

    def get_configured_dates(self) -> List[str]:
        """
        Get list of all configured dates (alias for get_all_dates)

        Returns:
            Sorted list of date strings
        """
        return self.get_all_dates()

    def clear_configurations(self):
        """Clear all configurations"""
        self.configurations = {}
        self.save_configurations()

    def delete_date_config(self, date: str) -> bool:
        """
        Delete configuration for a specific date

        Args:
            date: Date string to delete

        Returns:
            True if successful, False otherwise
        """
        if date in self.configurations:
            del self.configurations[date]
            return self.save_configurations()
        return False

    def validate_config(self, config: dict) -> Tuple[bool, str]:
        """
        Validate a configuration dictionary

        Args:
            config: Configuration dictionary to validate

        Returns:
            Tuple of (is_valid, message)
        """
        try:
            # Check basic structure
            if not isinstance(config, dict):
                return False, "Invalid configuration format"

            if 'rooms' not in config:
                return False, "Missing rooms configuration"

            if 'settings' not in config:
                return False, "Missing settings configuration"

            # Validate rooms
            for room in config['rooms']:
                required_keys = ['room_no', 'girls_only', 'single_staff']
                if not all(key in room for key in required_keys):
                    return False, f"Invalid room configuration: {room}"

            # Validate settings
            required_settings = ['reporting_time', 'assessment_name', 'exam_time', 'exam_details']
            if not all(key in config['settings'] for key in required_settings):
                return False, "Missing required settings"

            return True, "Configuration is valid"

        except Exception as e:
            return False, f"Validation error: {str(e)}"

    def has_config_for_date(self, date: str) -> bool:
        """
        Check if configuration exists for a date

        Args:
            date: Date string to check

        Returns:
            True if configuration exists
        """
        return date in self.configurations

    def get_total_rooms_count(self) -> int:
        """
        Get total number of rooms across all dates

        Returns:
            Total room count
        """
        total = 0
        for config in self.configurations.values():
            total += len(config.get('rooms', []))
        return total

    def get_rooms_for_date(self, date: str) -> List[Room]:
        """
        Get list of Room objects for a specific date

        Args:
            date: Date string

        Returns:
            List of Room instances
        """
        config = self.get_date_config(date)
        rooms = []
        for room_data in config.get('rooms', []):
            rooms.append(Room.from_dict(room_data))
        return rooms

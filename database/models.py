"""
Data models for Staff Allotment System
Contains dataclasses representing core entities
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class Staff:
    """Represents a staff member"""
    staff_name: str
    staff_dept: str
    staff_gender: str
    staff_role: str = ""
    employee_id: str = ""

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'employee_id': self.employee_id,
            'staff_name': self.staff_name,
            'staff_dept': self.staff_dept,
            'staff_gender': self.staff_gender,
            'staff_role': self.staff_role
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Staff':
        """Create Staff instance from dictionary"""
        return cls(
            employee_id=data.get('employee_id', ''),
            staff_name=data.get('staff_name', ''),
            staff_dept=data.get('staff_dept', ''),
            staff_gender=data.get('staff_gender', ''),
            staff_role=data.get('staff_role', '')
        )

    def is_male(self) -> bool:
        """Check if staff member is male"""
        return self.staff_gender.upper() in ['M', 'MALE']

    def is_female(self) -> bool:
        """Check if staff member is female"""
        return self.staff_gender.upper() in ['F', 'FEMALE']


@dataclass
class Room:
    """Represents an examination room/hall"""
    room_no: str
    girls_only: bool = False
    single_staff: bool = False

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'room_no': self.room_no,
            'girls_only': self.girls_only,
            'single_staff': self.single_staff
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Room':
        """Create Room instance from dictionary"""
        return cls(
            room_no=data.get('room_no', ''),
            girls_only=data.get('girls_only', False),
            single_staff=data.get('single_staff', False)
        )

    def get_required_staff_count(self) -> int:
        """Get number of staff required for this room"""
        return 1 if self.single_staff else 2

    def requires_female_staff(self) -> bool:
        """Check if room requires female staff"""
        return self.girls_only


@dataclass
class ExamSettings:
    """Represents examination settings for a specific date"""
    reporting_time: str = ""
    assessment_name: str = ""
    exam_time: str = ""
    exam_details: str = ""

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'reporting_time': self.reporting_time,
            'assessment_name': self.assessment_name,
            'exam_time': self.exam_time,
            'exam_details': self.exam_details
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'ExamSettings':
        """Create ExamSettings instance from dictionary"""
        return cls(
            reporting_time=data.get('reporting_time', ''),
            assessment_name=data.get('assessment_name', ''),
            exam_time=data.get('exam_time', ''),
            exam_details=data.get('exam_details', '')
        )


@dataclass
class DateConfiguration:
    """Represents configuration for a specific exam date"""
    date: str
    rooms: List[Room] = field(default_factory=list)
    settings: ExamSettings = field(default_factory=ExamSettings)

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'rooms': [room.to_dict() for room in self.rooms],
            'settings': self.settings.to_dict()
        }

    @classmethod
    def from_dict(cls, date: str, data: dict) -> 'DateConfiguration':
        """Create DateConfiguration instance from dictionary"""
        rooms = [Room.from_dict(r) for r in data.get('rooms', [])]
        settings = ExamSettings.from_dict(data.get('settings', {}))
        return cls(date=date, rooms=rooms, settings=settings)

    def calculate_requirements(self) -> tuple[int, int, int]:
        """
        Calculate staff requirements
        Returns: (total_required, female_required, male_possible)
        """
        total_required = 0
        female_required = 0

        for room in self.rooms:
            count = room.get_required_staff_count()
            total_required += count
            if room.requires_female_staff():
                female_required += count

        male_possible = total_required - female_required
        return total_required, female_required, male_possible


@dataclass
class Allotment:
    """Represents staff allotment for a room"""
    room_no: str
    staff: List[Staff] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'room_no': self.room_no,
            'staff': [s.to_dict() for s in self.staff]
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Allotment':
        """Create Allotment instance from dictionary"""
        staff_list = []
        for s in data.get('staff', []):
            if isinstance(s, dict):
                staff_list.append(Staff.from_dict(s))
        return cls(room_no=data.get('room_no', ''), staff=staff_list)


@dataclass
class Hall:
    """Represents an examination hall/building"""
    hall_name: str
    rooms: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'hall_name': self.hall_name,
            'rooms': self.rooms
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Hall':
        """Create Hall instance from dictionary"""
        return cls(
            hall_name=data.get('hall_name', ''),
            rooms=data.get('rooms', [])
        )


@dataclass
class SubjectClass:
    """Represents a subject-to-class mapping"""
    subject_code: str
    classes: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'subject_code': self.subject_code,
            'classes': self.classes
        }


@dataclass
class SubjectHandler:
    """Represents staff assigned to handle a subject"""
    subject_code: str
    staff: List[Staff] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'subject_code': self.subject_code,
            'staff': [s.to_dict() for s in self.staff]
        }

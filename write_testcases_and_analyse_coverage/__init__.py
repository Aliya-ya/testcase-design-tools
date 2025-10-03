from dataclasses import dataclass
from typing import List, Dict
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

@dataclass
class Requirement:
    id: str
    description: str
    priority: str  # HIGH/MEDIUM/LOW
    category: str = "functional"  # functional/performance/security

@dataclass
class TestCase:
    id: str
    title: str
    steps: List[str]
    expected_result: str
    covered_requirements: List[str]
    test_type: str = "functional"
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class Client:
    id: int
    email: str

@dataclass
class Appointment:
    id: Optional[int]
    client_id: int
    when: datetime
    notes: str = ""

@dataclass
class Invoice:
    id: Optional[int]
    appointment_id: int
    total: int

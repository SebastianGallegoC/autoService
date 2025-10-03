from .ports import Repository, EmailService, TimeProvider
from .domain import Appointment, Invoice

class AutoServiceManager:
    def __init__(self, repo: Repository, email: EmailService, clock: TimeProvider):
        self.repo = repo
        self.email = email
        self.clock = clock

    def book_and_bill(self, client_id: int, total: int, notes: str = "") -> int:
        self.repo.begin()
        try:
            when = self.clock.now()
            appt = self.repo.create_appointment(Appointment(id=None, client_id=client_id, when=when, notes=notes))
            self.repo.create_invoice(Invoice(id=None, appointment_id=appt.id, total=total))
            client = self.repo.get_client(client_id)
            self.email.send(client.email, "Tu cita", f"Confirmada para {when.isoformat()}")
            self.repo.commit()
            return appt.id  # type: ignore[return-value]
        except Exception:
            self.repo.rollback()
            raise
            self.repo.commit()
            return appt.id  # type: ignore[return-value]
        except Exception:
            self.repo.rollback()
            raise

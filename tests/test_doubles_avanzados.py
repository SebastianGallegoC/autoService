from tests.conftest import SpyEmail, FakeClock
from autoservice.services import AutoServiceManager

def test_si_falla_email_hay_rollback(transactional_repo, conn, fake_clock):
    conn.execute("INSERT INTO client(id,email) VALUES(?,?)", (1,"x@y.com"))

    failing_email = SpyEmail(should_fail=True)
    svc = AutoServiceManager(transactional_repo, failing_email, fake_clock)

    try:
        svc.book_and_bill(1, 100000)
        assert False, "debió lanzar"
    except Exception:
        pass

    n_appt = conn.execute("SELECT COUNT(*) FROM appointment").fetchone()[0]
    n_inv = conn.execute("SELECT COUNT(*) FROM invoice").fetchone()[0]
    assert n_appt == 0 and n_inv == 0
    n_inv = conn.execute("SELECT COUNT(*) FROM invoice").fetchone()[0]
    assert n_appt == 0 and n_inv == 0

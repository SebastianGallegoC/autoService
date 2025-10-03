import pytest
from autoservice.domain import Client
from autoservice.infra_sqlite import SQLiteRepository

def test_insert_persiste_y_rollback_auto(transactional_repo):
    transactional_repo.conn.execute("INSERT INTO client(id,email) VALUES(?,?)", (1,"a@b.com"))

    from datetime import datetime
    a = transactional_repo.create_appointment(
        __import__("autoservice").autoservice.domain.Appointment(None, 1, datetime(2025,1,1,10,0))
    )
    assert a.id is not None

    count = transactional_repo.conn.execute("SELECT COUNT(*) FROM appointment").fetchone()[0]
    assert count == 1

def test_rollback_dejo_bd_limpia(repo, conn):
    count = conn.execute("SELECT COUNT(*) FROM appointment").fetchone()[0]
    assert count == 0

def test_fk_client_inexistente_debe_fallar(transactional_repo):
    from datetime import datetime
    with pytest.raises(Exception):
        transactional_repo.create_appointment(
            __import__("autoservice").autoservice.domain.Appointment(None, 999, datetime(2025,1,1,10,0))
        )

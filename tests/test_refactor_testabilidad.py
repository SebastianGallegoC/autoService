def test_inyeccion_permite_controlar_tiempo_y_email(svc, spy_email, conn):
    conn.execute("INSERT INTO client(id,email) VALUES(?,?)", (1,"cliente@test.com"))

    appt_id = svc.book_and_bill(client_id=1, total=50000, notes="Cambio de aceite")

    assert len(spy_email.sent) == 1
    to, subject, body = spy_email.sent[0]
    assert to == "cliente@test.com"
    assert "2025-01-01T09:00:00" in body

    assert appt_id is not None
    n_invoice = conn.execute("SELECT COUNT(*) FROM invoice").fetchone()[0]
    assert n_invoice == 1
    n_invoice = conn.execute("SELECT COUNT(*) FROM invoice").fetchone()[0]
    assert n_invoice == 1

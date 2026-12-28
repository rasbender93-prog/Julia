def test_openclaude_status_is_read_only():
    from jarvis.integrations import openclaude_status
    status = openclaude_status()
    assert "available" in status
    assert status["integration"] == "detecção somente; execução não habilitada"


def test_database_preserves_optional_metadata(tmp_path, monkeypatch):
    import jarvis.database as db
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()
    db.save_message("assistant", "Visible answer", {"reasoning_content": "private-provider-context"})
    history = db.get_history()
    assert history[-1]["content"] == "Visible answer"
    assert history[-1]["reasoning_content"] == "private-provider-context"

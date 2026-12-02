from gameoflife.web import create_app


def test_web_story_001_s2_given_get_root_when_no_state_then_empty_grid_and_forms(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.get("/")

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert '<pre id="grid"></pre>' in body
    assert 'name="grid"' in body
    assert 'action="/load"' in body
    assert 'action="/next"' in body
    assert 'action="/save"' in body
    assert body.count('method="post"') == 3
    assert "Set-Cookie" not in response.headers


def test_web_be_001_1_s2_given_get_root_when_handled_then_empty_grid_and_forms(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    first = client.get("/")
    second = client.get("/")

    # THEN
    assert first.status_code == 200
    assert second.status_code == 200
    body = first.get_data(as_text=True)
    assert '<pre id="grid"></pre>' in body
    assert 'action="/load"' in body
    assert 'action="/next"' in body
    assert 'action="/save"' in body
    assert second.get_data(as_text=True) == body
    assert "Set-Cookie" not in first.headers


def test_web_fe_001_1_s2_given_get_root_when_rendered_then_empty_grid_forms_no_js(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.get("/")

    # THEN
    body = response.get_data(as_text=True)
    assert response.status_code == 200
    assert body.startswith("<!DOCTYPE html>")
    assert '<pre id="grid"></pre>' in body
    assert 'name="grid"' in body and body.count("<textarea") >= 1
    assert 'action="/load"' in body
    assert 'action="/next"' in body
    assert 'action="/save"' in body
    assert "<script" not in body
    assert "javascript:" not in body


def test_web_story_005_s1_given_traversal_name_when_load_then_error_no_file_access(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path / "no-such-grids-dir")
    client = app.test_client()

    # WHEN
    response = client.post("/load", data={"name": "../secret.txt"})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert 'role="alert"' in body
    assert "Invalid grid file name" in body
    assert '<pre id="grid"></pre>' in body
    assert not (tmp_path / "no-such-grids-dir").exists()


def test_web_be_005_1_s1_given_invalid_and_valid_names_when_load_then_rule_applied(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()
    valid_grid = ".....\n..*..\n..*..\n..*..\n....."
    # invalid names are rejected even though matching files exist on disk
    (tmp_path / "a.b.txt").write_text(valid_grid)
    (tmp_path / "grid").write_text(valid_grid)
    (tmp_path / "grid 1.txt").write_text(valid_grid)
    (tmp_path / "grid-1.txt").write_text(valid_grid)

    # WHEN / THEN each invalid name is rejected before any file access
    for name in ("grid 1.txt", "a.b.txt", "grid"):
        response = client.post("/load", data={"name": name})
        body = response.get_data(as_text=True)
        assert response.status_code == 200
        assert 'role="alert"' in body
        assert "Invalid grid file name" in body

    # WHEN a name matching ^[A-Za-z0-9_-]+\.txt$ is given
    accepted = client.post("/load", data={"name": "grid-1.txt"})

    # THEN it is not rejected for an invalid name
    assert accepted.status_code == 200
    assert "Invalid grid file name" not in accepted.get_data(as_text=True)


def test_web_fe_005_1_s1_given_invalid_name_when_rendered_then_error_no_js(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.post("/load", data={"name": "../secret.txt"})

    # THEN
    body = response.get_data(as_text=True)
    assert response.status_code == 200
    assert 'role="alert"' in body
    assert "Invalid grid file name" in body
    assert "<script" not in body
    assert "javascript:" not in body


def test_web_story_001_s1_given_blinker_file_when_load_then_grid_shown(tmp_path):
    # GIVEN
    text = ".....\n..*..\n..*..\n..*..\n....."
    (tmp_path / "blinker.txt").write_text(text)
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.post("/load", data={"name": "blinker.txt"})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert text in body
    assert (tmp_path / "blinker.txt").read_text() == text
    assert "Set-Cookie" not in response.headers


def test_web_be_001_1_s1_given_valid_blinker_when_load_then_grid_rendered(tmp_path):
    # GIVEN
    text = ".....\n..*..\n..*..\n..*..\n....."
    (tmp_path / "blinker.txt").write_text(text)
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.post("/load", data={"name": "blinker.txt"})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert text in body
    assert "Invalid grid file name" not in body
    assert 'role="alert"' not in body
    assert "Set-Cookie" not in response.headers


def test_web_fe_001_1_s1_given_loaded_blinker_when_rendered_then_grid_field_no_js(
    tmp_path,
):
    # GIVEN
    text = ".....\n..*..\n..*..\n..*..\n....."
    (tmp_path / "blinker.txt").write_text(text)
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.post("/load", data={"name": "blinker.txt"})

    # THEN
    body = response.get_data(as_text=True)
    assert response.status_code == 200
    assert f'<pre id="grid">{text}</pre>' in body
    assert 'name="grid"' in body
    assert f">{text}</textarea>" in body
    assert "<script" not in body
    assert "javascript:" not in body


def test_web_story_002_s1_given_blinker_grid_when_next_then_next_generation_shown(
    tmp_path,
):
    # GIVEN
    grid_text = ".....\n..*..\n..*..\n..*..\n....."
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.post("/next", data={"grid": grid_text})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert ".....\n.....\n.***.\n.....\n....." in body
    assert list(tmp_path.iterdir()) == []
    assert "Set-Cookie" not in response.headers


def test_web_be_002_1_s1_given_valid_grid_when_next_then_formatted_no_file_io(
    tmp_path,
):
    # GIVEN
    grid_text = ".....\n..*..\n..*..\n..*..\n....."
    app = create_app(tmp_path / "no-such-grids-dir")
    client = app.test_client()

    # WHEN
    response = client.post("/next", data={"grid": grid_text})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert ".....\n.....\n.***.\n.....\n....." in body
    assert 'role="alert"' not in body
    assert not (tmp_path / "no-such-grids-dir").exists()
    assert list(tmp_path.iterdir()) == []


def test_web_fe_002_1_s1_given_next_generation_when_rendered_then_grid_field_no_js(
    tmp_path,
):
    # GIVEN
    grid_text = ".....\n..*..\n..*..\n..*..\n....."
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.post("/next", data={"grid": grid_text})

    # THEN
    body = response.get_data(as_text=True)
    next_text = ".....\n.....\n.***.\n.....\n....."
    assert response.status_code == 200
    assert f'<pre id="grid">{next_text}</pre>' in body
    assert 'name="grid"' in body
    assert f">{next_text}</textarea>" in body
    assert "<script" not in body
    assert "javascript:" not in body


def test_web_story_005_s2_given_invalid_name_when_save_then_rejected_no_write(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()
    grid_text = ".*.\n..*\n***"

    # WHEN
    response = client.post("/save", data={"name": "../secret.txt", "grid": grid_text})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert 'role="alert"' in body
    assert "Invalid grid file name" in body
    assert list(tmp_path.iterdir()) == []
    assert not (tmp_path.parent / "secret.txt").exists()


def test_web_story_003_s1_given_valid_grid_when_save_then_file_written_and_confirmed(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()
    grid_text = ".*.\n..*\n***"

    # WHEN
    response = client.post("/save", data={"name": "saved.txt", "grid": grid_text})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert (tmp_path / "saved.txt").read_text() == grid_text
    assert "Saved" in body
    assert "Set-Cookie" not in response.headers


def test_web_be_003_1_s1_given_valid_save_when_processed_then_written_and_confirmed(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()
    grid_text = ".*.\n..*\n***"

    # WHEN
    response = client.post("/save", data={"name": "saved.txt", "grid": grid_text})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert (tmp_path / "saved.txt").read_text() == grid_text
    assert "Invalid grid file name" not in body
    assert 'role="alert"' not in body
    assert 'role="status"' in body
    assert "Set-Cookie" not in response.headers


def test_web_fe_003_1_s1_given_saved_save_when_rendered_then_confirmation_no_js(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()
    grid_text = ".*.\n..*\n***"

    # WHEN
    response = client.post("/save", data={"name": "saved.txt", "grid": grid_text})

    # THEN
    body = response.get_data(as_text=True)
    assert response.status_code == 200
    assert 'role="status"' in body
    assert "Saved" in body
    assert 'role="alert"' not in body
    assert "<script" not in body
    assert "javascript:" not in body


def test_web_story_003_s2_given_existing_file_when_save_then_overwritten(tmp_path):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()
    grid_text = ".*.\n..*\n***"
    (tmp_path / "saved.txt").write_text(".....\n.....\n.....")

    # WHEN
    response = client.post("/save", data={"name": "saved.txt", "grid": grid_text})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert (tmp_path / "saved.txt").read_text() == grid_text
    assert "Saved" in body
    assert "Set-Cookie" not in response.headers


def test_web_be_003_1_s2_given_existing_file_when_save_then_overwritten_no_ask(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()
    grid_text = ".*.\n..*\n***"
    (tmp_path / "saved.txt").write_text(".....\n.....\n.....")

    # WHEN
    response = client.post("/save", data={"name": "saved.txt", "grid": grid_text})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert (tmp_path / "saved.txt").read_text() == grid_text
    assert "Invalid grid file name" not in body
    assert 'role="alert"' not in body
    assert 'role="status"' in body
    assert "Set-Cookie" not in response.headers


def test_web_story_004_s1_given_invalid_grid_file_when_load_then_clear_error(
    tmp_path,
):
    # GIVEN
    (tmp_path / "bad.txt").write_text(".*.\n.X*\n***")
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.post("/load", data={"name": "bad.txt"})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert 'role="alert"' in body
    assert '<pre id="grid"></pre>' in body
    assert "Set-Cookie" not in response.headers


def test_web_be_004_1_s1_given_invalid_loaded_file_when_load_then_error_page(
    tmp_path,
):
    # GIVEN
    (tmp_path / "bad.txt").write_text(".*.\n.X*\n***")
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.post("/load", data={"name": "bad.txt"})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert 'role="alert"' in body
    assert "Disallowed grid character" in body
    assert '<pre id="grid"></pre>' in body
    assert "Set-Cookie" not in response.headers


def test_web_fe_004_1_s1_given_invalid_file_load_when_rendered_then_error_no_js(
    tmp_path,
):
    # GIVEN
    (tmp_path / "bad.txt").write_text(".*.\n.X*\n***")
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.post("/load", data={"name": "bad.txt"})

    # THEN
    body = response.get_data(as_text=True)
    assert response.status_code == 200
    assert 'role="alert"' in body
    assert '<pre id="grid"></pre>' in body
    assert "<script" not in body
    assert "javascript:" not in body


def test_web_story_004_s2_given_missing_file_when_load_then_clear_error(tmp_path):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.post("/load", data={"name": "missing.txt"})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert 'role="alert"' in body
    assert '<pre id="grid"></pre>' in body
    assert "Set-Cookie" not in response.headers


def test_web_be_004_1_s2_given_missing_file_when_load_then_failed_error(tmp_path):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.post("/load", data={"name": "missing.txt"})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert 'role="alert"' in body
    assert "Cannot read grid file" in body
    assert '<pre id="grid"></pre>' in body
    assert "Set-Cookie" not in response.headers


def test_web_fe_004_1_s2_given_missing_file_when_rendered_then_error_no_js(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.post("/load", data={"name": "missing.txt"})

    # THEN
    body = response.get_data(as_text=True)
    assert response.status_code == 200
    assert 'role="alert"' in body
    assert '<pre id="grid"></pre>' in body
    assert "<script" not in body
    assert "javascript:" not in body


def test_web_story_004_s3_given_invalid_grid_on_next_when_next_then_clear_error(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()
    grid_text = ".*.\n.X*\n***"

    # WHEN
    response = client.post("/next", data={"grid": grid_text})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert 'role="alert"' in body
    assert '<pre id="grid">.*.\n.X*\n***</pre>' in body
    assert 'role="status"' not in body
    assert "Set-Cookie" not in response.headers


def test_web_be_004_1_s3_given_invalid_grid_when_next_then_error_page(tmp_path):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()
    grid_text = ".*.\n.X*\n***"

    # WHEN
    response = client.post("/next", data={"grid": grid_text})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert 'role="alert"' in body
    assert "Disallowed grid character" in body
    assert list(tmp_path.iterdir()) == []
    assert "Set-Cookie" not in response.headers


def test_web_fe_004_1_s3_given_invalid_grid_when_next_rendered_then_error_no_js(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.post("/next", data={"grid": ".*.\n.X*\n***"})

    # THEN
    body = response.get_data(as_text=True)
    assert response.status_code == 200
    assert 'role="alert"' in body
    assert 'role="status"' not in body
    assert "<script" not in body
    assert "javascript:" not in body


def test_web_story_004_s4_given_invalid_grid_on_save_when_save_then_error_no_write(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()
    grid_text = ".*.\n.X*\n***"

    # WHEN
    response = client.post("/save", data={"name": "saved.txt", "grid": grid_text})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert 'role="alert"' in body
    assert not (tmp_path / "saved.txt").exists()
    assert list(tmp_path.iterdir()) == []
    assert "Set-Cookie" not in response.headers


def test_web_be_004_1_s4_given_invalid_grid_when_save_then_error_no_write(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()
    grid_text = ".*.\n.X*\n***"

    # WHEN
    response = client.post("/save", data={"name": "saved.txt", "grid": grid_text})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert 'role="alert"' in body
    assert "Disallowed grid character" in body
    assert not (tmp_path / "saved.txt").exists()
    assert "Set-Cookie" not in response.headers


def test_web_fe_004_1_s4_given_invalid_grid_when_save_rendered_then_error_no_js(
    tmp_path,
):
    # GIVEN
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.post("/save", data={"name": "saved.txt", "grid": ".*.\n.X*\n***"})

    # THEN
    body = response.get_data(as_text=True)
    assert response.status_code == 200
    assert 'role="alert"' in body
    assert 'role="status"' not in body
    assert "<script" not in body
    assert "javascript:" not in body


def test_web_story_004_s1_given_undecodable_file_when_load_then_clear_error(
    tmp_path,
):
    # GIVEN
    (tmp_path / "bad_utf8.txt").write_bytes(b".*.\n.\xff*\n***")
    app = create_app(tmp_path)
    client = app.test_client()

    # WHEN
    response = client.post("/load", data={"name": "bad_utf8.txt"})

    # THEN
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert 'role="alert"' in body
    assert '<pre id="grid"></pre>' in body
    assert "Set-Cookie" not in response.headers

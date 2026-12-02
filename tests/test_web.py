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

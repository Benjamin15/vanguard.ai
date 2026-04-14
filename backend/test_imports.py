def test_backend_imports():
    try:
        import fastapi
        import polars
        import pydantic
        import httpx
        assert True
    except ImportError as e:
        assert False, f"Missing basic dependencies: {e}"

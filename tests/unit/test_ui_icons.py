import pytest
from src.ui.icons import Icons

def test_icons_definitions():
    """Ensure key icons are defined as strings."""
    assert isinstance(Icons.SETTINGS, str)
    assert isinstance(Icons.ADD, str)
    assert isinstance(Icons.DELETE, str)
    assert isinstance(Icons.BACK, str)
    assert "<svg" in Icons.SETTINGS
    assert "</svg>" in Icons.SETTINGS

def test_icons_render():
    """Ensure render function returns expected HTML wrapper."""
    html = Icons.render(Icons.SETTINGS, size=32)
    assert "display: inline-block" in html
    assert 'width="32"' in html
    assert "<svg" in html
    assert "</svg>" in html

def test_icons_data_uri():
    """Ensure data URI conversion works."""
    uri = Icons.to_data_uri(Icons.ADD)
    assert uri.startswith("data:image/svg+xml;base64,")

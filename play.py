"""Open the game in your browser. Needs only Python 3."""
import pathlib
import webbrowser

page = pathlib.Path(__file__).resolve().parent / "docs" / "index.html"
print("Opening", page)
if not webbrowser.open(page.as_uri()):
    print("No browser found. Open that file yourself.")

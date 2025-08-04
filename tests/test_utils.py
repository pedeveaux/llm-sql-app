from app.utils import format_markdown_response, format_query_results_as_table
import textwrap
from bs4 import BeautifulSoup

def normalize_html(html: str) -> str:
    return BeautifulSoup(html, "html.parser").prettify()

def test_format_markdown_response():
    markdown_text = textwrap.dedent("""
    # Title

    This is a **bold** statement.

    - List item 1
    - List item 2

    ```sql
    SELECT * FROM table;
    ```
    """)

    expected_html = textwrap.dedent("""
    <h1>Title</h1>
    <p>This is a <strong>bold</strong> statement.</p>
    <ul>
    <li>List item 1</li>
    <li>List item 2</li>
    </ul>
    <pre><code class="language-sql">SELECT * FROM table;
    </code></pre>
    """)

    actual = format_markdown_response(markdown_text)

    assert actual.strip() == expected_html.strip()

def test_format_query_results_as_table():
    results = [
        {"id": 1, "name": "Alice", "age": 30},
        {"id": 2, "name": "Bob", "age": 25}
    ]

    expected_html = textwrap.dedent("""
    <table class='query-table'>
    <thead><tr>
    <th>Id</th>
    <th>Name</th>
    <th>Age</th>
    </tr></thead><tbody>
    <tr><td>1</td><td>Alice</td><td>30</td></tr>
    <tr><td>2</td><td>Bob</td><td>25</td></tr>
    </tbody></table>
    """)

    actual = format_query_results_as_table(results)

    assert normalize_html(actual) == normalize_html(expected_html)
    assert "<table class='query-table'>" in actual
    assert "<th>Id</th>" in actual
    assert "<td>Alice</td>" in actual
    assert "<td>Bob</td>" in actual
    assert "<td>30</td>" in actual
    assert "<td>25</td>" in actual
    assert "</table>" in actual
from app.utils import format_markdown_response
import textwrap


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

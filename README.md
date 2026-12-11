# HTML Tag Validator

A command-line Python tool that validates the structure of an HTML file using a custom tokenizer and stack-based tag matching.

## Features

- Checks for a valid `<!DOCTYPE html>` declaration
- Ensures `<html>` is the single root element
- Requires `<head>` before `<body>` as the root children
- Verifies opening and closing tags match in the correct order
- Reports unclosed, unexpected, and mismatched tags
- Supports HTML comments
- Handles `>` characters inside quoted attribute values
- Recognizes void elements that do not require closing tags
- Reports line numbers for validation errors

## Project Files

| File                  | Description                        |
| --------------------- | ---------------------------------- |
| `validate_html.py`    | Main HTML validator program        |
| `valid_sample.html`   | Example of a valid HTML document   |
| `invalid_sample.html` | Example containing mismatched tags |
| `README.md`           | Project documentation              |

## Requirements

- Python 3

No third-party packages are required.

## Usage

Run the validator from the project directory:

```bash
python3 validate_html.py <filename.html>
```

For example:

```bash
python3 validate_html.py valid_sample.html
```

Example output:

```text
Valid HTML
```

To test an invalid document:

```bash
python3 validate_html.py invalid_sample.html
```

Example output:

```text
Line 4: Expected </em>, found </p>
```

## Validation Rules

The validator enforces the following document structure:

1. The file must begin with exactly one `<!DOCTYPE html>` declaration.
2. The document must contain exactly one `<html>` root element.
3. `<head>` must be the first child of `<html>`.
4. `<body>` must be the second child of `<html>`.
5. Every opening tag must have a matching closing tag in last-in, first-out order.
6. Text is allowed inside `<body>` and inside nested elements, but not directly inside `<html>` or `<head>`.

### Void Elements

The following elements do not require closing tags:

- `<br>`
- `<hr>`
- `<img>`
- `<meta>`
- `<link>`
- `<input>`

Self-closing forms such as `<br/>`, `<hr/>`, and `<meta/>` are also recognized.

## Example

### Valid HTML

```html
<!DOCTYPE html>
<html>
  <head>
    <title>Example</title>
  </head>
  <body>
    <p>Hello, world!</p>
  </body>
</html>
```

### Validation Errors

```text
Line 8: Expected </em>, found </p>
Line 4: Unclosed tag <div>
Line 5: Unexpected closing tag </p>
```

## Implementation

The validator is divided into two main stages:

### 1. Tokenization

The `tokenize()` function reads the HTML character by character and creates tokens for:

- Comments
- Doctype declarations
- Opening tags
- Closing tags
- Text

It also tracks line numbers and ignores `>` characters when they appear inside quoted attribute values.

### 2. Validation

The `validate_html()` function uses a `Stack` implementation to compare opening and closing tags.

The stack stores tuples containing:

```text
(tag_name, line_number)
```

When a closing tag is encountered, the validator removes and checks the most recently opened tag. The end of the file is also checked for tags left open.

## Notes

- Tag names and doctype declarations are case-insensitive.
- HTML comments are ignored during validation.
- Attributes may use single or double quotes.
- Explicit closing tags are required for non-void elements; omitted closing tags are not supported.

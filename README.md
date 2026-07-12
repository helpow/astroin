# astroin

![PyPI version](https://img.shields.io/pypi/v/astroin.py.svg)

for injecting AA(cheat engine shit) into processes

* [GitHub](https://github.com/helpow11/astroin.py/) | [PyPI](https://pypi.org/project/astroin.py/) | [Documentation](https://helpow11.github.io/astroin.py/)
* Created by [cooldude](nope) | GitHub [@helpow11](https://github.com/helpow11) | PyPI [@dontgotone](https://pypi.org/user/dontgotone/)
* MIT License

## Features

* TODO

## Documentation

Documentation is built with [Zensical](https://zensical.org/) and deployed to GitHub Pages.

* **Live site:** https://helpow11.github.io/astroin.py/
* **Preview locally:** `just docs-serve` (serves at http://localhost:8000)
* **Build:** `just docs-build`

API documentation is auto-generated from docstrings using [mkdocstrings](https://mkdocstrings.github.io/).

Docs deploy automatically on push to `main` via GitHub Actions. To enable this, go to your repo's Settings > Pages and set the source to **GitHub Actions**.

## Development

To set up for local development:

```bash
# Clone your fork
git clone git@github.com:your_username/astroin.py.git
cd astroin.py

# Install in editable mode with live updates
uv tool install --editable .
```

This installs the CLI globally but with live updates - any changes you make to the source code are immediately available when you run `astroin`.

Run tests:

```bash
uv run pytest
```

Run quality checks (format, lint, type check, test):

```bash
just qa
```

## Author

astroin was created in 2026 by cooldude.

Built with [Cookiecutter](https://github.com/cookiecutter/cookiecutter) and the [audreyfeldroy/cookiecutter-pypackage](https://github.com/audreyfeldroy/cookiecutter-pypackage) project template.

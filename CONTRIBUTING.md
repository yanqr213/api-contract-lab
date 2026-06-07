# Contributing

Thanks for helping improve API Contract Lab.

## Development Setup

```bash
python -m pip install -e .
python -m unittest discover -s tests
```

The project intentionally keeps runtime dependencies at zero. Please prefer Python standard-library APIs unless a new dependency clearly unlocks important functionality.

## Pull Request Checklist

- Add or update tests for behavior changes.
- Keep generated files, caches, virtual environments, and secrets out of commits.
- Update `README.md` when CLI behavior or contract format changes.
- Update `CHANGELOG.md` for user-visible changes.
- Keep error messages actionable for CLI users.

## Contract Compatibility

Changes to the contract format should be backward compatible when possible. If a breaking change is unavoidable, document the migration path in `README.md` and `CHANGELOG.md`.

## Security

Do not add examples that contain real tokens, cookies, API keys, customer data, or production payloads. API Contract Lab does not require GitHub tokens or any other platform token.

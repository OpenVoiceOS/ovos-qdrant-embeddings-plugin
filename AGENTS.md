# ovos-qdrant-embeddings-plugin

An `EmbeddingsDB` plugin of `ovos-plugin-manager` that stores vectors in Qdrant.
Entry point: `ovos-qdrant-embeddings-plugin` in the group `opm.embeddings`.

## Map

| Path | Content |
|------|---------|
| `ovos_qdrant_embeddings/__init__.py` | `QdrantEmbeddingsDB`, the whole plugin, and a demo under `__main__` |
| `ovos_qdrant_embeddings/version.py` | Version. The release workflows write it |
| `test/test_qdrant.py`, `test/test_e2e.py` | Tests on the in-memory Qdrant client, with no server |
| `examples/` | Three scripts that use the class |
| `docs/` | User pages and `check_examples.py` |
| `.github/workflows/` | Calls to the shared workflows of `OpenVoiceOS/gh-automations` |

## Commands

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/python -m pytest test        # build_tests.yml and coverage.yml
uvx ruff check .                       # lint.yml
python3 docs/check_examples.py         # docs against the source
```

`coverage.yml` adds `--cov=ovos_qdrant_embeddings` and sets no minimum.
`lint.yml` runs ruff and actionlint. A ruff finding does not fail the job.
An actionlint finding in `.github/workflows/` fails it.
The shared workflow pins the ruff release, so `uvx ruff` can report other findings than CI.

## Rules that the tests enforce

- A configuration without `vector_size` raises `ValueError`.
- An add with a key that exists replaces the vector. The point ID is a UUID made from the key.
- Two collections keep the same key apart.
- A result never holds the metadata field `original_key`.
- With `cosine`, stored vectors have unit length.
- `query` returns `(key, float)` entries, the nearest first.

## Rules of the workflows

- A merged pull request to `dev` from a branch of this repository publishes an alpha (`release_workflow.yml`).
  A merge that changes only documentation files publishes nothing. `docs/check_examples.py` does not count as documentation.
- `opm-check.yml` checks the entry points of `pyproject.toml`.
- `license_check.yml` and `pip_audit.yml` check the dependencies.

## Constraints

- `query` returns the Qdrant score, not the distance that the `EmbeddingsDB` base class names.
  A change of this value changes the results of each program that reads it
  ([issue #16](https://github.com/OpenVoiceOS/ovos-qdrant-embeddings-plugin/issues/16)).
- `pyproject.toml` caps `httpx` below 1.0. The comment there gives the reason.
- Keep the pages in `docs/` in step with the code. `check_examples.py` compares keys, metrics and method signatures.

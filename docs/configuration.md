# Configuration

<!-- agent-hint
covers: configuration keys, client modes, collection settings, distance metrics
source: ovos_qdrant_embeddings/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: usage.md
-->

Use this page to select where Qdrant keeps the vectors and how it compares them.
`QdrantEmbeddingsDB` takes one dictionary, `config`, and reads these keys.

| Key | Type | Default | Effect |
|-----|------|---------|--------|
| `vector_size` | `int` | required | Length of each vector. The constructor raises `ValueError` without it. |
| `distance_metric` | `str` | `cosine` | `cosine`, `euclidean` or `dot`, in any letter case. Another value raises `ValueError`. |
| `default_collection_name` | `str` | `embeddings` | Collection that the constructor creates, and that a call without `collection_name` uses. |
| `host` | `str` | none | Host name of a remote Qdrant server. |
| `port` | `int` | `6333` | HTTP port. The plugin reads it only with `host`. |
| `grpc_port` | `int` | `6334` | gRPC port. The plugin reads it only with `host`. |
| `api_key` | `str` | none | API key. The plugin reads it only with `host`. |
| `path` | `str` | none | Folder of a local store. The plugin reads it only without `host`. |

## Client modes

The plugin selects the mode by the keys that the dictionary holds.
It looks for the key, not for a value, so do not set `host` or `path` to `null`.

### In memory

The dictionary has no `host` and no `path`. The data is lost when the process ends.

```python
from ovos_qdrant_embeddings import QdrantEmbeddingsDB

db = QdrantEmbeddingsDB(config={"vector_size": 384})
```

### Local store

The dictionary has `path` and no `host`. Qdrant keeps the data in that folder, and it stays after a restart.
This mode needs no server.

```python
db = QdrantEmbeddingsDB(config={"path": "/var/lib/ovos/qdrant", "vector_size": 384})
```

### Remote server

The dictionary has `host`.

```python
db = QdrantEmbeddingsDB(config={
    "host": "qdrant.example.com",
    "port": 6333,
    "grpc_port": 6334,
    "api_key": "my-secret-key",
    "vector_size": 384,
})
```

The plugin gives `host`, `port`, `grpc_port` and `api_key` to `QdrantClient`, and no other option.
It does not set `https`, `prefer_grpc` or a timeout, so the defaults of `qdrant-client` apply.

This command starts a server on your computer:

```bash
docker run -p 6333:6333 -p 6334:6334 qdrant/qdrant
```

[`examples/remote_server.py`](../examples/remote_server.py) connects to it.
The script reads `QDRANT_HOST`, `QDRANT_PORT`, `QDRANT_GRPC_PORT` and `QDRANT_API_KEY` from the environment.

## Collection settings

The plugin creates a collection with the `vector_size` and the `distance_metric` of the configuration.
It does not compare these values with a collection that exists.
Use the same values each time you open a store, or use another collection name.

## Distance metrics

| Value | Qdrant distance |
|-------|-----------------|
| `cosine` | `Distance.COSINE` |
| `euclidean` | `Distance.EUCLID` |
| `dot` | `Distance.DOT` |

The metric sets the meaning of the value that [`query`](usage.md#query) returns.

With `cosine`, Qdrant stores each vector at unit length.
`get_embeddings` then returns the unit vector, not the numbers that you added.
To compare a stored vector with the original, divide the original by its length first.

---
[Home](index.md) · [Next: Use from Python →](usage.md)

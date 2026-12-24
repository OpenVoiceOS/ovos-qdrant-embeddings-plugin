# Use from Python

<!-- agent-hint
covers: methods of QdrantEmbeddingsDB, the value that query returns, errors, metadata
source: ovos_qdrant_embeddings/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

Use this page to store, read, search and delete vectors with `QdrantEmbeddingsDB`.

```python
import numpy as np
from ovos_qdrant_embeddings import QdrantEmbeddingsDB

db = QdrantEmbeddingsDB(config={"vector_size": 4})
db.add_embeddings("hello-world", np.array([0.1, 0.2, 0.3, 0.4]), metadata={"lang": "en-US"})

hits = db.query(np.array([0.1, 0.2, 0.3, 0.4]), top_k=1, return_metadata=True)
for key, score, metadata in hits:
    print(key, score, metadata)
```

## Collections

Qdrant keeps vectors in named collections.
The constructor creates the default collection.
`add_embeddings` and `add_embeddings_batch` create a collection that does not exist.

```python
db.create_collection("skills")
db.create_collection("memories")

for collection in db.list_collections():
    print(collection.name)

db.delete_collection("memories")
```

`create_collection` accepts a `metadata` argument and ignores it.

## Add vectors

Each vector has a key. A vector is a NumPy array or a list of numbers.
An add with a key that the collection holds replaces the vector and its metadata.
Two collections can hold the same key, with different vectors.

```python
db.add_embeddings("lights", np.array([1, 0, 0, 0]), collection_name="skills")

db.add_embeddings_batch(
    ["doc1", "doc2"],
    [np.array([1, 0, 0, 0]), np.array([0, 1, 0, 0])],
    metadata=[{"topic": "A"}, {"topic": "B"}],
)
```

## Read vectors

`get_embeddings` returns a NumPy array, or `None` when the key is not there.
With `return_metadata=True`, it returns `(array, metadata)`, or `(None, None)`.

```python
vector = db.get_embeddings("lights", collection_name="skills")
vector, metadata = db.get_embeddings("doc1", return_metadata=True)
```

`get_embeddings_batch` returns a list of `(key, array)`, or of `(key, array, metadata)`.
The list holds only the keys that exist. Do not rely on its order.

```python
for key, vector, metadata in db.get_embeddings_batch(["doc1", "doc2"], return_metadata=True):
    print(key, metadata)
```

## Query

`query` returns the `top_k` nearest entries, the nearest first. The default `top_k` is 5.
Each entry is `(key, score)`, or `(key, score, metadata)` with `return_metadata=True`.

The score is the Qdrant score without a change:

| `distance_metric` | Score | Nearest entry |
|-------------------|-------|---------------|
| `cosine` | cosine similarity | largest value |
| `euclidean` | Euclidean distance | smallest value |
| `dot` | dot product | largest value |

The `EmbeddingsDB` base class calls this value a distance.
With `cosine` and `dot`, it is not a distance ([issue #16](https://github.com/OpenVoiceOS/ovos-qdrant-embeddings-plugin/issues/16)). Check this in code that also works with other `EmbeddingsDB` plugins.

## Delete and count

```python
db.delete_embeddings("lights", collection_name="skills")
db.delete_embeddings_batch(["doc1", "doc2"])

print(db.count_embeddings_in_collection())          # default collection
print(db.count_embeddings_in_collection("skills"))  # named collection
```

## Methods and errors

An error either reaches your code as an exception, or the plugin prints it and continues.

| Method | On a Qdrant error |
|--------|-------------------|
| `create_collection(name, metadata=None)` | raises |
| `get_collection(name)` | raises |
| `delete_collection(name)` | prints it |
| `list_collections()` | raises |
| `add_embeddings(key, embedding, metadata=None, collection_name=None)` | raises |
| `add_embeddings_batch(keys, embeddings, metadata=None, collection_name=None)` | raises |
| `get_embeddings(key, collection_name=None, return_metadata=False)` | prints it |
| `get_embeddings_batch(keys, collection_name=None, return_metadata=False)` | prints it |
| `delete_embeddings(key, collection_name=None)` | prints it |
| `delete_embeddings_batch(keys, collection_name=None)` | prints it |
| `query(embeddings, top_k=5, return_metadata=False, collection_name=None)` | raises |
| `count_embeddings_in_collection(collection_name=None)` | prints it |

When a method prints the error, it returns an empty result: `None`, `(None, None)`, an empty list or `0`.
`get_collection` raises `ValueError` for a collection that does not exist.

The plugin writes its status messages to standard output with `print`.
Each add call writes one, also when the collection exists.

## Metadata

Metadata is a dictionary of values that JSON can hold.
The plugin keeps the key of each vector in the metadata field `original_key`, and removes that field from each result.

The add methods write `original_key` into the dictionary that you give them.
Give a copy if you use the dictionary again. Do not use `original_key` as your own field.

## Example scripts

| Script | What it shows |
|--------|---------------|
| [`examples/quickstart.py`](../examples/quickstart.py) | Add, query, read and delete in memory |
| [`examples/collections.py`](../examples/collections.py) | Two collections and a batch add |
| [`examples/remote_server.py`](../examples/remote_server.py) | A remote Qdrant server |

---
[← Configuration](configuration.md) · [Home](index.md)

[![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/OpenVoiceOS/ovos-qdrant-embeddings-plugin)

# ovos-qdrant-embeddings-plugin

<!-- agent-hint
covers: what the plugin does, install, persona configuration, configuration keys, one Python example
source: ovos_qdrant_embeddings/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://openvoiceos.org) plugin stores embedding vectors in [Qdrant](https://qdrant.tech/) and finds the nearest ones.
It implements the `EmbeddingsDB` class of [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager).
A program loads it by the entry point name `ovos-qdrant-embeddings-plugin`, in the group `opm.embeddings`.

The plugin does not make embeddings. An embeddings model makes the vectors, and the plugin stores them.

## Install

```bash
uv pip install --prerelease=allow ovos-qdrant-embeddings-plugin
```

PyPI holds only prereleases of this package, so the command allows prereleases.
Install the plugin in the environment of the program that loads it.

## Configuration

The plugin reads no section of `mycroft.conf`. The program that loads it gives a dictionary to the constructor.

The memory plugin `ovos-memory-plugin-local-rag` of [ovos-memory-plugins](https://github.com/OpenVoiceOS/ovos-memory-plugins) is one such program.
It uses a ChromaDB store unless you name another one.
Its default text embeddings plugin comes with `ovos-gguf-plugin`.

```bash
uv pip install --prerelease=allow ovos-qdrant-embeddings-plugin ovos-memory-plugins ovos-gguf-plugin
```

Add these keys to the persona JSON file:

```json
{
  "memory_module": "ovos-memory-plugin-local-rag",
  "ovos-memory-plugin-local-rag": {
    "embeddings_db_plugin": "ovos-qdrant-embeddings-plugin",
    "embeddings_db_config": {
      "path": "/var/lib/ovos/qdrant",
      "vector_size": 768
    }
  }
}
```

The default embeddings model of `ovos-gguf-plugin` is `labse`, and its [model list](https://github.com/OpenVoiceOS/ovos-gguf-plugin/blob/dev/docs/models.md) gives 768 as the vector length.
For another model, replace `768` with the length of its vectors.

Leave `retrieval.min_score` of the memory plugin unset.
The memory plugin calculates its score as 1 minus the value that [`query`](docs/usage.md#query) returns.
With `cosine`, this plugin returns a similarity, so the best match gets the lowest memory score ([issue #16](https://github.com/OpenVoiceOS/ovos-qdrant-embeddings-plugin/issues/16)).

The keys of `embeddings_db_config`:

| Key | Default | Effect |
|-----|---------|--------|
| `vector_size` | required | Length of each vector. |
| `distance_metric` | `cosine` | `cosine`, `euclidean` or `dot`. |
| `default_collection_name` | `embeddings` | Collection for a call that names no collection. |
| `host` | none | Selects a remote Qdrant server. |
| `port` | `6333` | HTTP port of the remote server. |
| `grpc_port` | `6334` | gRPC port of the remote server. |
| `api_key` | none | API key for the remote server. |
| `path` | none | Folder of a local store on disk. The plugin ignores it when `host` is set. |

Without `host` and `path`, the store is in memory, and the data is lost when the process ends.

## Example

```python
import numpy as np
from ovos_qdrant_embeddings import QdrantEmbeddingsDB

db = QdrantEmbeddingsDB(config={"vector_size": 4})  # in memory

db.add_embeddings("apple", np.array([1.0, 0.0, 0.0, 0.0]))
db.add_embeddings("banana", np.array([0.0, 1.0, 0.0, 0.0]))

for key, score in db.query(np.array([0.9, 0.1, 0.0, 0.0]), top_k=2):
    print(key, score)
```

`apple` comes first, because its direction is nearer to the direction of the query vector.

## Documentation

| Page | What you get there |
|------|--------------------|
| [Configuration](docs/configuration.md) | Client modes, collection settings and distance metrics |
| [Use from Python](docs/usage.md) | Each method, the value that `query` returns, errors and metadata |
| [OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/agent-plugins-reference/) | This plugin in the catalog of agent plugins |

## Credits

[TigreGótico](https://tigregotico.pt) developed this plugin for [OpenVoiceOS](https://openvoiceos.org), sponsored by VisioLab.
The [NGI0 Commons Fund](https://nlnet.nl/commonsfund) of [NLnet](https://nlnet.nl) funded work on the plugin.

<img src="https://github.com/user-attachments/assets/809588a2-32a2-406c-98c0-f88bf7753cb4" width="220" alt="VisioLab"/>

> This work was sponsored by VisioLab, part of [Royal Dutch Visio](https://visio.org/), is the test, education, and research center in the field of (innovative) assistive technology for blind and visually impaired people and professionals. We explore (new) technological developments such as Voice, VR and AI and make the knowledge and expertise we gain available to everyone.

[![NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS)

This project was funded through the [NGI0 Commons Fund](https://nlnet.nl/commonsfund),
a fund established by [NLnet](https://nlnet.nl) with financial support from the
European Commission's [Next Generation Internet](https://ngi.eu) programme, under
the aegis of [DG Communications Networks, Content and Technology](https://commission.europa.eu/about-european-commission/departments-and-executive-agencies/communications-networks-content-and-technology_en)
under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429).

## License

[MIT](LICENSE)

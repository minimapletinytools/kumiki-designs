# kumiki-designs

Open source woodworking and timber frame designs built with [Kumiki](https://kumiki.build).

Each design is a Python file under `kumiki_designs/examples/`:

| Folder | Designs |
|---|---|
| `structures/` | Oscar's shed, 12x16 timber frame shed, Tiny house 120 |
| `furniture/` | Coffee table, wedged twin-tenon bench, n-legged stool |
| `woodworking/` | Dovetailed sawhorse, double sawhorse workbench |
| `🤖/` | Agent generated, lightly reviewed: bog chair, Viking bed, Torii gate, reciprocal pavilion |
| `actually_kumiki/` | Gordian knot, two Luban locks |
| `other/` | Cat corner cot, several frames in one file |

## Use

```sh
pip install kumiki-designs
```

Kigumi lists the designs of an installed `kumiki-designs` in its sidebar. To open one yourself, open its file in Kigumi, or build it in Python:

```python
from kumiki_designs.examples.woodworking.dovetailed_sawhorse import dovetailed_sawhorse

frame = dovetailed_sawhorse()
```

## License

MIT (see `LICENSE`), unless a design's folder has its own `LICENSE` file, which then covers that folder.

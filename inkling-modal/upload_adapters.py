"""Upload adapters in small, independently retriable pieces to a private volume."""
from io import BytesIO
from pathlib import Path
import modal

root = Path(__file__).resolve().parent.parent / "inkling-zero-gpu-studio"
volume = modal.Volume.from_name("inkling-adapters-private", create_if_missing=True)
chunk_size = 3 * 1024 * 1024
for name in ("book", "tweet"):
    try:
        existing = {entry.path.lstrip("/"): entry.size for entry in volume.listdir(f"/{name}")}
    except (FileNotFoundError, modal.exception.NotFoundError):
        existing = {}
    with (root / f"{name}.safetensors").open("rb") as source:
        index = 0
        while True:
            pieces = []
            for _ in range(1):
                chunk = source.read(chunk_size)
                if not chunk:
                    break
                remote = f"{name}/part-{index:04d}.bin"
                if existing.get(remote) != len(chunk):
                    pieces.append((index, chunk))
                index += 1
            if not chunk and not pieces:
                break
            if pieces:
                with volume.batch_upload(force=True) as batch:
                    for number, data in pieces:
                        batch.put_file(BytesIO(data), f"/{name}/part-{number:04d}.bin")
            print(f"{name}: verified or uploaded through part {index}, {source.tell()} bytes", flush=True)

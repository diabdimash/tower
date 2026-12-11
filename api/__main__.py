# api/__main__.py
"""
Run the API on its own for development:

    python -m api [--data-root FOLDER] [--port 8081]

The data folder defaults to v2's own (TOWER2_DATA_ROOT, else %LOCALAPPDATA%\\Tower2);
a v1 data folder is refused (ADR 0004).
"""

import argparse
import multiprocessing
from pathlib import Path

import uvicorn

from api.app import create_app
from api.static import frontend_dist
from backend.wiring import DataFolderRefused, build_backend


def main() -> None:
    parser = argparse.ArgumentParser(prog='python -m api')
    parser.add_argument('--data-root', type=Path, default=None)
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=8081)
    args = parser.parse_args()
    # The built frontend too, when there is one (npm run build); `npm run dev` serves it with hot reload instead
    try:
        backend = build_backend(args.data_root)
    except DataFolderRefused as e:
        parser.exit(2, f'{e}\n')   # the reason, not a traceback
    backend.tidy()
    uvicorn.run(create_app(backend, frontend_dist()), host=args.host, port=args.port,
                ws='none')   # no websockets


if __name__ in {'__main__', '__mp_main__'}:
    multiprocessing.freeze_support()   # jobs run in spawned worker processes
    if __name__ == '__main__':
        main()

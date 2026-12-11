#!/usr/bin/env python3
"""Bateria de testes da Library.

    python3 tests/library/run.py                    bateria inteira, servidor local
    python3 tests/library/run.py --only entrada     só tests/library/test_entrada.py
    python3 tests/library/run.py --base-url https://thesacredtest.com

Sem --base-url, sobe um servidor de arquivos numa porta livre servindo a raiz do
repositório e o derruba no fim. Cada teste de navegador (classe que herda de
support.BrowserCase) roda uma vez por perfil de support.PROFILES.
"""
import argparse
import functools
import http.server
import importlib
import sys
import threading
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import support  # noqa: E402


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".webmanifest": "application/manifest+json",
    }

    def log_message(self, *args):
        pass


class Server(http.server.ThreadingHTTPServer):
    # A fila padrão do socketserver é de 5 conexões. Com o Supabase de mentira ligado, o navegador
    # não usa o cache e pede tudo de uma vez a cada página: com a fila cheia, um script volta com
    # ERR_CONNECTION_RESET e a página quebra sem motivo.
    request_queue_size = 128


def serve():
    handler = functools.partial(Handler, directory=str(support.ROOT))
    server = Server(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def build_suite(only):
    files = sorted(HERE.glob("test_*.py"))
    if only:
        wanted = "test_" + only.removesuffix(".py").removeprefix("test_")
        files = [f for f in files if f.stem == wanted]
        if not files:
            sys.exit(f"não existe tests/library/{wanted}.py")
    loader = unittest.defaultTestLoader
    suite = unittest.TestSuite()
    for file in files:
        module = importlib.import_module(file.stem)
        for case in vars(module).values():
            if not isinstance(case, type) or not issubclass(case, unittest.TestCase):
                continue
            if case.__module__ != module.__name__:
                continue
            if issubclass(case, support.BrowserCase):
                for profile in support.PROFILES:
                    variant = type(
                        f"{case.__name__}[{profile}]",
                        (case,),
                        {"profile": profile, "__module__": case.__module__},
                    )
                    suite.addTests(loader.loadTestsFromTestCase(variant))
            else:
                suite.addTests(loader.loadTestsFromTestCase(case))
    return suite


def count_by_profile(suite):
    counts = {}
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            for profile, n in count_by_profile(test).items():
                counts[profile] = counts.get(profile, 0) + n
        else:
            profile = getattr(test, "profile", None) or "sem navegador"
            counts[profile] = counts.get(profile, 0) + 1
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base-url", help="testa este endereço em vez de subir o servidor local")
    parser.add_argument("--only", help="roda só um arquivo: entrada, test_entrada ou test_entrada.py")
    options = parser.parse_args()

    server = None
    if options.base_url:
        support.configure(options.base_url)
    else:
        server = serve()
        support.configure(f"http://127.0.0.1:{server.server_address[1]}")
    try:
        suite = build_suite(options.only)
        counts = count_by_profile(suite)  # antes de rodar: o unittest solta os testes já rodados
        print(f"Library em {support.base_url()}", file=sys.stderr)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
    finally:
        support.shutdown()
        if server:
            server.shutdown()
            server.server_close()
    print("Perfis: " + ", ".join(f"{n} em {profile}" for profile, n in sorted(counts.items())), file=sys.stderr)
    sys.exit(0 if result.wasSuccessful() else 1)


if __name__ == "__main__":
    main()

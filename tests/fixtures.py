"""Synthetic fixture-file writers and notebook loaders shared by the test
suite — every test runs against these, never against data/raw/.
"""

import csv
import importlib.util
import os

_NOTEBOOKS_DIR = os.path.join(os.path.dirname(__file__), "..", "databricks", "notebooks")

_DEFAULT_BOOKING_ROW = {
    "Nº": "1/2026",
    "Hóspede": "Jane Doe",
    "País": "PT",
    "Chegada": "10/01/2026 14:00",
    "Saída": "12/01/2026 11:00",
    "Criação": "01/01/2026",
    "Alojamento": "101",
    "Estado do Alojamento": "Check-Out",
    "Noites": "2",
    "Ocupado": "2",
    "Regime": "BB",
    "Paxs": "2",
    "Estado": "Check-Out",
    "Segmento": "Leisure",
    "Origem": "Direct",
    "Agência": "",
    "Valor Liquido": "150,00",
    "Preço do Serviço": "150,00",
    "ADR": "75,00",
}

_DEFAULT_GUEST_ROW = {
    "Id": "1",
    "Nome Cliente": "Jane Doe",
    "Email": "jane@example.com",
    "Telemóvel": "912345678",
    "Telefone": "",
    "País": "PT",
    "Sexo": "Feminino",
    "Estado Civil": "Solteiro",
    "Aniversário": "01/01/1990",
    "Idade": "36",
    "Tipo Cliente": "Individuais",
    "Frequente": "Não",
    "Não Desejado": "Não",
}


def load_notebook(filename):
    """Load a databricks/notebooks/*.py file as a module — importing it
    directly runs only the top-level function definitions, since the
    actual-run cells at the bottom of each notebook are all guarded by
    `if "dbutils" in dir()`, which is false outside a real Databricks
    runtime."""
    path = os.path.join(_NOTEBOOKS_DIR, filename)
    spec = importlib.util.spec_from_file_location(filename[:-3], path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _write_csv(path, header, rows, defaults):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(header)
        for overrides in rows:
            merged = {**defaults, **overrides}
            writer.writerow([merged[column] for column in header])


def write_bookings_csv(path, rows=None):
    _write_csv(path, list(_DEFAULT_BOOKING_ROW.keys()), rows or [{}], _DEFAULT_BOOKING_ROW)


def write_guests_csv(path, rows=None):
    _write_csv(path, list(_DEFAULT_GUEST_ROW.keys()), rows or [{}], _DEFAULT_GUEST_ROW)

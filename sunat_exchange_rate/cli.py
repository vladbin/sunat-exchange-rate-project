import argparse
import json
import sys
from datetime import datetime
from .client import SunatExchangeRateClient
from .exceptions import SunatExchangeException

def validate_date(date_string: str) -> datetime:
    """Valida y convierte un string a un objeto datetime."""
    try:
        return datetime.strptime(date_string, "%Y-%m-%d")
    except ValueError:
        raise argparse.ArgumentTypeError(f"La fecha '{date_string}' no tiene el formato YYYY-MM-DD.")

def run_cli():
    """Punto de entrada para la ejecución desde la línea de comandos."""
    parser = argparse.ArgumentParser(
        description="Consulta el tipo de cambio USD/PEN desde SUNAT.",
        epilog="Ejemplo: sunat-tc --date 2025-07-01"
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--date', type=validate_date, help='Fecha específica en formato YYYY-MM-DD')
    group.add_argument('--range', nargs=2, type=validate_date, metavar=('INICIO', 'FIN'),
                       help='Rango de fechas en formato YYYY-MM-DD YYYY-MM-DD')

    args = parser.parse_args()
    client = SunatExchangeRateClient()

    try:
        if args.date:
            result = client.get_by_date(args.date)
            print(json.dumps(result, indent=2))
        elif args.range:
            start_date, end_date = args.range
            if start_date > end_date:
                parser.error("La fecha de inicio no puede ser posterior a la fecha de fin.")
            results = client.get_by_range(start_date, end_date)
            if not results:
                print("No se encontraron tipos de cambio en el rango especificado.", file=sys.stderr)
            else:
                print(json.dumps(results, indent=2))

    except SunatExchangeException as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Ocurrió un error inesperado: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    run_cli()
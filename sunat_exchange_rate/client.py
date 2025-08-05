import requests
from datetime import datetime, timedelta
from typing import List, Dict

from exceptions import SunatAPIError, NoDataFoundError

class SunatExchangeRateClient:
    """
    Cliente para obtener el tipo de cambio Dólar (USD) a Sol (PEN)
    desde el servicio público de la SUNAT en Perú.
    """
    URL = 'https://e-consulta.sunat.gob.pe/cl-at-ittipcam/tcS01Alias/listarTipoCambio'
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    TOKEN = '1234'

    def _fetch_month_data(self, year: int, month: int) -> List[Dict]:
        """Obtiene los datos de tipo de cambio para un mes y año específicos."""
        payload = {"anio": str(year), "mes": str(month - 1), "token": self.TOKEN}
        try:
            response = requests.post(self.URL, headers=self.HEADERS, json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
            if not data:
                return []
            return data
        except requests.RequestException as e:
            raise SunatAPIError(f"Error de red o API de SUNAT: {e}") from e

    def get_by_date(self, date: datetime) -> Dict[str, float]:
        """
        Obtiene el tipo de cambio para una fecha específica.

        Args:
            date: La fecha para la consulta.

        Returns:
            Un diccionario con fecha, compra y venta.

        Raises:
            NoDataFoundError: Si no se encuentra data para la fecha.
        """
        all_month_data = self._fetch_month_data(date.year, date.month)
        day_str = date.strftime("%d/%m/%Y")
        day_data = [d for d in all_month_data if d.get("fecPublica") == day_str]

        if not day_data:
            raise NoDataFoundError(f"No se encontró tipo de cambio para la fecha {date.strftime('%Y-%m-%d')}")

        result = {"date": date.strftime("%Y-%m-%d")}
        for item in day_data:
            if item.get("codTipo").lower() == 'c':
                result["buy"] = float(item["valTipo"])
            elif item.get("codTipo").lower() == 'v':
                result["sell"] = float(item["valTipo"])

        if "buy" not in result or "sell" not in result:
             raise NoDataFoundError(f"Data incompleta para la fecha {date.strftime('%Y-%m-%d')}")

        return result

    def get_by_range(self, start_date: datetime, end_date: datetime) -> List[Dict[str, float]]:
        """
        Obtiene el tipo de cambio para un rango de fechas de manera eficiente.

        Args:
            start_date: La fecha de inicio del rango.
            end_date: La fecha de fin del rango.

        Returns:
            Una lista de diccionarios con los tipos de cambio.
        """
        results = []
        # Agrupar por año y mes para hacer una sola petición por mes
        months_to_query = set()
        current_date = start_date
        while current_date <= end_date:
            months_to_query.add((current_date.year, current_date.month))
            current_date += timedelta(days=1)

        # Obtener todos los datos necesarios
        monthly_data = {}
        for year, month in sorted(list(months_to_query)):
            monthly_data[f"{year}-{month}"] = self._fetch_month_data(year, month)

        # Procesar los datos día por día
        current_date = start_date
        while current_date <= end_date:
            month_key = f"{current_date.year}-{current_date.month}"
            day_str = current_date.strftime("%d/%m/%Y")
            
            day_data = [d for d in monthly_data.get(month_key, []) if d.get("fecPublica") == day_str]
            
            if day_data:
                result_item = {"date": current_date.strftime("%Y-%m-%d")}
                for item in day_data:
                    if item.get("codTipo").lower() == 'c':
                        result_item["buy"] = float(item["valTipo"])
                    elif item.get("codTipo").lower() == 'v':
                        result_item["sell"] = float(item["valTipo"])
                
                if "buy" in result_item and "sell" in result_item:
                    results.append(result_item)
            
            current_date += timedelta(days=1)
            
        return results
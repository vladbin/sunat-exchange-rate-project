# Cliente de Tipo de Cambio SUNAT 🇵🇪 (USD/PEN)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Un proyecto completo en Python para consultar el tipo de cambio oficial Dólar Americano (USD) / Sol Peruano (PEN) desde el portal de la SUNAT.

El proyecto está diseñado para ser utilizado como librería, cliente de línea de comandos (CLI) o aplicación de escritorio (GUI).

![Screenshot de la GUI](https://i.imgur.com/A8CntGo.png)

## Características

* **Múltiples Formas de Uso**:
    * **Librería**: Importa `SunatExchangeRateClient` en tus propios scripts.
    * **CLI**: Usa `sunat-tc` en tu terminal para consultas rápidas.
    * **GUI**: Ejecuta `sunat-tc-gui` para una interfaz gráfica interactiva.
* **Consultas Eficientes**: Optimizado para realizar el mínimo de peticiones a la API en rangos de fechas.
* **Exportación a Excel**: La aplicación de escritorio permite exportar los resultados a un archivo `.xlsx`.
* **Manejo de Errores**: Mensajes claros ante problemas de red o datos no encontrados.
* **Proyecto Empaquetado**: Fácil de instalar y distribuir gracias a su `setup.py`.

## Instalación

1.  **Clona el repositorio:**
    ```bash
    git clone [https://github.com/vladbin/sunat-exchange-rate-project.git](https://github.com/vladbin/sunat-exchange-rate-project.git)
    cd sunat-exchange-rate-project
    ```

2.  **(Opcional pero recomendado) Crea un entorno virtual:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # En Windows: venv\Scripts\activate
    ```

3.  **Instala el paquete en modo editable:**
    El modo editable (`-e`) es ideal para desarrollo, ya que tus cambios en el código se reflejarán inmediatamente.
    ```bash
    pip install -e .
    ```
    Esto instalará las dependencias de `requirements.txt` y registrará los comandos `sunat-tc` y `sunat-tc-gui`.

## ¿Cómo Usarlo?

### 1. Como Aplicación de Escritorio (GUI)

Ejecuta el siguiente comando en tu terminal para abrir la interfaz gráfica:

```bash
sunat-tc-gui
```

### 2. Como Herramienta de Línea de Comandos (CLI)

Usa el comando `sunat-tc` en tu terminal.

**Consultar una fecha específica:**
```bash
sunat-tc --date 2025-07-15
```
*Salida:*
```json
{
  "date": "2025-07-15",
  "buy": 3.751,
  "sell": 3.758
}
```

**Consultar un rango de fechas:**
```bash
sunat-tc --range 2025-07-01 2025-07-03
```
*Salida:*
```json
[
  {
    "date": "2025-07-01",
    "buy": 3.745,
    "sell": 3.752
  },
  {
    "date": "2025-07-02",
    "buy": 3.748,
    "sell": 3.755
  },
  {
    "date": "2025-07-03",
    "buy": 3.750,
    "sell": 3.756
  }
]
```

### 3. Como Librería en tu Código

Importa la clase `SunatExchangeRateClient` en tus propios proyectos de Python.

```python
from sunat_exchange_rate import SunatExchangeRateClient, NoDataFoundError
from datetime import datetime

client = SunatExchangeRateClient()

# Consultar una fecha
try:
    exchange_rate_today = client.get_by_date(datetime(2025, 7, 15))
    print(f"El 15/07/2025 -> Compra: {exchange_rate_today['buy']}, Venta: {exchange_rate_today['sell']}")
except NoDataFoundError as e:
    print(e)

# Consultar un rango
start = datetime(2025, 7, 1)
end = datetime(2025, 7, 5)
historical_data = client.get_by_range(start, end)

for day_rate in historical_data:
    print(f"{day_rate['date']}: Compra = {day_rate['buy']}")
```

## Contribuir

Las contribuciones son bienvenidas. Por favor, abre un *issue* o un *pull request* para discutir cualquier cambio que desees hacer.

## Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo [LICENSE](LICENSE) para más detalles.
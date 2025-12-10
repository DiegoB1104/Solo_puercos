# Puercos Benavides - Sistema de Gestión

Sistema de gestión empresarial para negocio de venta de carne de cerdo.

## Características

- **Gestión de Clientes**: Historial de compras, búsqueda rápida.
- **Inventario en Tiempo Real**: Gestión de lotes, cálculo de costos.
- **Ventas y Facturación**: Registro ágil, facturas PDF automáticas con formato colombiano.
- **Dashboard**: Estadísticas en tiempo real de ingresos y productos.

## Requisitos

- Windows 10/11
- Python 3.9+

## Instalación

1.  Crear entorno virtual:
    ```bash
    python -m venv venv
    .\venv\Scripts\activate
    ```
2.  Instalar dependencias:
    ```bash
    pip install -r requirements.txt
    ```

## Ejecución

```bash
python main.py
```

## Estructura

- `src/`: Código fuente.
- `src/database/`: Manejo de SQLite.
- `src/ui/`: Interfaces gráficas (PySide6).
- `reports/`: Facturas generadas.

def format_currency_co(value: float) -> str:
    """
    Formatea un número como moneda colombiana.
    Ejemplo: 1234567.89 -> 1.234.567,89
    """
    if value is None:
        return "0,00"
    
    # Formatear con 2 decimales y separador de miles coma por defecto (locale 'en_US' style)
    temp = "{:,.2f}".format(value)
    
    # Intercambiar comas y puntos
    # 1,234,567.89 -> 1.234.567,89
    parts = temp.split('.')
    integer_part = parts[0].replace(',', '.')
    decimal_part = parts[1]
    
    return f"{integer_part},{decimal_part}"

def format_weight_co(value: float) -> str:
    """
    Formatea un número de peso estilo colombiano.
    Ejemplo: 1234.56 -> 1.234,56 lb
    """
    if value is None:
        return "0,00 lb"
        
    temp = "{:,.2f}".format(value)
    parts = temp.split('.')
    integer_part = parts[0].replace(',', '.')
    decimal_part = parts[1]
    
    return f"{integer_part},{decimal_part} lb"

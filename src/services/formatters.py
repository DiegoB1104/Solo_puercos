def format_currency_co(value: float) -> str:
    """
    Formatea un número como moneda colombiana.
    Ejemplo: 1234567.89 -> 1.234.567,89
    """
    if value is None:
        return "0,00"
    
    # Formatear sin decimales y separador de miles coma
    temp = "{:,.0f}".format(value)
    # Intercambiar coma por punto para miles
    return temp.replace(',', '.')

def format_weight_co(value: float) -> str:
    """
    Formatea un número de peso estilo colombiano (Default LB).
    Ejemplo: 1234.56 -> 1.234,56 lb
    """
    if value is None:
        return "0,00 lb"
        
    temp = "{:,.2f}".format(value)
    parts = temp.split('.')
    integer_part = parts[0].replace(',', '.')
    decimal_part = parts[1]
    
    return f"{integer_part},{decimal_part} lb"

def format_weight_kg(value: float) -> str:
    """
    Formatea un número de peso en KG.
    """
    if value is None:
        return "0,00 kg"
        
    temp = "{:,.0f}".format(value)
    integer_part = temp.replace(',', '.')
    
    return f"{integer_part} kg"

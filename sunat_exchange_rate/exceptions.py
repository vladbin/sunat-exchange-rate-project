class SunatExchangeException(Exception):
    """Clase base para excepciones de este paquete."""
    pass

class SunatAPIError(SunatExchangeException):
    """Lanzada cuando hay un error al comunicarse con la API de SUNAT."""
    pass

class NoDataFoundError(SunatExchangeException):
    """Lanzada cuando no se encuentra tipo de cambio para la fecha o rango especificado."""
    pass
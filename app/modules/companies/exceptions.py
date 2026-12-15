class CompanyNotFoundError(Exception):
    """Dilempar saat company tidak ditemukan berdasarkan id."""
    pass


class CompanyAlreadyExistsError(Exception):
    """Dilempar saat company dengan nama atau website yang sama sudah ada."""
    pass
class JobSourceNotFoundError(Exception):
    """Dilempar saat job source tidak ditemukan berdasarkan id."""
    pass


class JobSourceAlreadyExistsError(Exception):
    """Dilempar saat job source dengan nama yang sama sudah ada."""
    pass


class JobSourceHasJobsError(Exception):
    """Dilempar saat job source tidak bisa dihapus karena masih punya jobs."""
    pass
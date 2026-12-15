class JobNotFoundError(Exception):
    """Dilempar saat job tidak ditemukan berdasarkan id."""

    pass


class JobAlreadyExistsError(Exception):
    """Dilempar saat job dengan kombinasi (source_id, original_url) sudah ada."""

    pass

import pymupdf
from .errors import ServiceError


MAX_BYTES = 5 * 1024 * 1024


def validate_pdf(path):
    if path.stat().st_size > MAX_BYTES: raise ServiceError('LIMIT_EXCEEDED', state='rejected')
    if not path.read_bytes().startswith(b'%PDF-'): raise ServiceError('UNSUPPORTED_FORMAT', state='rejected')
    try:
        with pymupdf.open(path) as pdf:
            if not pdf.is_pdf: raise ServiceError('UNSUPPORTED_FORMAT', state='rejected')
            if not pdf.needs_pass and not 1 <= pdf.page_count <= 10: raise ServiceError('LIMIT_EXCEEDED', state='rejected')
    except ServiceError: raise
    except Exception as exc: raise ServiceError('UNSUPPORTED_FORMAT', state='rejected') from exc


def extract_text(path):
    try:
        with pymupdf.open(path) as pdf:
            if pdf.needs_pass: raise ServiceError('UNSUPPORTED_ENCRYPTED', state='rejected')
            if not 1 <= pdf.page_count <= 10: raise ServiceError('LIMIT_EXCEEDED', state='rejected')
            pages = [page.get_text('text').strip() for page in pdf]
            if not any(pages):
                if any(page.get_images() for page in pdf): raise ServiceError('UNSUPPORTED_SCAN', state='rejected')
                raise ServiceError('EXTRACT_FAILED', state='failed')
            if not all(pages) or any('\ufffd' in text for text in pages): raise ServiceError('EXTRACT_FAILED', state='failed')
            return '\n'.join(pages)
    except ServiceError: raise
    except Exception as exc: raise ServiceError('EXTRACT_FAILED', retryable=True, state='failed') from exc

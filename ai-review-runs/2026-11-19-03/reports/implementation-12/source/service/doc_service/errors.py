"""Typed, content-free failures shared by the CLI and Python dispatcher."""


class EnvelopeError(ValueError):
    pass


class ServiceError(Exception):
    def __init__(self, code, message=None, retryable=False, state='ready'):
        self.code = code
        self.message = message or ('Resource not found' if code == 'NOT_FOUND' else code.replace('_', ' ').capitalize())
        self.retryable = retryable
        self.state = state
        super().__init__(self.message)

    def response(self, request_id):
        return {'request_id': request_id, 'ok': False, 'state': self.state, 'data': None,
                'error': {'code': self.code, 'message': self.message, 'retryable': self.retryable}}


def success(request_id, data, state='ready'):
    return {'request_id': request_id, 'ok': True, 'state': state, 'data': data, 'error': None}

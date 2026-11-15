from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

class DomainError(Exception):
    status_code: int = status.HTTP_400_BAD_REQUEST
    code: str = "domain_error"
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)

class NotFoundError(DomainError):
    status_code = status.HTTP_404_NOT_FOUND
    code = "not_found"

class ValidationError(DomainError):
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    code = "validation_error"

class ProviderError(DomainError):
    status_code = status.HTTP_502_BAD_GATEWAY
    code = "provider_error"

class InsufficientDataError(DomainError):
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    code = "insufficient_data"

def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    async def _domain_handler(_: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"error": {"code": exc.code, "message": exc.message}})

    @app.exception_handler(Exception)
    async def _unhandled_handler(request: Request, exc: Exception) -> JSONResponse:
        import logging
        logging.getLogger("app").exception("Unhandled error", extra={"path": str(request.url.path)})
        return JSONResponse(status_code=500, content={"error": {"code": "internal_error", "message": "Internal server error"}})
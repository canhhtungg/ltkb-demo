"""
Middleware hỗ trợ giải nén yêu cầu HTTP dạng JSON nén gzip (Content-Encoding: gzip).
"""
import gzip
import io
import zlib

from django.conf import settings
from django.http import HttpRequest, HttpResponse, JsonResponse

DEFAULT_MAX_DECOMPRESSED_BYTES = 2 * 1024 * 1024  # 2 MB
CHUNK_SIZE = 64 * 1024  # 64 KB


def _is_json_content_type(content_type: str) -> bool:
    normalized = (content_type or "").strip().lower()
    return normalized == "application/json" or normalized.endswith("+json")


def _is_gzip_encoding(content_encoding: str) -> bool:
    encodings = [
        part.strip().lower()
        for part in (content_encoding or "").split(",")
        if part.strip()
    ]
    return len(encodings) == 1 and encodings[0] in ("gzip", "x-gzip")


class GzipJsonRequestMiddleware:
    """Giải nén body cho các yêu cầu JSON có header Content-Encoding: gzip."""

    def __init__(self, get_response):
        self.get_response = get_response

    def _get_max_bytes(self) -> int:
        configured = getattr(settings, "GZIP_JSON_MAX_DECOMPRESSED_BYTES", None)
        if configured is not None:
            return int(configured)
        upload_limit = getattr(settings, "DATA_UPLOAD_MAX_MEMORY_SIZE", None)
        if upload_limit is not None:
            return int(upload_limit)
        return DEFAULT_MAX_DECOMPRESSED_BYTES

    def _decompress_safely(self, raw_body: bytes, max_bytes: int) -> bytes:
        chunks = []
        total = 0
        with gzip.GzipFile(fileobj=io.BytesIO(raw_body), mode="rb") as gz:
            while True:
                chunk = gz.read(CHUNK_SIZE)
                if not chunk:
                    break
                total += len(chunk)
                if total > max_bytes:
                    raise OverflowError("Decompressed payload exceeds limit")
                chunks.append(chunk)
        return b"".join(chunks)

    def __call__(self, request: HttpRequest) -> HttpResponse:
        content_encoding = request.META.get("HTTP_CONTENT_ENCODING", "")
        if _is_gzip_encoding(content_encoding) and _is_json_content_type(
            request.content_type
        ):
            raw_body = request.body
            if raw_body:
                max_bytes = self._get_max_bytes()
                try:
                    decompressed = self._decompress_safely(raw_body, max_bytes)
                except OverflowError:
                    return JsonResponse(
                        {
                            "error": (
                                "Kích thước dữ liệu JSON sau khi giải nén gzip "
                                "vượt quá giới hạn cho phép."
                            )
                        },
                        status=413,
                    )
                except (gzip.BadGzipFile, EOFError, OSError, zlib.error):
                    return JsonResponse(
                        {"error": "Dữ liệu nén gzip không hợp lệ."},
                        status=400,
                    )

                request._body = decompressed
                request._stream = io.BytesIO(decompressed)
                request._read_started = False
                request.META["CONTENT_LENGTH"] = str(len(decompressed))
                request.META.pop("HTTP_CONTENT_LENGTH", None)
                request.META.pop("HTTP_CONTENT_ENCODING", None)
                request.__dict__.pop("headers", None)

        return self.get_response(request)

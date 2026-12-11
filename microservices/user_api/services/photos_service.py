"""Profile photo chosen by the user (research R4). Kept in the project database, never sent elsewhere."""
from datetime import datetime, timezone
from io import BytesIO

from bson import Binary, ObjectId
from PIL import Image, ImageOps, UnidentifiedImageError

from mongo import MongoDB

MAX_BYTES = 2 * 1024 * 1024
MAX_SIDE = 512
ACCEPTED_TYPES = {"image/jpeg": "JPEG", "image/png": "PNG", "image/webp": "WEBP"}
# A 2 MB file can still claim a huge size once decoded
Image.MAX_IMAGE_PIXELS = 40_000_000


class PhotoError(Exception):
    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status = status
        self.detail = detail


def to_webp(content: bytes, content_type: str | None) -> bytes:
    """Checks the upload and saves it again as WebP of 512 px at most. Re-encoding drops EXIF, location
    included, and rejects damaged or disguised files."""
    if len(content) > MAX_BYTES:
        raise PhotoError(413, "La foto puede pesar hasta 2 MB")
    media_type = (content_type or "").split(";")[0].strip().lower()
    if media_type not in ACCEPTED_TYPES:
        raise PhotoError(415, "La foto tiene que ser JPG, PNG o WebP")
    try:
        with Image.open(BytesIO(content)) as image:
            if image.format not in ACCEPTED_TYPES.values():
                raise PhotoError(415, "La foto tiene que ser JPG, PNG o WebP")
            image.load()
            image = ImageOps.exif_transpose(image)
            image = image.convert("RGBA" if image.mode in ("RGBA", "LA", "P") else "RGB")
            image.thumbnail((MAX_SIDE, MAX_SIDE))
            output = BytesIO()
            image.save(output, "WEBP", quality=85)
            return output.getvalue()
    except PhotoError:
        raise
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise PhotoError(422, "No pudimos abrir la foto")


class PhotosService:
    def __init__(self):
        self.photos = MongoDB.get_database()["photos"]

    async def save(self, user_id: ObjectId, content: bytes, content_type: str | None):
        webp = to_webp(content, content_type)
        await self.photos.replace_one(
            {"_id": user_id},
            {"_id": user_id, "content": Binary(webp), "updated_at": datetime.now(timezone.utc)},
            upsert=True,
        )

    async def get(self, user_id: ObjectId):
        photo = await self.photos.find_one({"_id": user_id})
        return bytes(photo["content"]) if photo else None

    async def delete(self, user_id: ObjectId):
        await self.photos.delete_one({"_id": user_id})

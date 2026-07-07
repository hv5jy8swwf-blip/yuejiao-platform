from fastapi import APIRouter, Depends, UploadFile, File, Form
from typing import Optional
import os
import uuid

from app.core.security import require_user_id
from app.core.config import settings
from app.schemas.common import Response

router = APIRouter(prefix="/common", tags=["通用接口"])


@router.post("/upload", response_model=Response)
def upload_file(file: UploadFile = File(...), type: Optional[str] = Form(None),
                uid: int = Depends(require_user_id)):
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    file_ext = file.filename.split(".")[-1] if "." in file.filename else "bin"
    file_name = f"{uuid.uuid4().hex}.{file_ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, file_name)

    content = file.file.read()
    if len(content) > settings.MAX_UPLOAD_SIZE:
        return Response(code=400, message="文件大小超过限制")

    with open(file_path, "wb") as f:
        f.write(content)

    return Response(data={
        "file_url": f"/uploads/{file_name}",
        "file_name": file.filename,
        "file_size": len(content),
    }, message="上传成功")

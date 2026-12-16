from datetime import datetime
from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
)

TemplateName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=150,
    ),
]

PositionName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=150,
    ),
]


# ---------- BASE ----------

class EmailTemplateBase(BaseModel):
    name: TemplateName
    position: PositionName
    subject_template: Annotated[
        str,
        StringConstraints(min_length=1, max_length=255),
    ]
    body_template: Annotated[
        str,
        StringConstraints(min_length=1),
    ]


# ---------- CREATE ----------

class EmailTemplateCreate(EmailTemplateBase):
    pass


# ---------- UPDATE ----------

class EmailTemplateUpdate(BaseModel):
    name: TemplateName | None = None
    position: PositionName | None = None
    subject_template: (
        Annotated[
            str,
            StringConstraints(min_length=1, max_length=255),
        ]
        | None
    ) = None
    body_template: (
        Annotated[
            str,
            StringConstraints(min_length=1),
        ]
        | None
    ) = None
    is_active: bool | None = None


# ---------- RESPONSE ----------

class EmailTemplateResponse(EmailTemplateBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------- LIST RESPONSE ----------

class EmailTemplateListResponse(BaseModel):
    total: int
    items: list[EmailTemplateResponse]

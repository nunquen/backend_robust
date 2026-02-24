from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "app_item" (
    "item_id" UUID NOT NULL  PRIMARY KEY,
    "name_str" TEXT NOT NULL,
    "description_str" TEXT NOT NULL,
    "image_url" TEXT,
    "type_enum_str" VARCHAR(5) NOT NULL  DEFAULT 'DRAFT',
    "status_history" JSONB NOT NULL,
    "created_at_dt" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "updated_at_dt" TIMESTAMPTZ
);
COMMENT ON COLUMN "app_item"."type_enum_str" IS 'DRAFT: DRAFT\nLOCAL: LOCAL\nSTAGE: STAGE\nPROD: PROD';
COMMENT ON TABLE "app_item" IS 'Item domain entity using Tortoise ORM.';
CREATE TABLE IF NOT EXISTS "app_user" (
    "user_id" UUID NOT NULL  PRIMARY KEY,
    "name" TEXT NOT NULL,
    "email" VARCHAR(255) NOT NULL UNIQUE,
    "address_str" TEXT NOT NULL,
    "hashed_pwd" BYTEA,
    "enabled_bool" BOOL NOT NULL  DEFAULT True,
    "created_at_dt" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "updated_at_dt" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP
);
COMMENT ON TABLE "app_user" IS 'User domain entity using Tortoise ORM.';
CREATE TABLE IF NOT EXISTS "aerich" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "version" VARCHAR(255) NOT NULL,
    "app" VARCHAR(100) NOT NULL,
    "content" JSONB NOT NULL
);"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        """

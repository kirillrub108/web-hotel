"""Число жилых комнат в категории номера

Revision ID: 0006
Revises: 0005
"""
import sqlalchemy as sa
from alembic import op

revision: str = "0006"
down_revision: str | None = "0005"


def upgrade() -> None:
    op.add_column("rooms", sa.Column("room_count", sa.Integer(), nullable=True))
    op.execute(
        """
        UPDATE rooms
        SET room_count = CASE slug
            WHEN 'econom' THEN 1
            WHEN 'standart' THEN 1
            WHEN 'studiya' THEN 1
            WHEN 'semeyny' THEN 2
            WHEN 'lyuks' THEN 2
            WHEN 'apartamenty' THEN 3
            ELSE 1
        END
        """
    )
    op.alter_column("rooms", "room_count", nullable=False)
    op.create_check_constraint("rooms_room_count_check", "rooms", "room_count >= 1")


def downgrade() -> None:
    op.drop_constraint("rooms_room_count_check", "rooms", type_="check")
    op.drop_column("rooms", "room_count")

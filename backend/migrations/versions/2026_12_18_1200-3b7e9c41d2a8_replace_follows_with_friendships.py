"""replace follows with friendships

Drops the Twitter-style follows and private accounts, and creates
friendships. Mutual accepted follows are kept as accepted friendships.

Revision ID: 3b7e9c41d2a8
Revises: 56455aa1d61a
Create Date: 2026-12-18 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3b7e9c41d2a8'
down_revision: Union[str, Sequence[str], None] = '56455aa1d61a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('friendships',
    sa.Column('requester_id', sa.Integer(), nullable=False),
    sa.Column('addressee_id', sa.Integer(), nullable=False),
    sa.Column('status', sa.String(length=8), nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("status IN ('accepted', 'pending')", name='friendship_status_values'),
    sa.CheckConstraint('requester_id <> addressee_id', name='disallow_self_friendship'),
    sa.ForeignKeyConstraint(['addressee_id'], ['users.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['requester_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('requester_id', 'addressee_id')
    )
    op.create_index(op.f('ix_friendships_addressee_id'), 'friendships', ['addressee_id'], unique=False)
    op.create_index('uq_friendships_pair', 'friendships',
                    [sa.text('least(requester_id, addressee_id)'),
                     sa.text('greatest(requester_id, addressee_id)')],
                    unique=True)

    # Users that followed each other were already friends: keep them.
    op.execute("""
        INSERT INTO friendships (requester_id, addressee_id, status, created_at)
        SELECT a.follower_id, a.followed_id, 'accepted',
               greatest(a.created_at, b.created_at)
        FROM follows a
        JOIN follows b ON b.follower_id = a.followed_id
                      AND b.followed_id = a.follower_id
        WHERE a.status = 'accepted' AND b.status = 'accepted'
          AND a.follower_id < a.followed_id
    """)

    op.drop_index(op.f('ix_follows_followed_id'), table_name='follows')
    op.drop_table('follows')
    op.drop_column('users', 'is_private')


def downgrade() -> None:
    """Downgrade schema."""
    op.add_column('users', sa.Column('is_private', sa.Boolean(), server_default=sa.text('false'), nullable=False))
    op.create_table('follows',
    sa.Column('follower_id', sa.Integer(), nullable=False),
    sa.Column('followed_id', sa.Integer(), nullable=False),
    sa.Column('status', sa.String(length=8), nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("status IN ('accepted', 'pending')", name='status_accepted_values'),
    sa.CheckConstraint('follower_id <> followed_id', name='disallow_autofollow'),
    sa.ForeignKeyConstraint(['followed_id'], ['users.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['follower_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('follower_id', 'followed_id')
    )
    op.create_index(op.f('ix_follows_followed_id'), 'follows', ['followed_id'], unique=False)

    # An accepted friendship becomes a follow in each direction.
    op.execute("""
        INSERT INTO follows (follower_id, followed_id, status, created_at)
        SELECT requester_id, addressee_id, 'accepted', created_at
        FROM friendships WHERE status = 'accepted'
        UNION ALL
        SELECT addressee_id, requester_id, 'accepted', created_at
        FROM friendships WHERE status = 'accepted'
    """)

    op.drop_index('uq_friendships_pair', table_name='friendships')
    op.drop_index(op.f('ix_friendships_addressee_id'), table_name='friendships')
    op.drop_table('friendships')

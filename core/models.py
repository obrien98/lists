import uuid
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


class List(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="users_lists",
    )

    title = models.CharField(max_length=200)

    def __str__(self):
        return self.title


class Task(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tasks",
    )

    list = models.ForeignKey(
        List,
        on_delete=models.CASCADE,
        related_name="tasks",
    )

    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="subtasks",
    )

    task = models.CharField(max_length=200)
    is_complete = models.BooleanField(default=False, verbose_name="Is Complete")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.task


class ListMembership(models.Model):
    """
    ListMembership is essentially a junction table representing a
    many-to-many relationship between users and lists.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="list_memberships",
    )

    list = models.ForeignKey(
        List,
        on_delete=models.CASCADE,
        related_name="memberships",
    )

    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "list"],
                name="unique_list_membership",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.list}"


def invitation_expiration():
    return timezone.now() + timedelta(days=7)


class ListInvitation(models.Model):
    list = models.ForeignKey(
        List,
        on_delete=models.CASCADE,
        related_name="invitations",
    )

    token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    expires_at = models.DateTimeField(
        default=invitation_expiration,
    )

    is_revoked = models.BooleanField(default=False)

    used_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    used_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="redeemed_invitations",
    )

    @property
    def is_valid(self):
        return (
            not self.is_revoked
            and self.used_at is None
            and timezone.now() < self.expires_at
        )

    def __str__(self):
        return f"Invitation to {self.list}"
